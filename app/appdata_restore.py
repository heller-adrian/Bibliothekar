"""Requalify a copied AppData backup on its original installation and mounts."""
from contextlib import ExitStack, closing
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import sqlite3
import stat

from app import appdata, root_operations as ro
from app.database_diagnostics import inspect as inspect_database
from app.legacy_adoption_mode import active_adoption, pending_initial_setup
from app.managed_storage_health import inspect_storage
from app.private_storage_security import qualified


CONFIRMATION = 'RESTORE MATCHING APPDATA'
_ROLES = ('config', 'database', 'logs')


def candidates(status):
    base = appdata.root()
    issues = status.get('issues', ())
    if not base or not issues or status.get('ready') or status.get('can_initialize'):
        return []
    allowed = {str(base / name): 'appdata_' + name for name in _ROLES}
    if not all(issue.get('code') == 'identity_changed' and issue.get('expected_identity')
               and issue.get('key') == allowed.get(issue.get('path')) for issue in issues):
        return []
    return sorted(issue['path'] for issue in issues)


def _file_proof(path):
    with qualified(path) as (fd, check):
        def identity():
            item = os.fstat(fd)
            if not stat.S_ISREG(item.st_mode) or item.st_nlink != 1:
                raise ro.RootOperationError('appdata_restore_file_invalid: ' + str(path))
            return (item.st_dev, item.st_ino, item.st_size, item.st_mtime_ns, item.st_ctime_ns)

        before = identity()
        with os.fdopen(os.dup(fd), 'rb') as stream:
            digest = file_digest(stream, 'sha256').hexdigest()
        check()
        if identity() != before:
            raise ro.RootOperationError('appdata_restore_file_changed: ' + str(path))
        return {'identity': before, 'sha256': digest}


def _database_proof(path):
    proofs = {str(path): _file_proof(path)}
    wal = path.with_name(path.name + '-wal')
    if wal.exists() or wal.is_symlink():
        proofs[str(wal)] = _file_proof(wal)
    return proofs


def _evidence(workspace, parent, database, registry):
    manifest = appdata.verify(workspace)
    if not manifest or manifest.get('phase') != 'ready':
        raise ro.RootOperationError('appdata_restore_instance_unproven')
    state = ro._state(parent, workspace)
    ro._assert_startable(parent)
    if appdata.pending_operations(workspace, all_records=True) or any(parent.glob('mutation*.json')):
        raise ro.RootOperationError('appdata_restore_pending_operations')
    changed = candidates(inspect_storage(workspace, database=database))
    if not changed:
        raise ro.RootOperationError('appdata_restore_anchors_not_qualified')

    base = appdata.root()
    config = Path(os.environ['KAMERA_CONFIG']).absolute()
    db_root = base / 'database'
    if not config.is_relative_to(base / 'config') or not registry.is_relative_to(db_root):
        raise ro.RootOperationError('appdata_restore_layout_mismatch')
    with closing(sqlite3.connect(registry.as_uri() + '?mode=ro', uri=True)) as connection:
        registered = connection.execute(
            'SELECT library_id,database_path FROM libraries WHERE workspace_root=? AND is_registered=1 ORDER BY library_id',
            (str(workspace),),
        ).fetchall()
    databases = {Path(path).absolute() for _, path in registered}
    if database not in databases or not all(path.is_relative_to(db_root) for path in databases):
        raise ro.RootOperationError('appdata_restore_catalogue_binding_invalid')
    if active_adoption(registry) or pending_initial_setup(registry):
        raise ro.RootOperationError('appdata_restore_pending_adoption')
    ro.assert_no_pending(workspace, sorted(databases))

    files = {str(config): _file_proof(config)}
    for path in sorted(databases | {registry}):
        before = _database_proof(path)
        report = inspect_database(path, kind='registry' if path == registry else 'catalogue')
        if report['integrity'] != ['ok'] or report['foreign_key_violations'] or not report['schema_current']:
            raise ro.RootOperationError('appdata_restore_catalogue_invalid: ' + str(path))
        if _database_proof(path) != before:
            raise ro.RootOperationError('appdata_restore_file_changed: ' + str(path))
        files.update(before)

    anchors = {}
    for name in changed:
        path = Path(name)
        old = state['structural_anchors'][name]
        with qualified(path, directory=True) as (fd, check):
            info = os.fstat(fd)
            current = {'identity': [info.st_dev, info.st_ino], 'mount': appdata.mount(path)}
            if old['mount'] != current['mount'] or not os.access(path, os.R_OK | os.W_OK | os.X_OK):
                raise ro.RootOperationError('appdata_restore_mount_changed: ' + name)
            check()
        anchors[name] = {'previous': old['identity'], **current}
    proof = {
        'instance_id': manifest['instance_id'], 'workspace': str(workspace),
        'source_state': sha256(json.dumps(state, sort_keys=True).encode()).hexdigest(),
        'anchors': anchors, 'libraries': [library_id for library_id, _ in registered],
        'files': files,
    }
    plan = {'paths': changed, 'libraries': proof['libraries'],
            'token': sha256(json.dumps(proof, sort_keys=True).encode()).hexdigest()}
    return state, plan, proof


def qualify(workspace, database, registry, *, confirmation=None, token=None):
    workspace = Path(workspace).absolute()
    database, registry = Path(database).absolute(), Path(registry).absolute()
    # A preview must not create administrative folders or claim new storage.
    parent = ro._control_location(workspace)
    if not (parent / 'state.json').is_file():
        raise ro.RootOperationError('appdata_restore_control_missing')
    with ExitStack() as locks:
        for lock in ('workspace.lock', 'shared.lock', 'state.lock'):
            locks.enter_context(ro._lock(parent / lock, exclusive=True))
        state, plan, proof = _evidence(workspace, parent, database, registry)
        if confirmation is None:
            return plan
        if confirmation != CONFIRMATION or token != plan['token']:
            raise ro.RootOperationError('appdata_restore_confirmation_stale')
        for path, record in proof['anchors'].items():
            state['structural_anchors'][path].update(identity=record['identity'])
            if path in state['bindings']:
                state['bindings'][path] = record['identity']
        state.setdefault('appdata_restore_history', []).append({
            **proof, 'confirmed_at': datetime.now(timezone.utc).isoformat(), 'token': token,
        })
        ro._write(parent / 'state.json', state)
        return {**plan, 'restored': True}
