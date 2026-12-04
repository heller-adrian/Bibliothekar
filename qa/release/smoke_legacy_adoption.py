"""Exercise adoption through an authenticated loopback container and two RO mounts."""
import hashlib
import http.cookiejar
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from uuid import uuid4
from zipfile import ZipFile


def startup_recovery_only(health):
    if not isinstance(health, dict):
        return False
    issues = health.get("issues")
    reservations = health.get("reservations")
    return (
        isinstance(issues, list)
        and isinstance(reservations, list)
        and all(isinstance(issue, dict)
                and issue.get("phase") == "recovery_in_progress"
                and issue.get("scope") == "workspace" for issue in issues)
        and all(isinstance(record, dict) and record.get("live") is True
                for record in reservations)
        and bool(health.get("writes_allowed") is True or issues)
    )


def wait_for_write_admission(read_status, *, eligibility=None):
    for _ in range(90):
        # Read eligibility first so a newly started recovery is visible in the
        # following status snapshot.
        check = eligibility() if eligibility is not None else None
        status = read_status()
        operations = status["operation_health"]
        assert status["ready"] is True and not status.get("startup_error"), status
        assert startup_recovery_only(operations), status
        if check is not None and not check["eligible"]:
            assert check["blockers"] == [
                "Schließe laufende Vorgänge oder offene Wiederherstellungen ab.",
            ], check
        elif (operations["writes_allowed"] and not operations["issues"]
              and (check is None or not operations["reservations"])):
            return
        time.sleep(0.5)
    raise AssertionError(f"Storage write admission did not become ready: {status}; eligibility: {check}")


def open_request(client, request, *, expected, recovery_status=None):
    # The server rejects these POSTs before executing the endpoint if its
    # adoption lock or startup write fence is active.
    path = urllib.parse.urlsplit(request.full_url).path
    retry_busy = request.method == "POST" and (
        path in {"/api/libraries", "/api/setup/preferences/continue", "/api/setup/adoption",
                 "/api/legacy-adoption/jobs"}
        or (recovery_status is not None and path.endswith("/finalize"))
    )
    attempts = 121 if recovery_status else (21 if retry_busy else 1)
    for attempt in range(attempts):
        try:
            with client.open(request, timeout=45) as response:
                assert response.status == expected, (request.full_url, response.status)
                return response.read()
        except urllib.error.HTTPError as error:
            with error:
                content = error.read().decode("utf-8", errors="replace")
            try:
                detail = json.loads(content)
            except ValueError:
                detail = {}
            transient = (error.code == 409 and isinstance(detail, dict)
                         and detail.get("code") == "legacy_adoption_busy")
            recovery = False
            if recovery_status and error.code == 409 and isinstance(detail, dict):
                message = detail.get("detail")
                if message == "operation_recovery_required":
                    operations = detail.get("operations")
                    recovery = (detail.get("storage_state") == "READY"
                                and startup_recovery_only(operations)
                                and operations.get("writes_allowed") is False
                                and bool(operations["issues"]))
                elif isinstance(message, str):
                    recovery = (message.startswith("operation_recovery_required:")
                                and "'phase': 'recovery_in_progress', 'scope': 'workspace'" in message)
            retry = (retry_busy and transient) or recovery
            if error.code == expected and not retry:
                return content.encode("utf-8")
            if not retry or attempt == attempts - 1:
                raise AssertionError(
                    f"{request.method} {request.full_url}: HTTP {error.code}: {content}"
                ) from error
            if recovery:
                status = recovery_status()
                assert (status["ready"] is True and not status.get("startup_error")
                        and startup_recovery_only(status["operation_health"])), status
                print(f"{request.method} {request.selector} is waiting for startup write admission.", flush=True)
            else:
                print(f"{request.method} {request.selector} is waiting for the adoption lock.", flush=True)
            time.sleep(0.25)


def smoke(container: str, source: Path, archive: Path, appdata: Path, method: str) -> None:
    def address():
        return "http://" + subprocess.check_output(["docker", "port", container, "8080/tcp"], text=True).strip()

    current_contract = os.environ.get("ADOPTION_SMOKE_PROTOCOL", "current") == "current"
    base = address()
    cookies = http.cookiejar.CookieJar()
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))

    def request(path, *, method="GET", payload=None, expected=200, wait_for_startup=False):
        headers = {"Origin": base}
        if method != "GET":
            csrf = next((cookie.value for cookie in cookies if cookie.name == "bibliothekar_csrf"), "")
            headers.update({"Content-Type": "application/json", "X-Bibliothekar-CSRF": csrf})
        body = json.dumps(payload).encode() if payload is not None else None
        return open_request(
            client, urllib.request.Request(base + path, body, headers, method=method),
            expected=expected,
            recovery_status=read_storage_status if wait_for_startup else None,
        )

    def api(path, **kwargs):
        return json.loads(request(path, **kwargs))

    def read_storage_status():
        return api("/api/settings/storage-health")

    def wait_import_job(path):
        for _ in range(240):
            job = api(path)
            if job["state"] == "completed":
                return job
            assert job["state"] not in {"failed", "interrupted"}, job
            time.sleep(.5)
        raise AssertionError(f"Unfinished import: {path}")

    def import_source(root, folder, *, duplicate=False):
        result = api("/api/jobs/folder-import", method="POST", expected=202, payload={
            "source_root_key": root, "source_relative_path": folder, "source_mode": "folder",
            "request_id": str(uuid4()),
        }, wait_for_startup=True)
        check = wait_import_job("/api/sd-rechecks/" + result["task_id"])
        import_id = check["result"].get("import_job_id")
        if duplicate:
            assert not import_id, check
            return None
        assert import_id, check
        imported = wait_import_job("/api/jobs/" + import_id)
        assert imported["result"]["organization"]["file_count"] >= 1, imported
        return imported

    inventory = "/api/settings/archive-inventory"

    def await_inventory(identifier, *, terminal):
        for _ in range(180):
            state = api(inventory)
            assert state["id"] == identifier, state
            if state["status"] == terminal:
                return state
            assert state["status"] in {"queued", "running", "interrupted", "cancelling"}, state
            time.sleep(0.5)
        raise AssertionError(f"Archive inventory did not reach {terminal}")

    def start_inventory():
        return api(inventory, method="POST", expected=202, wait_for_startup=True)["id"]

    def wait_for_hashing(identifier):
        for _ in range(200):
            state = api(inventory)
            assert state["id"] == identifier, state
            if state["status"] == "running" and state["phase"] == "hashing":
                return state
            assert state["status"] in {"queued", "running"}, state
            time.sleep(0.05)
        raise AssertionError("Archive inventory never reached hashing")

    def wait_ready(expected=200):
        for attempt in range(90):
            try:
                request("/healthz", expected=expected)
                break
            except OSError:
                if attempt == 89:
                    raise
                time.sleep(1)

    def login():
        api("/auth/login", method="POST", payload={"password": os.environ["ADOPTION_SMOKE_PASSWORD"]})

    wait_ready(expected=503 if method == "restore-appdata" else 200)
    login()
    if method != "restore-appdata":
        assert api("/api/health")["version"] == os.environ["ADOPTION_SMOKE_VERSION"]

    if method == "restore-appdata":
        status = api("/api/settings/storage-health")
        roots = sorted(f"/appdata/{name}" for name in ("config", "database", "logs"))
        assert sorted((issue['path'], issue['code']) for issue in status['issues']) == [
            (path, 'identity_changed') for path in roots], status
        assert b'id="storage-appdata-restore"' in request("/")
        endpoint = "/api/settings/appdata-restore"
        plan = api(endpoint)
        assert plan['paths'] == roots and plan['libraries'] == ['main']
        api(endpoint, method="POST", payload={"token": plan['token']}, expected=409)
        response = api(endpoint, method="POST", payload={"token": plan['token'], "confirmation": "RESTORE MATCHING APPDATA"})
        assert response['restored'], response
        wait_for_write_admission(read_storage_status)
        assert request("/healthz")
        assert api("/api/health")["version"] == os.environ["ADOPTION_SMOKE_VERSION"]
        assert [event["status"] for event in api("/api/events/search")["events"]] == ["archived"]
        assert b'legacy-adoption/history?library=main&amp;job=' in request("/legacy-adoption/history?library=main")
        return

    if method == "resume-112-rc1":
        recorded = json.loads(Path(os.environ["ADOPTION_SMOKE_HANDOFF"]).read_text())
        job, command = recorded["job"], recorded["plan"]
        assert api(job)["plan"]["execution"]["phase"] == "script_prepared"
        # RC1's on-disk bundle remains bound to the manifest. Release refreshes
        # the known runner and issues a command with the new bootstrap digest.
        shell = api(job + "/script/release", method="POST", payload=command)["command"]
        assert shell != recorded["shell"]
        subprocess.run(["/bin/bash", "-c", shell], check=True)
        moves = api(job + "/moves")
        assert len(moves) == 2
        for move in moves:
            target = archive / move["target_path"]
            assert hashlib.sha256(target.read_bytes()).hexdigest() == move["sha256"]
            assert not (source / "first" / move["relative_path"]).exists()
        finalized = api(job + "/finalize", method="POST", payload=command)
        assert finalized["state"] == "completed", finalized
        assert b'id="bk-settings-dialog"' in request("/workspace")
        print("Prepared RC1 script resumed and registered after upgrade on native ZFS.")
        return
    if method in {"upgrade", "upgrade-removable"}:
        assert b'id="bk-settings-dialog"' in request("/workspace")
        assert b'legacy-adoption/history?library=main&amp;job=' in request("/legacy-adoption/history?library=main")
        catalogue = api("/api/events/search")
        assert [event["status"] for event in catalogue["events"]] == ["archived"]
        if method == "upgrade-removable":
            assert api("/api/capabilities")["source_helper_enabled"]
            assert b'id="bk-source-picker"' in request("/")
            runtime = api("/api/health")["runtime"]
            assert (runtime["uid"], runtime["gid"]) == (568, 568)
        return
    if method in {"profile-enabled", "profile-disabled"}:
        enabled = method == "profile-enabled"
        assert api("/api/capabilities")["source_helper_enabled"] is enabled
        assert (b'id="bk-source-picker"' in request("/")) is enabled
        assert len(api("/api/libraries")["libraries"]) == 2
        assert api("/api/import-history")["total"] == (2 if enabled else 3)
        if enabled:
            imported = import_source("nas", "mixed")
            assert imported["result"]["source"]["duplicate_file_count"] == 2, imported
            assert imported["result"]["organization"]["file_count"] == 2, imported
            assert api("/api/import-history")["total"] == 3
            print("NAS folder import with the helper enabled skipped verified duplicates and imported new media on native ZFS.")
        else:
            api("/api/source-devices", expected=409)
            subprocess.run(["docker", "exec", container, "python", "-c",
                            "import socket; assert socket.socket().connect_ex(('127.0.0.1', 8090)) != 0"],
                           check=True)
        return
    if method in {"archive-inventory-rc3-baseline", "archive-inventory-rc3-upgrade"}:
        [backup] = archive.glob(".bibliothekar-adoption-*/original-xmp-*.xmp")
        wait_for_write_admission(read_storage_status)
        previous = api(inventory)
        scan = await_inventory(start_inventory(), terminal="completed")
        notices = api("/api/external-change-notices/state")["required"]
        recorded = [item for item in notices if item["notice_key"] == "archive_inventory_scan:unassigned"]
        if method == "archive-inventory-rc3-baseline":
            assert scan["result"]["unassigned"] == 1, scan
            [notice] = recorded
            assert notice["details"]["examples"] == [{"path": str(backup.relative_to(archive)), "kind": "unassigned"}]
        else:
            assert previous["result"]["unassigned"] == 1, previous
            assert scan["technical_backups"] == 1 and not any(scan["result"].values()), scan
            assert not recorded, recorded
            print("Upgrade resolved the RC3 XMP inventory notice without changing the archive.")
        return
    if method == "archive-inventory":
        summary = api("/api/archive/summary")
        assert summary["released_count"] == 1, summary
        assert api(inventory)["status"] == "idle"
        assert b'id="bk-archive-scan-start"' in request("/transfer")
        assert b'id="bk-archive-scan-cancel"' in request("/transfer")
        assert api(inventory)["status"] == "idle"

        [original] = [path for path in archive.rglob("*") if path.suffix.casefold() == ".raf"]
        old = original.read_bytes()
        changed = bytes([old[0] ^ 1]) + old[1:]
        original.write_bytes(changed)
        outside = archive / "unassigned.bin"
        with outside.open("wb") as fixture:
            # Sparse on the synthetic dataset. Give the test time to interrupt
            # a real SHA-256 read without requiring gigabytes of disk space.
            fixture.truncate(2 << 30)
        stamp = outside.stat()

        wait_for_write_admission(read_storage_status)
        job_id = start_inventory()
        assert start_inventory() == job_id
        before = wait_for_hashing(job_id)
        assert before["total"] >= 3
        subprocess.run(["docker", "kill", container], check=True)
        subprocess.run(["docker", "start", container], check=True)
        base = address()
        wait_ready()
        login()

        result = await_inventory(job_id, terminal="completed")
        assert result["attempt"] > before["attempt"], result
        assert result["checked"] == result["total"] and result["percent"] == 100
        assert result["result"]["changed"] == result["result"]["unassigned"] == 1, result
        assert api("/api/archive/summary")["candidates"][0]["verification_invalidated"]
        after = outside.stat()
        assert (after.st_ino, after.st_size, after.st_mtime_ns) == (stamp.st_ino, stamp.st_size, stamp.st_mtime_ns)
        assert original.read_bytes() == changed
        assert api("/api/events/search")["events"][0]["status"] == "archived"
        print("Archive inventory resumed after container termination and reported changes on native ZFS.")
        to_cancel = start_inventory()
        wait_for_hashing(to_cancel)
        pending = api(f"{inventory}/{to_cancel}/cancel", method="POST")
        assert pending["status"] in {"cancelling", "cancelled"}, pending
        cancelled = await_inventory(to_cancel, terminal="cancelled")
        assert cancelled["last_success_at"] == result["last_success_at"]
        assert cancelled["result"] == result["result"]
        assert api("/api/archive/summary")["candidates"][0]["verification_invalidated"]
        outside.unlink()
        original.write_bytes(old)
        rescanned = await_inventory(start_inventory(), terminal="completed")
        assert not any(rescanned["result"].values()), rescanned
        print("Archive inventory cancelled during hashing and restarted without publishing partial findings on native ZFS.")
        return
    if method == "upgrade-100":
        [library] = api("/api/libraries")["libraries"]
        assert library["library_id"] == "main" and library["display_name"] == "Smoke"
        assert library["archive_root"] == "/main-library"
        assert b'id="bk-settings-dialog"' in request("/workspace")
        assert "jobs" in api("/api/jobs")
        assert not list(archive.iterdir())
        print("Upgrade from 1.0.0 retained the existing library and normal Workspace access on native ZFS.")
        return
    assert api("/api/settings/storage-health")["ready"]
    checked = api("/api/libraries/check", method="POST", payload={
        "work_root": "", "archive_root": "/main-library", "default_library_id": "smoke",
    })
    assert checked["valid"] and checked["archive_read_only"], checked
    library = api("/api/libraries", method="POST", expected=201, payload={
        "display_name": "Smoke", "work_root": "", "archive_root": "/main-library",
    })["library"]
    assert library["library_id"] == "main"
    if method == "prepare-upgrade-100":
        assert b'id="bk-settings-dialog"' in request("/workspace")
        return
    setup = request("/workspace")
    assert b'id="bk-settings-dialog"' not in setup
    assert api("/api/jobs", expected=409)["code"] == "initial_setup_required"
    if current_contract:
        assert b'id="first-library-next"' in setup
        assert isinstance(api("/api/settings/event-folder-layout"), dict)
        assert api("/api/setup/preferences/continue", method="POST") == {"next": "/setup/adoption"}
    assert "Hast du eine bestehende Fotosammlung?".encode() in request("/workspace")
    if method in {"skip", "catalog"}:
        assert api("/api/setup/adoption", method="POST", payload={"decision": "skipped"}) == {"next": "/"}
        assert b'id="bk-settings-dialog"' in request("/")
        assert api("/api/legacy-adoption/jobs", method="POST", expected=409, payload={"root": "nas"})[
            "code"
        ] == "legacy_adoption_inactive"
        if method == "catalog":
            health = api("/api/health")
            assert (health["runtime"]["uid"], health["runtime"]["gid"]) == (568, 568)
            assert not api("/api/capabilities")["source_helper_enabled"]
            assert b'id="bk-source-picker"' not in request("/")
            assert b'id="folder-import-button"' in request("/")
            assert not api("/api/source-devices", expected=409).get("devices")
            api("/api/source-devices/mount", method="POST", payload={}, expected=409)
            api("/api/source-devices/unmount", method="POST", payload={}, expected=409)
            wait_for_write_admission(read_storage_status)
            second = api("/api/libraries", method="POST", expected=201, payload={
                "display_name": "Second smoke library", "archive_root": "/second-library",
            })["library"]
            assert second["library_id"] != "main"

            import_source("nas", "first")
            import_source("nas", "first", duplicate=True)
            subprocess.run(["docker", "restart", container], check=True)
            base = address()
            wait_ready()
            login()
            wait_for_write_admission(read_storage_status)
            assert len(api("/api/libraries")["libraries"]) == 2
            import_source("nas", "first", duplicate=True)
            import_source("saved", "backup")
            assert api("/api/import-history")["total"] == 2
            assert b'id="bk-settings-dialog"' in request("/workspace")
            print("Catalog profile verified NAS and saved-folder imports, duplicates and restart on native ZFS.")
            return
        print("Explicit skip released normal access.")
        return
    assert api("/api/setup/adoption", method="POST", payload={"decision": "adopting"}) == {"next": "/legacy-adoption"}
    assert "Bestehende Fotosammlung übernehmen".encode() in request("/legacy-adoption")
    sources = api("/api/legacy-adoption/sources")
    assert sources["preferred"] == "nas"
    assert len(sources["roots"]) == 1
    nas = sources["roots"][0]
    assert nas["key"] == "nas" and nas["read_only"] and nas["dataset"].endswith("/media")
    if method == "review":
        originals = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in source.iterdir()}
        job_id = api("/api/legacy-adoption/jobs", method="POST", expected=201, payload={"root": "nas"})["id"]
        job = "/api/legacy-adoption/jobs/" + job_id
        api(job + "/scan", method="POST", expected=202)
        for attempt in range(60):
            state = api(job)
            if state["state"] == "inventoried" and not state["scan_running"]:
                break
            if state["scan_error"] or attempt == 59:
                raise AssertionError(state)
            time.sleep(1)
        assert state["review_count"] == 1 and state["files"] == 3
        assert api(job + "/review/selection") == ["undated"]
        batch = api(job + "/review/batch", method="POST", expected=202, payload={"family_keys": ["undated"]})
        for attempt in range(60):
            result = api(job + "/review/batch")
            if not result["running"]:
                break
            if attempt == 59:
                raise AssertionError(result)
            time.sleep(1)
        assert result == {"total": 1, "pending": 0, "copied": 1, "failed": 0, "running": False,
                          "batch_id": batch["batch_id"], "state": "finished", "cancel_error": None}, result
        assert not api(job + "/review/selection")
        api(job, method="DELETE")
        api("/api/setup/adoption", method="POST", payload={"decision": "skipped"})
        working = api("/api/metadata-correction/scan?area=general")["files"]
        assert {file["filename"] for file in working} == set(originals)
        assert {file["relative_path"] for file in working} == set(originals)
        assert {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in source.iterdir()} == originals
        assert not list(archive.iterdir())
        print("Review batch preserved a complete RAW/JPEG/XMP family and read-only originals on native ZFS.")
        return
    folder = api("/api/legacy-adoption/source?root=nas&relative=first")
    assert folder["read_only"] and folder["dataset"] == nas["dataset"]
    assert folder["folders"] == ["old-folders"]
    day = "21" if method == "manual" else "22"
    def adopt(execution, relative, existing_event=None, *, rollback=False):
        nonlocal base
        host_source = source / relative
        originals = {str(path.relative_to(host_source)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in host_source.rglob("*") if path.is_file()}
        duplicate_files = 2 if existing_event else 0
        assert len(originals) == 2 + duplicate_files
        route = "/api/legacy-adoption/jobs" + ("?mode=library" if existing_event else "")
        job_id = api(route, method="POST", expected=201, payload={"root": "nas", "relative": relative},
                     wait_for_startup=existing_event is not None)["id"]
        job = "/api/legacy-adoption/jobs/" + job_id
        api(job + "/scan", method="POST", expected=202)
        for attempt in range(60):
            state = api(job)
            if state["state"] == "inventoried":
                break
            if state["scan_error"] or attempt == 59:
                raise AssertionError(state)
            time.sleep(1)
        assert state["files"] == 2 + duplicate_files and state["families"] == 1 + bool(duplicate_files)
        assert state["duplicate_files"] == duplicate_files
        assert state["dataset"]["dataset"].endswith("/media")
        assert api(job + "/chronology") == [{"period": "2026", "families": 1, "review": 0}]
        for relative, digest in originals.items():
            assert hashlib.sha256((host_source / relative).read_bytes()).hexdigest() == digest
        date = "2026-07-" + day
        if existing_event:
            matches = api(job + "/events?day=" + date)
            assert [event["id"] for event in matches] == [existing_event["id"]]
            definition = {"existing_id": existing_event["id"]}
        else:
            assert not list(archive.iterdir())
            definition = {"name": "Smoke " + execution, "start_date": date, "end_date": date,
                          "start_time": "12:00", "end_time": "15:00", "preserve_day_folders": True}
        draft = api(job + "/draft", method="PUT", payload={"revision": 0, "events": [definition]})
        if execution == "script":
            subprocess.run(["docker", "restart", container], check=True)
            base = address()
            wait_ready()
            login()
            resumed = api(job)
            assert resumed["draft_revision"] == draft["revision"] and all(resumed["draft"]["events"][0][key] == value for key, value in definition.items())
            assert b'id="safety"' in request("/")
            assert resumed["id"] == job_id
        plan = api(job + "/plan", method="POST", payload={"revision": draft["revision"], "filename_method": execution})
        [event] = plan["events"]
        assert (event["start_datetime"], event["end_datetime"]) == (date + "T12:00:00", date + "T15:00:59")
        if existing_event:
            for field in ("id", "start_datetime", "end_datetime", "folder_name"):
                assert event[field] == existing_event[field]
            assert event["existing"]
        api(job + "/documents", method="POST")
        command = {"plan_id": plan["id"]}
        confirmation = {**command, "method": execution, "acknowledged": True}
        if execution == "script":
            probe = api(job + "/script/probe", method="POST", payload=command)
            assert not probe["verified"] and probe["host"] is None
            subprocess.run(["/bin/bash", "-c", probe["command"]], check=True)
            proved = api(job + "/script/probe")
            assert proved["verified"] and proved["sha256"] == probe["sha256"]
            assert proved["host"] == {
                "package": str(appdata / "legacy-adoption" / job_id),
                "source": str(host_source), "archive": str(archive),
            }
            confirmation["probe_sha256"] = probe["sha256"]
        if execution == "script" and current_contract:
            accepted = api(job + "/confirm", method="POST", expected=202, payload=confirmation)
            assert accepted["accepted"], accepted
            for attempt in range(120):
                preparation = api(job + "/preparation")
                if preparation["state"] == "completed":
                    break
                if preparation["state"] in {"failed", "error", "cancelled"} or attempt == 119:
                    raise AssertionError(f"Script preparation did not complete: {preparation}")
                time.sleep(1)
            assert api(job)["plan"]["execution"]["phase"] == "script_prepared"
        else:
            api(job + "/confirm", method="POST", payload=confirmation)
        assert api("/api/setup/adoption", method="POST", expected=409, payload={"decision": "skipped"})[
            "code"
        ] == "legacy_adoption_active"
        moves = api(job + "/moves")
        assert len(moves) == 2 and all(move["target"] for move in moves)
        for move in moves:
            if execution == "script":
                assert Path(move["target"]).name.startswith("202607" + day + "_")
            else:
                assert Path(move["target"]).name == Path(move["source"]).name
        if execution == "manual":
            assert not api(job + "/manual-work?check=true")["ready"]
            with ZipFile(BytesIO(request(job + "/download/manual-setup"))) as package:
                assert any(path.endswith("/event.json") for path in package.namelist())
                package.extractall(archive)
            for index, move in enumerate(moves):
                original = source / Path(move["source"]).relative_to("/sources/nas")
                target = archive / Path(move["target"]).relative_to("/main-library")
                original.rename(target)
                if index == 0:
                    subprocess.run(["docker", "restart", container], check=True)
                    base = address()
                    wait_ready()
                    login()
                    partial = api(job + "/manual-work?check=true")
                    assert not partial["ready"] and partial["steps"][0]["state"] == "done"
                    assert {item["state"] for item in partial["steps"][1]["items"]} == {"done", "pending"}
            assert api(job + "/manual-work?check=true")["ready"]
            print("Grouped manual SMB work verified the combined ZIP and resumed partial moves after a container restart on native ZFS.")
        else:
            shell = api(job + "/script/release", method="POST", payload=command)["command"]
            if method == "prepare-upgrade-112-rc1":
                Path(os.environ["ADOPTION_SMOKE_HANDOFF"]).write_text(json.dumps({
                    "job": job, "plan": command, "shell": shell,
                }))
                return event, moves
            if rollback:
                subprocess.run(["docker", "restart", container], check=True)
                base = address()
                wait_ready()
                login()
                assert api(job + "/script")["command"] == shell
            subprocess.run(["/bin/bash", "-c", shell], check=True)
            assert api(job + "/script")["status"]["state"] == "completed"
        for move in moves:
            target = archive / Path(move["target"]).relative_to("/main-library")
            assert hashlib.sha256(target.read_bytes()).hexdigest() == (move.get("current_sha256") or move["sha256"])
        if (current_contract and os.environ.get("ADOPTION_SMOKE_XMP") == "1"
                and execution == "script" and not existing_event):
            [raw] = [move for move in moves if Path(move["target"]).suffix.lower() == ".raf"]
            [sidecar] = [move for move in moves if Path(move["target"]).suffix.lower() == ".xmp"]
            assert sidecar["current_sha256"] and sidecar["current_sha256"] != sidecar["sha256"]
            assert sidecar["sha256"] == originals[sidecar["relative_path"]]
            sidecar_bytes = (archive / sidecar["target_path"]).read_bytes()
            assert f'RawFileName="{Path(raw["target"]).name}"'.encode() in sidecar_bytes
            print("Bound XMP reference and original/target SHA-256 verified on native ZFS.")
        if rollback:
            assert api(job + "/rollback/start", method="POST", payload=command)["execution"]["phase"] == "rolling_back"
            shell = api(job + "/script")["command"]
            subprocess.run(["/bin/bash", "-c", shell], check=True)
            assert api(job + "/rollback/check", method="POST", payload=command)["execution"]["phase"] == "rolled_back"
            for relative, digest in originals.items():
                assert hashlib.sha256((host_source / relative).read_bytes()).hexdigest() == digest
            assert not list(archive.rglob("event.json"))
            assert all(not (archive / Path(move["target"]).relative_to("/main-library")).exists() for move in moves)
            print("Released script resumed after a container restart and controlled rollback restored the source on native ZFS.")
            return event, moves
        assert api(job + "/finalize", method="POST", payload=command)["state"] == "completed"
        assert api(job + "/finalize", method="POST", payload=command,
                   wait_for_startup=True)["state"] == "completed"
        assert b'id="bk-settings-dialog"' in request("/workspace")
        receipt = request(f"/legacy-adoption/history?library=main&job={job_id}")
        assert b"Bestands" in receipt and b"SHA-256" in receipt
        assert f"&amp;event={event['id']}".encode() in receipt
        assert api("/api/legacy-adoption/jobs", method="POST", expected=409, payload={"root": "nas"},
                   wait_for_startup=True)[
            "code"
        ] == "legacy_adoption_inactive"
        return event, moves

    if method == "rollback":
        adopt("script", "first", rollback=True)
        return
    if method == "prepare-upgrade-112-rc1":
        adopt("script", "first")
        return
    event, moves = adopt(method, "first")
    if current_contract and method == "script" and os.environ.get("ADOPTION_SMOKE_XMP") == "1":
        subprocess.run(["docker", "restart", container], check=True)
        base = address()
        wait_ready()
        login()
        wait_for_write_admission(read_storage_status)
        [original] = archive.glob(".bibliothekar-adoption-*/original-xmp-*.xmp")
        digest = hashlib.sha256(original.read_bytes()).hexdigest()
        assert digest in {move["sha256"] for move in moves}
        extra = original.parent / "unexpected.xmp"
        subprocess.run(["sudo", "-n", "install", "-m", "0644", str(original), str(extra)], check=True)
        first_scan = await_inventory(start_inventory(), terminal="completed")
        assert first_scan["technical_backups"] == first_scan["result"]["unassigned"] == 1, first_scan
        subprocess.run(["sudo", "-n", "rm", "--", str(extra)], check=True)
        next_scan = await_inventory(start_inventory(), terminal="completed")
        assert next_scan["technical_backups"] == 1 and not next_scan["result"]["unassigned"], next_scan
        assert hashlib.sha256(original.read_bytes()).hexdigest() == digest
        print("Archive inventory verified original XMP backups and still detected unknown files on native ZFS.")
    if method == "manual":
        previous = {item["target_path"]: item["sha256"] for item in moves}
        documents = {path: path.read_bytes() for path in archive.rglob("event.json")}
        later = source / "later" / "old-folders" / "camera"
        later.mkdir(parents=True)
        (later / "extra.raf").write_bytes(b"native ZFS extension media")
        (later / "extra.xmp").write_text(
            '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmp:CreateDate="2026-07-21T14:15:00+02:00"/>'
            '</rdf:RDF></x:xmpmeta>'
        )
        duplicates = {}
        for item in moves:
            name = "duplicate" + Path(item["target"]).suffix
            duplicates[name] = (archive / item["target_path"]).read_bytes()
            (later / name).write_bytes(duplicates[name])
        wait_for_write_admission(read_storage_status,
                                 eligibility=lambda: api("/api/legacy-adoption/eligibility"))
        adopt("script", "later", existing_event=event)
        assert {path.name: path.read_bytes() for path in later.iterdir()} == duplicates
        assert all(hashlib.sha256((archive / path).read_bytes()).hexdigest() == digest
                   for path, digest in previous.items())
        assert any(path.read_bytes() != content for path, content in documents.items())
        print("Later scripted archive extension passed with automatic host discovery and native ZFS.")
    print(f"{method} adoption passed with native ZFS and separate read-only container mounts.")


if __name__ == "__main__":
    smoke(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5])
