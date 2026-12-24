#!/usr/bin/env bash
set -euo pipefail

while IFS= read -r marker; do
  if ! grep -Fxq "$marker" "$1"; then
    printf 'Missing native ZFS evidence: %s\n' "$marker" >&2
    exit 1
  fi
done <<'EOF'
Upgrade from 1.1.2 retained the registered archive, receipt and SHA-256 on native ZFS.
Legacy privileged Custom App upgraded from 1.1.2 with the image default user on native ZFS.
upgrade-112 restored copied 1.1.2 AppData while preserving the registered archive and SHA-256.
upgrade-112-removable restored copied 1.1.2 AppData while preserving the registered archive and SHA-256.
The folder-only profile reopened the existing catalogue after image rollback.
The legacy privileged profile reopened its existing catalogue after image rollback.
Upgrade from 1.1.3 retained the registered archive, receipt and SHA-256 on native ZFS.
Legacy privileged Custom App upgraded from 1.1.3 with the image default user on native ZFS.
upgrade-113-rc3 restored copied 1.1.3 AppData while preserving the registered archive and SHA-256.
upgrade-113-rc3-removable restored copied 1.1.3 AppData while preserving the registered archive and SHA-256.
upgrade-113-rc3 reopened its existing catalogue after rollback to RC3.
upgrade-113-rc3-removable reopened its existing catalogue after rollback to RC3.
Archive inventory resumed after container termination and reported changes on native ZFS.
Archive inventory cancelled during hashing and restarted without publishing partial findings on native ZFS.
Archive inventory verified original XMP backups and still detected unknown files on native ZFS.
Catalog profile used UID/GID 568, regular mounts and no removable source helper on native ZFS.
Catalog profile verified NAS and saved-folder imports, duplicates and restart on native ZFS.
NAS folder import with the helper enabled skipped verified duplicates and imported new media on native ZFS.
Switching the same installation between source profiles preserved libraries, imports and source bytes.
EOF

test "$(grep -Fxc 'Upgrade resolved the RC3 XMP inventory notice without changing the archive.' "$1")" = 2
if [[ "$(printf '%s\n' 1.1.4 "${2:-1.1.3}" | sort -V | head -n1)" == 1.1.4 ]]; then
  grep -Fxq 'Upgrade from Stable 1.1.3 retained the registered archive, receipt and SHA-256 on native ZFS.' "$1"
  grep -Fxq 'The Stable 1.1.3 profile restored the cold AppData backup and reopened its catalogue.' "$1"
fi
