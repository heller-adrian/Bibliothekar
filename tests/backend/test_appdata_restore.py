import json
from pathlib import Path
import shutil

import pytest

from app import appdata, appdata_restore, root_operations as ro
from app.database import initialize_database
from app.library_registry import adopt_main_library, initialize_library_registry
from app.managed_storage_health import inspect_storage
from app.storage_anchors import pin
from app.storage_warning_ui import storage_warning_html
from app.workspace_layout import ensure_workspace_layout


@pytest.fixture
def copied_backup(tmp_path, monkeypatch):
    base, workspace, archive = (tmp_path / name for name in ('appdata', 'workspace', 'archive'))
    for folder in (base, workspace, archive, base / 'removable-sources'):
        folder.mkdir()
    database = base / 'database/kamera.sqlite3'
    registry = base / 'database/bibliothekar-global.sqlite3'
    config = base / 'config/settings.json'
    for key, path in {
        'KAMERA_APPDATA': base, 'KAMERA_WORKSPACE': workspace, 'KAMERA_CONFIG': config,
        'KAMERA_DATABASE_DIR': database.parent, 'KAMERA_REGISTRY_DATABASE': registry,
        'KAMERA_LOG_DIR': base / 'logs', 'KAMERA_REMOVABLE_ROOT': base / 'removable-sources',
        'KAMERA_REMOVABLE_MOUNT_ROOT': base / 'removable-sources',
    }.items():
        monkeypatch.setenv(key, str(path))
    appdata.prepare()
    config.write_text('{}')
    use = ensure_workspace_layout(workspace)
    work = Path(use['workspaces_root']) / 'main'
    work.mkdir(exist_ok=True)
    initialize_database(database)
    initialize_library_registry(registry)
    adopt_main_library(registry, database_path=database, workspace_root=workspace, work_root=work, archive_root=archive)
    appdata.claim(workspace)
    pin(workspace)
    appdata.finish(workspace)
    (archive / 'photo.JPG').write_bytes(b'synthetic archived original')
    assert inspect_storage(workspace, database=database)['ready']
    for name in ('config', 'database', 'logs'):
        live = base / name
        prior = tmp_path / ('original-' + name)
        live.rename(prior)
        shutil.copytree(prior, live)
    return base, workspace, database, registry, archive


def test_copied_appdata_rebind_preserves_catalogues_and_is_audited(copied_backup):
    base, workspace, database, registry, archive = copied_backup
    parent = ro._control_location(workspace)
    before = ro._read(parent / 'state.json')
    status = inspect_storage(workspace, database=database)
    assert {(i['code'], i['path']) for i in status['issues']} == {
        ('identity_changed', str(base / name)) for name in ('config', 'database', 'logs')}
    assert 'id="storage-appdata-restore"' in storage_warning_html(status)
    plan = appdata_restore.qualify(workspace, database, registry)
    assert plan['libraries'] == ['main']
    assert ro._read(parent / 'state.json') == before
    backup_bytes = {path: path.read_bytes() for path in (database, registry, archive / 'photo.JPG')}
    result = appdata_restore.qualify(workspace, database, registry,
                                    confirmation=appdata_restore.CONFIRMATION, token=plan['token'])
    assert result['restored']
    assert inspect_storage(workspace, database=database)['ready']
    after = ro._read(parent / 'state.json')
    [receipt] = after['appdata_restore_history']
    assert receipt['libraries'] == ['main']
    assert after['generation'] == before['generation']
    assert {path: path.read_bytes() for path in backup_bytes} == backup_bytes
    assert {key: value for key, value in after['structural_anchors'].items() if key not in plan['paths']} == {
        key: value for key, value in before['structural_anchors'].items() if key not in plan['paths']}


def test_restore_refuses_stale_preview_and_existing_operation(copied_backup):
    base, workspace, database, registry, _ = copied_backup
    parent = ro._control_location(workspace)
    before = (parent / 'state.json').read_bytes()
    plan = appdata_restore.qualify(workspace, database, registry)
    (base / 'config/settings.json').write_text(json.dumps({'storage': {'processing_buffer_percent': 9}}))
    with pytest.raises(ro.RootOperationError, match='confirmation_stale'):
        appdata_restore.qualify(workspace, database, registry,
                                confirmation=appdata_restore.CONFIRMATION, token=plan['token'])
    ro._write(parent / 'operation-synthetic.json', {'kind': 'unknown'})
    with pytest.raises(ro.RootOperationError, match='pending_operations'):
        appdata_restore.qualify(workspace, database, registry)
    assert (parent / 'state.json').read_bytes() == before


def test_recovery_api_requires_owner_session_and_csrf(copied_backup, monkeypatch):
    from fastapi.testclient import TestClient
    from app import main

    _, workspace, database, registry, _ = copied_backup
    monkeypatch.setattr(main, 'WORKSPACE_PATH', workspace)
    monkeypatch.setattr(main, 'DATABASE_FILE', database)
    monkeypatch.setattr(main, 'REGISTRY_DATABASE_FILE', registry)
    monkeypatch.setenv('BIBLIOTHEKAR_AUTH_TEST_BYPASS', 'false')
    password = 'synthetic-appdata-test-password'
    monkeypatch.setenv('BIBLIOTHEKAR_ADMIN_PASSWORD', password)
    client = TestClient(main.app)
    endpoint = '/api/settings/appdata-restore'
    assert client.get(endpoint).status_code == 401
    assert client.post(endpoint, json={}).status_code == 401
    assert client.post('/auth/login', json={'password': password}).status_code == 200
    preview = client.get(endpoint)
    assert preview.status_code == 200, preview.text
    payload = {'token': preview.json()['token'], 'confirmation': appdata_restore.CONFIRMATION}
    assert client.post(endpoint, json=payload).status_code == 403
    restarts = []
    monkeypatch.setattr(main, 'startup_database', lambda: restarts.append(True))
    monkeypatch.setattr(main, 'DATABASE_INITIALIZATION_ERROR', None)
    confirmed = client.post(endpoint, json=payload, headers={
        'X-Bibliothekar-CSRF': client.cookies['bibliothekar_csrf'],
    })
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()['storage_health']['ready'] and restarts == [True]
