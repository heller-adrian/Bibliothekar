#!/usr/bin/env bash
set -euo pipefail

image="$1"
revision="$2"
scratch="$(mktemp -d "${RUNNER_TEMP:?}/legacy-adoption-smoke.XXXXXXXX")"
media="${ADOPTION_ZFS_ROOT:?Use the synthetic ZFS runner}"
container=""
cleanup() {
  if [[ -n "$container" ]]; then
    docker logs "$container" >&2 || true
    docker rm -f "$container" >/dev/null || true
  fi
  sudo rm -rf -- "$scratch"
}
trap cleanup EXIT

case "$image" in
  *'@sha256:'*) docker pull "$image" ;;
  "bibliothekar-qa:$revision") ;; # Local image built by the synthetic QA job.
  *) echo "Expected a qualified digest or the exact local QA image." >&2; exit 1 ;;
esac
test "$(docker image inspect "$image" --format '{{index .Config.Labels "org.opencontainers.image.revision"}}')" = "$revision"
export ADOPTION_SMOKE_VERSION="$(python -c 'from app import __version__; print(__version__)')"
export ADOPTION_SMOKE_PROTOCOL=current
export ADOPTION_SMOKE_XMP=0
suite="${4:-}"
previous_image="${3:-}"
# Both deployment profiles are mandatory for every supported release version,
# including callers that qualify an immutable image without branch-specific flags.
if [[ "$(printf '%s\n' 1.1.3 "$ADOPTION_SMOKE_VERSION" | sort -V | head -n1)" == 1.1.3 ]]; then
  suite=rc113
  previous_image="${previous_image:-ghcr.io/heller-adrian/bibliothekar@sha256:c9c2077374643d0598dbadbf976f26da76a9958343e6d39c221efb411b38ac36}"
fi
if [[ "$suite" == rc112 || "$suite" == rc113 ]]; then export ADOPTION_SMOKE_XMP=1; fi
export ADOPTION_SMOKE_PASSWORD=synthetic-legacy-adoption-smoke-password
methods=(manual script rollback skip review)
if [[ -n "$previous_image" ]]; then
  [[ "$previous_image" =~ ^ghcr\.io/heller-adrian/bibliothekar@sha256:[0-9a-f]{64}$ ]]
  stable_100="ghcr.io/heller-adrian/bibliothekar@sha256:5a1d1053d39d011a4236735cf51ad7e70a35b369a981c63b99b3c82c1f4240fb"
  docker pull "$stable_100"
  docker pull "$previous_image"
  methods+=(upgrade-rc22 upgrade-100)
  if [[ "$suite" == rc112 || "$suite" == rc113 ]]; then
    stable_111="ghcr.io/heller-adrian/bibliothekar@sha256:b47c8422ea53c6c3ec890e8f182643ef4f144a03ec770d1ab979bdf5f9121520"
    previous_rc1="ghcr.io/heller-adrian/bibliothekar@sha256:ea267ab15c8d7fb34f7dcf3eaa7a5ca86eeb7ca45691da2c4a2c10e3290e8d7a"
    docker pull "$stable_111"
    docker pull "$previous_rc1"
    methods+=(upgrade-111 upgrade-112-rc1 upgrade-112-rc1-prepared)
  fi
  if [[ "$suite" == rc113 ]]; then
    stable_112="ghcr.io/heller-adrian/bibliothekar@sha256:a62c29229192ec9eac433469d500ea57d4c8aebed974c5a3e0d89ba16439ad8a"
    previous_rc3="ghcr.io/heller-adrian/bibliothekar@sha256:0ea360207633da8240e5cf03cdc644b0fca7b7eb84788ea3371a91b888495f9c"
    docker pull "$stable_112"
    docker pull "$previous_rc3"
    methods+=(upgrade-112 upgrade-112-removable upgrade-113-rc3 upgrade-113-rc3-removable catalog)
    if [[ "$(printf '%s\n' 1.1.4 "$ADOPTION_SMOKE_VERSION" | sort -V | head -n1)" == 1.1.4 ]]; then
      stable_113="ghcr.io/heller-adrian/bibliothekar@sha256:e150bdf033e4ed9584facc1a67f570062e997bd7dd9e1e0a30ffddc30d6852da"
      docker pull "$stable_113"
      methods+=(upgrade-113-stable)
    fi
  fi
fi

start_container() {
  local -a extra=()
  case "$method" in
    upgrade-112|upgrade-113-rc3|upgrade-113-stable) extra+=(--user 568:568 --cap-drop ALL -e KAMERA_SOURCE_HELPER_ENABLED=false) ;;
    upgrade-112-removable|upgrade-113-rc3-removable) extra+=(--privileged -e KAMERA_SOURCE_HELPER_ENABLED=true) ;;
  esac
  if [[ "$method" == catalog ]]; then
    if [[ "${2:-false}" == true ]]; then
      extra+=(--privileged -e KAMERA_SOURCE_HELPER_ENABLED=true)
    else
      extra+=(--user 568:568 --cap-drop ALL -e KAMERA_SOURCE_HELPER_ENABLED=false)
    fi
    extra+=(--mount "type=bind,source=$second_archive,target=/second-library,readonly"
      --mount "type=bind,source=$source/saved,target=/sources/import,readonly")
  fi
  docker run "${extra[@]}" -d --read-only --tmpfs /tmp:size=64m,mode=1777 --security-opt no-new-privileges \
    -p 127.0.0.1::8080 \
    --mount "type=bind,source=$install_root/appdata,target=/appdata" \
    --mount "type=bind,source=$workspace,target=/workspace" \
    --mount "type=bind,source=$archive,target=/main-library,readonly" \
    --mount "type=bind,source=$source,target=/sources/nas,readonly" \
    -e "BIBLIOTHEKAR_ADMIN_PASSWORD=$ADOPTION_SMOKE_PASSWORD" \
    -e KAMERA_APPDATA=/appdata -e KAMERA_WORKSPACE=/workspace \
    -e KAMERA_POOL_PROBE=/workspace -e KAMERA_ARCHIVE_ROOT=/main-library \
    -e KAMERA_NAS_SOURCE_ROOT=/sources/nas "$1"
}

assert_removable_runtime() {
  test "$(docker exec "$container" id -u)" = 0
  docker exec "$container" python -c '
import time, urllib.request
for attempt in range(60):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8090/healthz", timeout=2) as response:
            assert response.status == 200
        break
    except OSError:
        if attempt == 59:
            raise
        time.sleep(0.5)
'
}

for method in "${methods[@]}"; do
  install_root="$scratch/$method"
  archive="$media/archive-$method"
  source="$media/source-$method"
  mkdir -m 755 "$archive" "$source"
  workspace="$install_root/workspace"
  if [[ "$method" == review ]]; then
    # Use the second synthetic dataset for the writable Workspace. Source
    # and archive still share the original, independently read-only dataset.
    acl_media="${ADOPTION_ZFS_OTHER:?Use the synthetic ZFS runner}"
    acl_dataset="$(findmnt -n -o SOURCE --mountpoint "$acl_media")"
    [[ "$acl_dataset" == bibliothekar_qa_*/other ]]
    sudo zfs set acltype=posix xattr=sa "$acl_dataset"
    workspace="$acl_media/workspace-review"
  fi
  sudo install -d -m 0750 -o 568 -g 568 "$install_root/appdata" "$workspace"
  if [[ "$method" == review ]]; then
    sudo setfacl -m u:65534:rx,d:u:65534:rwx,d:m::rwx "$workspace"
    printf 'native ZFS review RAW\n' > "$source/undated.raf"
    printf 'native ZFS review JPEG\n' > "$source/undated.jpg"
    printf 'native ZFS review sidecar\n' > "$source/undated.raf.xmp"
  elif [[ "$method" != skip && "$method" != upgrade-100 ]]; then
    if [[ "$method" == manual ]]; then day=21; else day=22; fi
    directory="$source/first/old-folders/camera/import"
    mkdir -p "$directory"
    printf 'synthetic raw for %s\n' "$method" > "$directory/sample.raf"
    binding=""
    if [[ "$ADOPTION_SMOKE_XMP" == 1 && ( "$method" == script || "$method" == rollback || "$method" == upgrade-113-rc3* ) ]]; then
      binding='xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/" crs:RawFileName="sample.raf"'
    fi
    cat > "$directory/sample.xmp" <<XML
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmp:CreateDate="2026-07-${day}T12:34:56+02:00" $binding/>
  </rdf:RDF>
</x:xmpmeta>
XML
  fi
  if [[ "$method" == catalog ]]; then
    second_archive="$media/second-library"
    mkdir -m 755 "$second_archive"
    mkdir -p "$source/saved/backup"
    sed 's/2026-07-22/2026-07-23/g' "$source/first/old-folders/camera/import/sample.xmp" > "$source/saved/backup/sample.xmp"
    printf 'different synthetic backup RAW\n' > "$source/saved/backup/sample.raf"
    mkdir -p "$source/mixed"
    cp "$source/first/old-folders/camera/import/sample.raf" "$source/mixed/known.raf"
    cp "$source/first/old-folders/camera/import/sample.xmp" "$source/mixed/known.xmp"
    printf 'new synthetic mixed folder RAW\n' > "$source/mixed/new.raf"
    sed 's/2026-07-22/2026-07-24/g' "$source/mixed/known.xmp" > "$source/mixed/new.xmp"
    find "$source" -type f -print0 | sort -z | xargs -0 sha256sum > "$scratch/catalog-source.sha256"
  fi
  initial_image="$image"
  case "$method" in
    upgrade-rc22) initial_image="$previous_image"; previous_version=1.0.1 ;;
    upgrade-111) initial_image="$stable_111"; previous_version=1.1.1 ;;
    upgrade-112-rc1|upgrade-112-rc1-prepared) initial_image="$previous_rc1"; previous_version=1.1.2 ;;
    upgrade-112|upgrade-112-removable) initial_image="$stable_112"; previous_version=1.1.2 ;;
    upgrade-113-rc3|upgrade-113-rc3-removable) initial_image="$previous_rc3"; previous_version=1.1.3 ;;
    upgrade-113-stable) initial_image="$stable_113"; previous_version=1.1.3 ;;
    upgrade-100) initial_image="$stable_100" ;;
  esac
  container="$(start_container "$initial_image")"
  test "$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/main-library"}}{{.RW}}{{end}}{{end}}' "$container")" = false
  test "$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/sources/nas"}}{{.RW}}{{end}}{{end}}' "$container")" = false
  if [[ "$method" == upgrade-rc22 || "$method" == upgrade-111 || "$method" == upgrade-112-rc1 ]]; then
    ADOPTION_SMOKE_PROTOCOL=historical ADOPTION_SMOKE_VERSION="$previous_version" python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" script
    find "$archive" -type f -print0 | sort -z | xargs -0 sha256sum > "$scratch/upgrade-archive.sha256"
    test -s "$scratch/upgrade-archive.sha256"
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    container="$(start_container "$image")"
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" upgrade
    sha256sum --check "$scratch/upgrade-archive.sha256"
    case "$method" in
      upgrade-rc22) fixture=RC22 ;;
      upgrade-111) fixture=1.1.1 ;;
      upgrade-112-rc1) fixture=1.1.2-RC1 ;;
    esac
    echo "Upgrade from $fixture retained the registered archive, receipt and SHA-256 on native ZFS."
  elif [[ "$method" == upgrade-112 || "$method" == upgrade-112-removable || "$method" == upgrade-113-rc3* || "$method" == upgrade-113-stable ]]; then
    if [[ "$method" == *-removable ]]; then assert_removable_runtime; fi
    ADOPTION_SMOKE_XMP=0 ADOPTION_SMOKE_VERSION="$previous_version" python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" script
    if [[ "$method" == upgrade-113-rc3* ]]; then
      # On RC3, deferred startup can fence SQLite between write admission
      # and the first scan transaction just after adoption registration.
      # Start the baseline scan from a fully initialized installation.
      docker restart "$container" >/dev/null
      ADOPTION_SMOKE_VERSION="$previous_version" python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" archive-inventory-rc3-baseline
    fi
    find "$archive" -type f -print0 | sort -z | xargs -0 sha256sum > "$scratch/upgrade-archive.sha256"
    test -s "$scratch/upgrade-archive.sha256"
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    container=""
    # The install directory is 0750 and owned by the synthetic web UID. The
    # runner saves the complete, stopped installation as an administrator.
    sudo install -d -m 0700 "$install_root/appdata-backup"
    sudo cp -a "$install_root/appdata/." "$install_root/appdata-backup/"
    container="$(start_container "$image")"
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" upgrade
    sha256sum --check "$scratch/upgrade-archive.sha256"
    if [[ "$method" == upgrade-113-stable ]]; then
      echo "Upgrade from Stable 1.1.3 retained the registered archive, receipt and SHA-256 on native ZFS."
    fi
    echo "Upgrade from $previous_version retained the registered archive, receipt and SHA-256 on native ZFS."
    if [[ "$method" == *-removable ]]; then
      assert_removable_runtime
      python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" upgrade-removable
      echo "Legacy privileged Custom App upgraded from $previous_version with the image default user on native ZFS."
    fi
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    container=""
    sudo cmp "$install_root/appdata-backup/instance.json" "$install_root/appdata/instance.json"
    # Identity recovery checks databases already migrated to the running schema.
    # Keep the separate pre-upgrade backup for the older image.
    sudo install -d -m 0700 "$install_root/appdata-restore-backup"
    sudo cp -a "$install_root/appdata/." "$install_root/appdata-restore-backup/"
    sudo install -d -m 0700 "$install_root/appdata-retained"
    for part in config database logs; do
      sudo mv "$install_root/appdata/$part" "$install_root/appdata-retained/"
      sudo cp -a "$install_root/appdata-restore-backup/$part" "$install_root/appdata/"
    done
    container="$(start_container "$image")"
    if [[ "$method" == *-removable ]]; then assert_removable_runtime; fi
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" restore-appdata
    sha256sum --check "$scratch/upgrade-archive.sha256"
    echo "$method restored copied $previous_version AppData while preserving the registered archive and SHA-256."
    if [[ "$method" == upgrade-113-rc3* ]]; then
      python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" archive-inventory-rc3-upgrade
    fi
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    if [[ "$(printf '%s\n' 1.1.4 "$ADOPTION_SMOKE_VERSION" | sort -V | head -n1)" == 1.1.4 ]]; then
      # Use the cold pre-upgrade data with its original directory identities.
      # An older application must refuse to open the migrated project schema.
      sudo install -d -m 0700 "$install_root/appdata-upgraded"
      for part in config database logs; do
        sudo mv "$install_root/appdata/$part" "$install_root/appdata-upgraded/"
        sudo mv "$install_root/appdata-retained/$part" "$install_root/appdata/"
      done
      sudo rsync -a --checksum --delete "$install_root/appdata-backup/." "$install_root/appdata/."
    fi
    container="$(start_container "$initial_image")"
    if [[ "$method" == *-removable ]]; then assert_removable_runtime; fi
    ADOPTION_SMOKE_VERSION="$previous_version" python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" upgrade
    sha256sum --check "$scratch/upgrade-archive.sha256"
    if [[ "$method" == upgrade-112 ]]; then
      echo "The folder-only profile reopened the existing catalogue after image rollback."
      docker rm -f "$container" >/dev/null
      container="$(start_container "$image")"
      python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" archive-inventory
    elif [[ "$method" == upgrade-112-removable ]]; then
      echo "The legacy privileged profile reopened its existing catalogue after image rollback."
    elif [[ "$method" == upgrade-113-rc3* ]]; then
      echo "$method reopened its existing catalogue after rollback to RC3."
    else
      echo "The Stable 1.1.3 profile restored the cold AppData backup and reopened its catalogue."
    fi
  elif [[ "$method" == upgrade-112-rc1-prepared ]]; then
    export ADOPTION_SMOKE_HANDOFF="$scratch/rc1-prepared.json"
    ADOPTION_SMOKE_PROTOCOL=historical ADOPTION_SMOKE_VERSION="$previous_version" \
      python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" prepare-upgrade-112-rc1
    test -s "$ADOPTION_SMOKE_HANDOFF"
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    container="$(start_container "$image")"
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" resume-112-rc1
    unset ADOPTION_SMOKE_HANDOFF
  elif [[ "$method" == upgrade-100 ]]; then
    ADOPTION_SMOKE_VERSION=1.0.0 python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" prepare-upgrade-100
    docker stop "$container" >/dev/null
    docker rm "$container" >/dev/null
    container="$(start_container "$image")"
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" upgrade-100
  else
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" "$method"
  fi
  if [[ "$method" == catalog ]]; then
    sha256sum --check "$scratch/catalog-source.sha256"
    docker inspect "$container" | python -c '
import json, sys
[container] = json.load(sys.stdin)
host = container["HostConfig"]
assert container["Config"]["User"] == "568:568"
assert not host["Privileged"] and not host["Devices"] and not host["CapAdd"]
assert all(m["Destination"] not in ("/dev", "/run/udev") and m["Propagation"] == "rprivate" for m in container["Mounts"])
mounts = {m["Destination"]:m for m in container["Mounts"]}
assert all(not mounts[p]["RW"] for p in ("/sources/nas", "/sources/import", "/main-library", "/second-library"))
'
    echo "Catalog profile used UID/GID 568, regular mounts and no removable source helper on native ZFS."
    docker rm -f "$container" >/dev/null
    container="$(start_container "$image" true)"
    assert_removable_runtime
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" profile-enabled
    docker rm -f "$container" >/dev/null
    container="$(start_container "$image")"
    python qa/release/smoke_legacy_adoption.py "$container" "$source" "$archive" "$install_root/appdata" profile-disabled
    sha256sum --check "$scratch/catalog-source.sha256"
    echo "Switching the same installation between source profiles preserved libraries, imports and source bytes."

  fi
  if [[ "$method" == review ]]; then
    stage="$(sudo find "$workspace" -type d -name .bibliothekar-legacy-review-stage -print -quit)"
    test -n "$stage"
    test "$(sudo stat -c %a "$stage")" = 700
    # Prove the inherited named principal can reach the parent first.
    stage_container="/workspace${stage#"$workspace"}"
    docker exec --user 65534:65534 "$container" test -x "$(dirname "$stage_container")"
    if docker exec --user 65534:65534 "$container" test -x "$stage_container"; then
      echo "A non-owner could traverse the private working directory." >&2
      exit 1
    fi
    echo "Native ZFS POSIX ACL inheritance preserved private review staging."
  fi
  docker rm -f "$container" >/dev/null
  container=""
done
