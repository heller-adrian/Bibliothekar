import base64
import hashlib
import json
import os
import sys

import pytest

from app import archive_inventory_scan as scan
from app.archive_transfer import latest_archive_verification
from app.database import database_connection, initialize_database
from tests.backend.test_0263_event_inventory import NOW, seed_event, seed_job


def hash_bytes(content):
    return hashlib.sha256(content).hexdigest()


@pytest.fixture
def archive(tmp_path):
    db = tmp_path / "catalogue.sqlite3"
    initialize_database(db)
    root = tmp_path / "archive"
    event = root / "2026/07-23 - Trip"
    event.mkdir(parents=True)
    expected = {
        "same.jpg": b"same",
        "missing.jpg": b"missing",
        "old.jpg": b"moved",
        "different.jpg": b"before",
    }
    with database_connection(db) as connection:
        seed_job(connection)
        seed_event(connection, status="archived")
        connection.execute("""
            INSERT INTO event_archive_verifications(
                id,job_id,event_id,status,archive_root,file_count,created_at,updated_at,completed_at
            ) VALUES ('receipt','j','e','verified',?,4,?,?,?)
            """, (str(root), NOW, NOW, NOW))
        connection.executemany("""
            INSERT INTO event_archive_verification_assets(
                verification_id,asset_kind,source_event_relative_path,expected_relative_path,
                expected_size_bytes,expected_sha256,status
            ) VALUES ('receipt','export',?,?,?,?,'verified')
            """, [(name, f"2026/07-23 - Trip/{name}", len(data), hash_bytes(data)) for name, data in expected.items()])
    (event / "same.jpg").write_bytes(expected["same.jpg"])
    (event / "different.jpg").write_bytes(b"change")  # Same length as the recorded content.
    (event / "renamed.jpg").write_bytes(expected["old.jpg"])
    (event / "new.jpg").write_bytes(b"new")
    (root / "unassigned.jpg").write_bytes(b"unknown location")
    (event / "event.json").write_bytes(b"administrative document")
    return db, root


def contents(root):
    return {path.relative_to(root): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def test_scan_detects_changes_without_rewriting_files_catalogue_or_proof(archive):
    db, root = archive
    before = contents(root)
    assert scan.status(db)["status"] == "idle"
    queued = scan.enqueue(db)
    assert scan.enqueue(db) == queued
    assert scan.run(db, root.parent, root, lambda: False)
    result = scan.status(db)
    assert result["status"] == "completed"
    assert result["id"] == queued["id"]
    assert (result["checked"], result["total"], result["percent"]) == (5, 5, 100)
    assert result["last_success_at"]
    assert result["result"] == dict(added=1, missing=1, moved=1, changed=1, unassigned=1)
    assert not scan.run.__wrapped__(db, root.parent, root, lambda: False)
    assert contents(root) == before
    proof = latest_archive_verification(db, "j", "e")
    assert proof["error_message"] == "verification_invalidated_by_archive_scan"
    assert proof["details"]["supersedes_verification_id"] == "receipt"
    with database_connection(db) as connection:
        assert connection.execute("SELECT status FROM event_archive_verifications WHERE id='receipt'").fetchone()[0] == "verified"
        assert connection.execute("SELECT COUNT(*) FROM files").fetchone()[0] == 0
        assert connection.execute("SELECT COUNT(*) FROM external_change_notices WHERE status='open'").fetchone()[0] == 2


def test_restart_reuses_job_and_failure_preserves_last_success(archive, monkeypatch):
    db, root = archive
    queued = scan.enqueue(db)
    original_hash = scan.bound_sha256

    def interrupted(*args, **kwargs):
        raise InterruptedError("container stopping")

    monkeypatch.setattr(scan, "bound_sha256", interrupted)
    assert scan.run.__wrapped__(db, root.parent, root, lambda: False)
    state = scan.status(db)
    assert (state["id"], state["attempt"], state["status"]) == (queued["id"], 1, "interrupted")
    assert scan.enqueue(db) == state
    assert latest_archive_verification(db, "j", "e")["verified"]
    # Model a killed process whose persisted state says running. A new
    # reservation proves no worker owns that reservation any longer.
    with database_connection(db) as connection:
        scan._save(connection, dict(state, status="running"))
    monkeypatch.setattr(scan, "bound_sha256", original_hash)
    assert scan.run.__wrapped__(db, root.parent, root, lambda: False)
    resumed = scan.status(db)
    assert (resumed["id"], resumed["attempt"], resumed["status"]) == (queued["id"], 2, "completed")
    (root / "unsafe").symlink_to(root / "unassigned.jpg")
    scan.enqueue(db)
    assert scan.run.__wrapped__(db, root.parent, root, lambda: False)
    failed = scan.status(db)
    assert failed["status"] == "failed"
    assert failed["last_success_at"] == resumed["last_success_at"]
    assert failed["result"] == resumed["result"]
    assert "unsafe" in failed["error"]


def test_identical_content_with_multiple_candidates_stays_unassigned():
    events = {"e": ("j", "Trip", "2026/Trip", 1, "proof")}
    expected = {"2026/Trip/a.jpg": {("e", 1, "h")}}
    actual = {"2026/Trip/b.jpg": (1, "h"), "2026/Trip/c.jpg": (1, "h")}
    groups = scan._findings(events, expected, actual)
    assert groups["e"]["counts"] == {"missing": 1, "unassigned": 2}


def test_cancel_hashing_preserves_previous_scan_and_allows_restart(archive, monkeypatch):
    db, root = archive
    scan.enqueue(db)
    assert scan.run(db, root.parent, root, lambda: False)
    previous = scan.status(db)
    before = contents(root)
    with database_connection(db) as connection:
        notices = [tuple(row) for row in connection.execute("SELECT * FROM external_change_notices")]
        proofs = [tuple(row) for row in connection.execute("SELECT * FROM event_archive_verifications")]

    pending = scan.enqueue(db)
    original_hash = scan.bound_sha256
    requested = False

    def request_cancel(descriptor, check_stop, *, progress_callback):
        nonlocal requested
        if not requested:
            assert scan.cancel(db, previous["id"])["status"] == "running"
            assert scan.cancel(db, pending["id"])["status"] == "cancelling"
            assert scan.enqueue(db)["id"] == pending["id"]
            requested = True
        # Also exercise a fast scan that finishes hashing between polls. The
        # final write transaction must still reject cancelled results.
        return original_hash(descriptor, progress_callback=progress_callback)

    monkeypatch.setattr(scan, "bound_sha256", request_cancel)
    assert scan.run(db, root.parent, root, lambda: False)
    cancelled = scan.status(db)
    assert (cancelled["id"], cancelled["status"]) == (pending["id"], "cancelled")
    assert cancelled["last_success_at"] == previous["last_success_at"]
    assert cancelled["result"] == previous["result"]
    assert contents(root) == before
    with database_connection(db) as connection:
        assert [tuple(row) for row in connection.execute("SELECT * FROM external_change_notices")] == notices
        assert [tuple(row) for row in connection.execute("SELECT * FROM event_archive_verifications")] == proofs

    monkeypatch.setattr(scan, "bound_sha256", original_hash)
    replacement = scan.enqueue(db)
    assert replacement["id"] != pending["id"]
    assert scan.cancel(db, pending["id"]) == replacement
    assert scan.run(db, root.parent, root, lambda: False)
    assert scan.status(db)["status"] == "completed"


@pytest.mark.parametrize("phase", ["queued", "interrupted", "running"])
def test_cancel_does_not_restart_after_process_exit(archive, phase):
    db, root = archive
    state = scan.enqueue(db)
    with database_connection(db) as connection:
        scan._save(connection, dict(state, status=phase))
    result = scan.cancel(db, state["id"])
    assert result["status"] == ("cancelling" if phase == "running" else "cancelled")
    with database_connection(db) as connection:
        [raw_state] = connection.execute("SELECT value_json FROM app_settings WHERE setting_key='archive_inventory_scan'").fetchone()
        assert json.loads(raw_state)["status"] == "idle"
    assert scan.run(db, root.parent, root, lambda: False) == (phase == "running")
    assert scan.status(db)["status"] == "cancelled"
    assert latest_archive_verification(db, "j", "e")["verified"]


def test_completed_backup_requires_matching_bytes_manifest_and_journal(archive, monkeypatch):
    from app import legacy_adoption_host as host

    if sys.platform != "linux":
        monkeypatch.setattr(host, "mount_id", lambda fd: os.fstat(fd).st_dev)
    db, root = archive
    job_id, plan_id = "a" * 32, "b" * 32
    holding = root / (".bibliothekar-adoption-" + plan_id)
    holding.mkdir()
    original = holding / "original-xmp-0.xmp"
    original.write_bytes(b"untouched XMP")
    unrelated = holding / "event.json"
    unrelated.write_bytes(b"unknown in holding folder")
    unknown = root / (".bibliothekar-adoption-" + "c" * 32)
    unknown.mkdir()
    (unknown / original.name).write_bytes(original.read_bytes())
    appdata = root.parent / "appdata"
    monkeypatch.setenv("KAMERA_APPDATA", str(appdata))
    package = appdata / "legacy-adoption" / job_id
    package.mkdir(parents=True, mode=0o700)
    manifest = {
        "format": 2, "plan_id": plan_id, "job_id": job_id, "library_id": "main",
        "archive_inode": host.inode(root.stat()), "directories": [], "documents": [],
        "moves": [{"source": "a.xmp", "target": "event/b.xmp", "stamp": host.stamp(original.stat()),
                   "sha256": hash_bytes(original.read_bytes())}],
        "xmp_edits": [{"source": "a.xmp", "target": "event/b.xmp", "size_bytes": 4,
                       "original_sha256": hash_bytes(original.read_bytes()),
                       "content": base64.b64encode(b"edit").decode(), "sha256": hash_bytes(b"edit")}],
    }
    manifest_bytes = host.json_bytes(manifest)
    binding = hash_bytes(manifest_bytes)
    (package / "manifest.json").write_bytes(manifest_bytes)
    (package / "journal.jsonl").touch()
    fd = os.open(package, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with host.Journal(fd, binding) as journal:
            journal.append("holding", "directory_ready", proof=host.inode(holding.stat()))
            journal.append("media:xmp-save:0", "forward_done")
            journal.append("media:xmp-install:0", "forward_done")
            journal.append(None, "completed")
    finally:
        os.close(fd)

    def run_scan():
        scan.enqueue(db)
        assert scan.run(db, root.parent, root, lambda: False)
        result = scan.status(db)
        assert result["status"] == "completed"
        return result

    # Reproduce the prior task containing the genuine original as unassigned.
    before = run_scan()
    with database_connection(db) as connection:
        connection.execute("INSERT OR IGNORE INTO library_identity VALUES (1,'main',?)", (NOW,))
        connection.execute("""
            INSERT INTO legacy_adoption_jobs(
                id,library_id,source_root,source_device,source_inode,archive_root,archive_device,archive_inode,state
            ) VALUES (?,'main','/source',0,0,?,?,?,'inventoried')
            """, (job_id, str(root), *host.inode(root.stat())))
        connection.execute("""
            INSERT INTO legacy_adoption_plans(job_id,id,state,draft_json,events_json)
            VALUES (?,?,'completed','{}','[]')
            """, (job_id, plan_id))
        connection.execute("INSERT INTO legacy_adoption_execution(plan_id,method,phase) VALUES (?,'script','completed')",
                           (plan_id,))
        connection.execute("INSERT INTO legacy_adoption_scripts VALUES (?,?,0,0,?)",
                           (plan_id, binding, json.dumps({"package": str(package)})))

    snapshot = contents(root)
    valid = run_scan()
    assert valid["technical_backups"] == 1
    assert valid["result"]["unassigned"] == before["result"]["unassigned"] - 1
    (unknown / original.name).unlink()
    unrelated.unlink()
    (root / "unassigned.jpg").unlink()
    clean = run_scan()
    assert clean["result"]["unassigned"] == 0
    with database_connection(db) as connection:
        assert connection.execute("""SELECT status FROM external_change_notices
            WHERE notice_key='archive_inventory_scan:unassigned'""").fetchone()[0] == "resolved"
    assert original.read_bytes() == snapshot[original.relative_to(root)]

    (package / "manifest.json").write_bytes(manifest_bytes + b"\n")
    assert run_scan()["result"]["unassigned"] == 1
    (package / "manifest.json").write_bytes(manifest_bytes)
    original.write_bytes(b"malicious XMP")
    os.utime(original, ns=(original.stat().st_atime_ns, manifest["moves"][0]["stamp"][3]))
    assert run_scan()["result"]["unassigned"] == 1
