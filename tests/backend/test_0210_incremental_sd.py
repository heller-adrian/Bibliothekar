from __future__ import annotations

from tests.backend.release_contract import EXPECTED_RELEASE_VERSION

from app import __version__ as PACKAGE_VERSION
from pathlib import Path
import hashlib
import json
import subprocess

from app import main
from app.database import (
    create_job,
    get_job,
    initialize_database,
    list_imported_source_files,
    store_imported_source_files,
)
from app import source_helper


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_0210_version_and_schema(tmp_path: Path):
    assert main.APP_VERSION == PACKAGE_VERSION
    assert main.RELEASE_VERSION == EXPECTED_RELEASE_VERSION
    db = tmp_path / "kamera.sqlite3"
    status = initialize_database(db)
    assert 38 in status["applied_versions"]
    assert max(status["applied_versions"]) >= 38
    assert "imported_source_files" in status["tables"]


def test_create_job_keeps_source_device_id(tmp_path: Path):
    db = tmp_path / "kamera.sqlite3"
    initialize_database(db)
    create_job(
        db,
        job_id="JOB_1",
        kind="sd_import",
        trigger_type="manual",
        operation="folder_import",
        source_path="/media/card",
        source_device_id="ABCD-1234",
    )
    assert get_job(db, "JOB_1")["source_device_id"] == "ABCD-1234"


def test_import_history_persists_exact_file_identity(tmp_path: Path):
    db = tmp_path / "kamera.sqlite3"
    initialize_database(db)
    store_imported_source_files(
        db,
        source_device_id="CARD-1",
        job_id="JOB-OLD",
        entries=[{
            "relative_path": "DCIM/101_FUJI/DSCF0001.JPG",
            "size_bytes": 4,
            "modified_at_ns": 123,
            "sha256": _sha(b"same"),
        }],
    )
    rows = list_imported_source_files(db, "CARD-1")
    assert len(rows) == 1
    assert rows[0]["relative_path"].endswith("DSCF0001.JPG")
    assert rows[0]["sha256"] == _sha(b"same")


def test_import_source_summary_counts_old_new_changed(tmp_path: Path, monkeypatch):
    db = tmp_path / "kamera.sqlite3"
    initialize_database(db)
    root = tmp_path / "removable"
    card = root / "CARD-1"
    card.mkdir(parents=True)
    old = card / "old.jpg"
    new = card / "new.jpg"
    changed = card / "changed.jpg"
    old.write_bytes(b"old")
    new.write_bytes(b"new")
    changed.write_bytes(b"changed-now")

    old_stat = old.stat()
    changed_stat = changed.stat()
    store_imported_source_files(
        db,
        source_device_id="CARD-1",
        job_id="JOB-OLD",
        entries=[
            {
                "relative_path": "old.jpg",
                "size_bytes": old_stat.st_size,
                "modified_at_ns": old_stat.st_mtime_ns,
                "sha256": _sha(b"old"),
            },
            {
                "relative_path": "changed.jpg",
                "size_bytes": changed_stat.st_size + 1,
                "modified_at_ns": changed_stat.st_mtime_ns - 1,
                "sha256": _sha(b"different"),
            },
        ],
    )
    monkeypatch.setattr(main, "DATABASE_FILE", db)
    summary = main.import_source_summary(card, "removable", root)
    assert summary["already_imported_file_count"] == 1
    assert summary["new_file_count"] == 1
    assert summary["changed_file_count"] == 1


def test_source_helper_rejects_stale_mount_for_current_device(monkeypatch):
    data = {
        "blockdevices": [{
            "name": "/dev/sde",
            "path": "/dev/sde",
            "type": "disk",
            "size": 32_000_000_000,
            "rm": True,
            "hotplug": True,
            "tran": "usb",
            "model": "MassStorageClass",
            "vendor": "",
            "serial": "",
            "children": [{
                "name": "/dev/sde1",
                "path": "/dev/sde1",
                "type": "part",
                "fstype": "vfat",
                "size": 32_000_000_000,
                "uuid": "",
                "label": "",
                "mountpoints": [],
            }],
        }]
    }
    monkeypatch.setattr(source_helper, "lsblk", lambda: data)
    calls: list[tuple[str, ...]] = []

    def fake_run(*args: str, check: bool = True):
        calls.append(tuple(args))
        if "--submounts" in args:
            return subprocess.CompletedProcess(args, 0, json.dumps({"filesystems": []}), "")
        if "findmnt" in args and "--target" in args:
            return subprocess.CompletedProcess(
                args,
                0,
                json.dumps({"filesystems": [{
                    "target": str(source_helper.HOST_MOUNT_ROOT / "dev-sde1"),
                    "source": "/dev/sdf1",
                    "fstype": "vfat",
                    "options": "ro,nosuid,nodev,noexec",
                }]}),
                "",
            )
        return subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(source_helper, "run", fake_run)
    devices = source_helper.devices()
    assert len(devices) == 1
    assert devices[0]["device_path"] == "/dev/sde1"
    assert devices[0]["mounted"] is False
    assert not any("umount" in call for call in calls)  # Foreign mounts are preserved.
def test_source_browser_preview_needs_no_catalogue(monkeypatch, tmp_path):
    source = tmp_path / 'source'
    source.mkdir()
    (source / 'A.JPG').write_bytes(b'image')
    (source / 'notes.txt').write_bytes(b'notes')
    (source / 'link.JPG').symlink_to(source / 'A.JPG')
    (source / 'visible').mkdir()
    (source / '.hidden').mkdir()
    (source / 'folder-link').symlink_to(source / 'visible', target_is_directory=True)
    monkeypatch.setattr(main, 'NAS_SOURCE_ROOT', tmp_path)

    def forbidden(*args, **kwargs):
        raise AssertionError('Folder navigation must not read import history or the catalogue')
    monkeypatch.setattr(main, 'list_imported_source_files', forbidden)
    monkeypatch.setattr(main, 'database_connection', forbidden)
    monkeypatch.setattr(main, 'quick_source_signature', forbidden)

    listing = main.api_source_folders('nas', 'source')
    assert listing['directories'] == [{'name': 'visible', 'relative_path': 'source/visible'}]
    preview = main.api_source_folder_summary('nas', 'source', preview=True)
    assert (preview['file_count'], preview['media_file_count'], preview['total_size_bytes']) == (2, 1, 10)


def test_workspace_backup_picker_avoids_file_qualification(monkeypatch, tmp_path):
    job = {'id': 'import', 'kind': 'sd_import', 'operation': 'folder_import', 'state': 'completed'}
    monkeypatch.setattr(main, 'list_jobs', lambda: [dict(job)])
    monkeypatch.setattr(main, 'list_backup_lifecycles', lambda *args, **kwargs: [])
    monkeypatch.setattr(main, 'workspace_backup_root', lambda *_: tmp_path)
    checked = []
    def qualify(*args):
        checked.append(args[-1])
        return {'allowed': True}
    monkeypatch.setattr(main, 'backup_deletion_status', qualify)
    assert main.api_jobs(observe_workspace=False, include_backup_deletion=False)['jobs'][0]['id'] == 'import'
    assert checked == []
    assert main.api_jobs(observe_workspace=False)['jobs'][0]['backup_delete_allowed']
    assert checked == ['import']


def test_sd_import_skips_only_confirmed_fujifilm_activity_logs(tmp_path):
    from app.folder_import import preflight_folder_import, quick_source_signature
    from app.pipeline import source_manifest

    card, workspace = tmp_path / 'card', tmp_path / 'workspace'
    (card / 'ACTIVITY').mkdir(parents=True)
    workspace.mkdir()
    known = card / 'ACTIVITY' / '26091500.LOG'
    header = b'H:"XLOG",VER:"0001",MFR:"FUJIFILM",MDL:"X-H2S"\n'
    known.write_bytes(header)
    kept = {'ACTIVITY/26091501.LOG', 'ACTIVITY/26091500.RAF', 'ACTIVITY/26091500.JPG',
            'ACTIVITY/26091500.XMP', 'DCIM/ACTIVITY/26091500.LOG', 'DCIM/notes.LOG'}
    for relative in kept:
        item = card / relative
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_bytes(header if relative.startswith('DCIM/') else b'ordinary data')
    assert {row['relative_path'] for row in source_manifest(card, sd_card=True)} == kept
    assert {row['relative_path'] for row in source_manifest(card)} == kept | {'ACTIVITY/26091500.LOG'}
    with_log = quick_source_signature(card, sd_card=True)
    known.write_bytes(header + b'new camera activity')
    assert quick_source_signature(card, sd_card=True) == with_log
    size = preflight_folder_import(card, workspace, workspace, processing_buffer_percent=0,
                                   safety_reserve_gib=0, sd_card=True)
    assert size['source_bytes'] == sum((card / relative).stat().st_size for relative in kept)
