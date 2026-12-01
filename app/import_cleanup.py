"""Qualification for removing terminal imports and retiring refused RC4/RC5 cleanups."""

from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat

from app.import_publication import _parent
from app.operation_health import read_connection


DISCARD_FUNCTION = 'app.main._discard_terminal_import_job'


def valid_job_id(job_id):
    return re.fullmatch(r'[a-zA-Z0-9_-]+', job_id) is not None


def _raise_walk_error(error):
    raise error


def _staging_blocker(staging):
    with _parent(staging) as (parent, name):
        initial = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISDIR(initial.st_mode) or initial.st_dev != os.fstat(parent).st_dev:
            return 'unverified_staging'
        visited = False
        try:
            for _, directories, files, fd in os.fwalk(name, dir_fd=parent, onerror=_raise_walk_error):
                visited = True
                for directory in directories:
                    info = os.stat(directory, dir_fd=fd, follow_symlinks=False)
                    if not stat.S_ISDIR(info.st_mode) or info.st_dev != initial.st_dev:
                        return 'unverified_staging'
                for filename in files:
                    mode = os.stat(filename, dir_fd=fd, follow_symlinks=False).st_mode
                    return 'retained_staging' if stat.S_ISREG(mode) else 'unverified_staging'
            current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            return 'unverified_staging'
        if not visited or not os.path.samestat(initial, current):
            return 'unverified_staging'
    return None


def discard_blocker(database, staging, protocol, job_id):
    if not valid_job_id(job_id):
        return 'unverified_staging'
    try:
        with closing(read_connection(database)) as connection:
            if connection.execute('SELECT 1 FROM files WHERE job_id = ? LIMIT 1', (job_id,)).fetchone():
                return 'registered_files'
        try:
            blocker = _staging_blocker(staging)
        except FileNotFoundError:
            blocker = None
        if blocker:
            return blocker
        with _parent(protocol / 'move-journal.json') as (fd, name):
            os.stat(name, dir_fd=fd, follow_symlinks=False)
        return 'retained_protocol'
    except FileNotFoundError:
        return None
    except OSError:
        return 'unverified_staging'


def remove_empty_staging(staging):
    if not os.path.lexists(staging):
        return
    with _parent(staging) as (parent, name):
        device = os.fstat(parent).st_dev
        for _, directories, files, fd in os.fwalk(
            name, topdown=False, dir_fd=parent, onerror=_raise_walk_error,
        ):
            if files or os.fstat(fd).st_dev != device:
                raise ValueError('Import-Staging wurde während der Bereinigung verändert.')
            for directory in directories:
                os.rmdir(directory, dir_fd=fd)
        os.rmdir(name, dir_fd=parent)


def recover_refused_discard(workspace, registry, logs, database, pending):
    """Retire only an exact abandoned cleanup with a positive pre-write refusal.

    The legacy implementation required both an empty staging tree and no
    registered files before its first mutation. These are positive witnesses
    of the refusal path. A missing job or an empty tree alone cannot establish
    that a cleanup passed its last write. Never replay a delete at startup.
    """
    from app import root_operations as ro
    from app.database_diagnostics import inspect as inspect_database
    from app.import_recovery import _catalogue_identity
    from app.managed_storage_health import require_pinned_storage
    from app.storage_anchors import check_active
    from app.storage_config import load_storage_settings, storage_paths
    from app.workspace_layout import BACKUP_DIRECTORY_NAME

    ids = pending['ids']
    job_id = ids.get('job_id', '')
    if (pending['library'] != 'main' or pending['database'] != str(Path(database).absolute())
            or set(ids) != {'function', 'job_id'} or not isinstance(job_id, str) or not valid_job_id(job_id)):
        return False

    root = Path(workspace).absolute()
    root, parent = ro._control(root)
    path = Path(pending['path'])
    if path.parent != parent:
        return False
    require_pinned_storage(root)
    with (ro._lock(parent / 'workspace.lock', exclusive=True),
          ro._lock(parent / 'shared.lock', exclusive=True),
          ro._lock(path.with_suffix('.lock'), exclusive=True),
          ro._lock(parent / 'state.lock', exclusive=True, wait=True)):
        ro._assert_startable(parent)
        state = ro._state(parent, root)
        record = ro._read(path, None)
        if (record is None or sha256(json.dumps(record, sort_keys=True).encode()).hexdigest() != pending['record_sha256']
                or record.get('shared') is not True or 'effect_resources' in record
                or record['generation'] != [state['generation'], state['libraries'].get('main', 0)]):
            return False
        check_active(root, parent)
        identities = (_catalogue_identity(database), _catalogue_identity(registry))
        for db, kind in ((database, 'catalogue'), (registry, 'registry')):
            health = inspect_database(db, kind=kind)
            if not health['consistent'] or not health['schema_current']:
                return False
        with closing(read_connection(registry)) as connection:
            owner = connection.execute(
                "SELECT * FROM libraries WHERE library_id='main' AND is_registered=1",
            ).fetchone()
        if owner is None or (owner['workspace_root'], owner['database_path']) != (str(root), str(Path(database).absolute())):
            return False
        required = {str(root), owner['work_root'], owner['archive_root'],
                    *(str(root / name) for name in load_storage_settings(workspace_root=root).values())}
        bindings = record['bindings']
        if set(bindings) != required or any(identity is None or state['bindings'].get(name) != identity
                                            for name, identity in bindings.items()):
            return False
        ro._check(bindings)
        with closing(read_connection(database)) as connection:
            owner = connection.execute('SELECT library_id FROM library_identity WHERE singleton = 1').fetchone()
            job = connection.execute('SELECT kind,operation,state FROM jobs WHERE id = ?', (job_id,)).fetchone()
        if (owner is None or owner['library_id'] != 'main' or job is None
                or job['kind'] != 'sd_import' or job['operation'] != 'folder_import'
                or job['state'] not in {'failed', 'interrupted'}):
            return False
        backup = storage_paths(root)['backup_root']
        legacy_alias = root / BACKUP_DIRECTORY_NAME
        if legacy_alias.is_symlink() and legacy_alias.resolve() != backup:
            return False
        staging = backup / '.incoming' / job_id
        protocol = Path(logs) / 'backups' / job_id
        reason = discard_blocker(database, staging, protocol, job_id)
        if reason not in {'registered_files', 'retained_staging'}:
            return False
        if (_catalogue_identity(database), _catalogue_identity(registry)) != identities:
            return False
        ro._check(bindings)
        check_active(root, parent)
        if ro._read(path, None) != record or discard_blocker(database, staging, protocol, job_id) != reason:
            return False
        receipt_path = parent / ('import-cleanup-refused-' + record['reservation_id'] + '.json')
        receipt = {'reservation': record, 'disposition': 'blocked_before_cleanup', 'reason': reason}
        old = ro._read(receipt_path, None)
        if old is not None and old != receipt:
            return False
        if old is None:
            ro._write(receipt_path, receipt)
        path.unlink()
        ro._sync(parent)
        return True
