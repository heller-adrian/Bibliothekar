"""Discard only copies created by a cancelled, unpublished import."""

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import stat

from app import root_operations as ro
from app.database import database_connection, utc_now_iso
from app.import_cleanup import valid_job_id
from app.import_publication import _parent
from app.import_recovery import _catalogue_identity, import_staging_is_passive, read_record, relative
from app.managed_directory_names import NAME_PAIRS
from app.operation_health import read_connection
from app.pipeline import PipelineError, append_log
from app.storage_config import storage_paths


WORKER = 'app.main.process_claimed_job'
ACTIVE_STATES = ('copying', 'verifying', 'backup_verified', 'analyzing_metadata', 'organizing')


def _identity(info):
    kind = stat.S_IFMT(info.st_mode)
    if kind == stat.S_IFDIR:
        return [info.st_dev, info.st_ino, kind]
    if kind != stat.S_IFREG or info.st_nlink != 1:
        raise PipelineError('Unsafe entry in cancelled import staging.')
    return [info.st_dev, info.st_ino, kind, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def _contents(stage):
    def raise_error(error):
        raise error

    tree = {}
    with _parent(stage) as (parent, name):
        incoming = _identity(os.fstat(parent))
        try:
            root = _identity(os.stat(name, dir_fd=parent, follow_symlinks=False))
        except FileNotFoundError:
            return incoming, tree
        if root[2] != stat.S_IFDIR or root[0] != incoming[0]:
            raise PipelineError('Invalid cancelled import staging root.')
        for path, dirs, files, fd in os.fwalk(name, dir_fd=parent, onerror=raise_error):
            folder = Path(path).relative_to(name)
            identity = _identity(os.fstat(fd))
            if identity[0] != root[0]:
                raise PipelineError('Unexpected filesystem in cancelled import staging.')
            tree[folder.as_posix()] = identity
            for entry in dirs + files:
                identity = _identity(os.stat(entry, dir_fd=fd, follow_symlinks=False))
                if identity[0] != root[0]:
                    raise PipelineError('Unexpected filesystem in cancelled import staging.')
                tree[(folder / entry).as_posix()] = identity
        if tree.get('.') != root:
            raise PipelineError('Cancelled import staging root changed during inspection.')
    return incoming, tree


def _remove_proven_copies(stage, intent, check_roots, source_stamps=None):
    incoming, tree = _contents(stage)
    expected = intent['entries']
    if incoming != intent['incoming'] or any(expected.get(name) != identity for name, identity in tree.items()):
        raise PipelineError('Cancelled import staging changed after qualification.')
    source = Path(intent['source'])
    if source_stamps is None:
        source_stamps = {
            name: _verify_source_copy(source / relative(entry['relative_path']), stage / name, entry, tree[name])
            for name, entry in intent['media'].items() if name in tree
        }
    for name in sorted(tree, key=lambda value: (value == '.', -len(Path(value).parts))):
        identity = tree[name]
        path = stage / name
        check_roots()
        if name in source_stamps:
            with _parent(source / relative(intent['media'][name]['relative_path'])) as (parent, leaf):
                if _source_stamp(os.stat(leaf, dir_fd=parent, follow_symlinks=False)) != source_stamps[name]:
                    raise PipelineError('Cancelled import source changed before staged copy removal.')
        with _parent(path) as (parent, leaf):
            owner = incoming if name == '.' else expected[Path(name).parent.as_posix()]
            if (_identity(os.fstat(parent)) != owner
                    or _identity(os.stat(leaf, dir_fd=parent, follow_symlinks=False)) != identity):
                raise PipelineError('Cancelled import staging changed during cleanup.')
            if identity[2] == stat.S_IFDIR:
                os.rmdir(leaf, dir_fd=parent)
            else:
                os.unlink(leaf, dir_fd=parent)
            os.fsync(parent)


def _source_stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _verify_source_copy(source, staged, entry, identity):
    # A partial copy is disposable only if all of its bytes are still at the
    # source and the *full* source matches the original SHA-256 manifest.
    with _parent(source) as (source_parent, source_name), _parent(staged) as (staged_parent, staged_name):
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with (os.fdopen(os.open(source_name, flags, dir_fd=source_parent), 'rb') as original,
              os.fdopen(os.open(staged_name, flags, dir_fd=staged_parent), 'rb') as copy):
            before = os.fstat(original.fileno())
            if (not stat.S_ISREG(before.st_mode) or before.st_size != entry['size_bytes']
                    or identity[3] > before.st_size or _identity(os.fstat(copy.fileno())) != identity
                    or os.path.samestat(before, os.fstat(copy.fileno()))):
                raise PipelineError('Cancelled import copy or original has changed.')
            digest = hashlib.sha256()
            remaining = identity[3]
            while block := original.read(1024 * 1024):
                digest.update(block)
                size = min(len(block), remaining)
                if size and copy.read(size) != block[:size]:
                    raise PipelineError('Cancelled import copy differs from its original.')
                remaining -= size
            if (remaining or digest.hexdigest() != entry['sha256']
                    or _source_stamp(before) != _source_stamp(os.fstat(original.fileno()))
                    or _source_stamp(before) != _source_stamp(os.stat(source_name, dir_fd=source_parent, follow_symlinks=False))
                    or _identity(os.fstat(copy.fileno())) != identity):
                raise PipelineError('Cancelled import original no longer matches the manifest.')
            return _source_stamp(before)


def _intent_path(parent, record):
    return parent / ('import-cancel-cleanup-' + record['reservation_id'] + '.json')


def prepare(database, registry, workspace, logs, job_id, source, owned):
    """Prove the rollback and record the precise deletion set before mutating it."""
    record = next((record for record in reversed(ro._ACTIVE.get())
                   if record['kind'] == 'import' and record['ids'] == {'function': WORKER, 'job_id': job_id}), None)
    if (record is None or record['_ephemeral'] or record['library'] != 'main'
            or record['database'] != str(Path(database).absolute()) or not valid_job_id(job_id)):
        raise PipelineError('Cancelled import has no durable worker reservation.')
    if not import_staging_is_passive(database, registry, workspace, logs, job_id,
                                    worker_cancelled=True, explain=True):
        raise PipelineError('Cancelled import has unqualified staging or published files.')
    stage = storage_paths(Path(workspace))['backup_root'] / '.incoming' / job_id
    incoming, tree = _contents(stage)
    if tree.get('.', [])[:2] != owned.get(stage):
        raise PipelineError('Cancelled import staging belongs to another operation.')
    protocols = [name for name in NAME_PAIRS['import_protocol'] if name in tree]
    if len(protocols) != 1:
        raise PipelineError('Cancelled import protocol is ambiguous.')
    protocol = protocols[0]
    status = read_record(stage / protocol / 'status.json')
    if (status.get('job_id'), status.get('source_path')) != (job_id, str(source)):
        raise PipelineError('Cancelled import protocol does not bind the original source.')
    manifest_path = f'{protocol}/manifest.json'
    entries = {}
    if manifest_path in tree:
        manifest = read_record(stage / manifest_path)
        if manifest.get('job_id') != job_id:
            raise PipelineError('Cancelled import manifest belongs to another job.')
        entries = {relative(item['relative_path']): item for item in manifest['files']}
    allowed = {'.', 'Original', protocol, 'move-journal.json', manifest_path,
               f'{protocol}/status.json', f'{protocol}/snapshot.json'}
    directories = {(Path('Original') / name).as_posix()
                   for entry in entries for name in Path(entry).parents if name != Path('.')}
    media = {}
    source_stamps = {}
    for name, identity in tree.items():
        if name in allowed:
            continue
        entry = entries.get(name.removeprefix('Original/')) if name.startswith('Original/') else None
        if identity[2] == stat.S_IFDIR and name in directories:
            continue
        if entry is None or identity[2] != stat.S_IFREG or identity[:2] != owned.get(stage / name):
            raise PipelineError('Unowned entry in cancelled import staging: ' + name)
        media[name] = {key: entry[key] for key in ('relative_path', 'size_bytes', 'sha256')}
        source_relative = relative(entry['relative_path'])
        try:
            source_stamps[name] = _verify_source_copy(source / source_relative, stage / name, entry, identity)
        except (OSError, PipelineError) as error:
            raise PipelineError(f'{source_relative}: {error}') from error
    reservation = {key: value for key, value in record.items() if not key.startswith('_')}
    path = _intent_path(record['_parent'], reservation)
    intent = {'reservation': reservation, 'database_identity': _catalogue_identity(database),
              'incoming': incoming, 'entries': tree, 'source': str(source), 'media': media}
    if ro._read(path) is not None:
        raise PipelineError('Cancelled import already has a cleanup record.')
    return stage, path, intent, source_stamps


def discard(database, job_id, stage, path, intent, source_stamps, *, logs=None):
    ro.validate_active_roots()
    ro._write(path, intent)
    _remove_proven_copies(stage, intent, ro.validate_active_roots, source_stamps)
    _finish_intent(path, intent)
    mark_cancelled(database, job_id, logs=logs)


def _finish_intent(path, intent):
    # Keep a small durable receipt so startup can retire the worker even if
    # the process exits between removing the envelope and committing SQLite.
    ro._write(path, {key: intent[key] for key in ('reservation', 'database_identity', 'incoming')}
              | {'complete': True})


def mark_cancelled(database, job_id, *, logs=None, refusal=None):
    from app.import_recovery import LEGACY_CANCEL_MESSAGE

    placeholders = ','.join('?' for _ in ACTIVE_STATES)
    now = utc_now_iso()
    retained = refusal is not None
    phase = 'staging_retained' if retained else 'cancelled'
    outcome = {'outcome': 'retained' if retained else 'cleaned'}
    if retained:
        outcome['reason'] = str(refusal)
    message = 'Abgebrochen, Kopien zur Prüfung behalten' if retained else 'Abgebrochen und bereinigt'
    if logs is not None:
        append_log(logs, {
            'time': now, 'job_id': job_id, 'state': 'cancelled', 'stage': phase,
            'import_mode': 'folder', 'import_cancellation': outcome,
        })
    with database_connection(database) as connection:
        changed = connection.execute(
            f"""UPDATE jobs SET state='failed',stage=?,history_hidden=?,
                error_message=?,progress_message=?,updated_at=?,finished_at=?,
                result_json=json_set(COALESCE(result_json, '{{}}'), '$.import_cancellation', json(?))
                WHERE id=? AND operation='folder_import' AND state IN ({placeholders})""",
            (phase, int(not retained), LEGACY_CANCEL_MESSAGE if retained else None,
             message, now, now, json.dumps(outcome), job_id, *ACTIVE_STATES),
        ).rowcount
        if changed != 1:
            raise PipelineError('Importzustand hat sich während des Abbruchs geändert.')


def resume(database, workspace, logs, parent, record):
    """Resume only a prequalified cleanup under its original F14 reservation."""
    path = _intent_path(parent, record)
    intent = ro._read(path)
    if intent is None:
        return False
    job_id = record['ids']['job_id']
    if (intent.get('reservation') != record or intent.get('database_identity') != _catalogue_identity(database)
            or not valid_job_id(job_id)
            or os.path.lexists(Path(logs) / 'backups' / job_id)):
        raise PipelineError('Cancelled import cleanup authority changed.')
    with closing(read_connection(database)) as connection:
        job = connection.execute('SELECT state,stage,operation FROM jobs WHERE id=?', (job_id,)).fetchone()
        if (job is None or job['operation'] != 'folder_import'
                or not (job['state'] in ACTIVE_STATES or (job['state'], job['stage']) == ('failed', 'cancelled'))
                or connection.execute("SELECT 1 FROM files WHERE job_id=? AND current_root_kind IS NOT 'job_root' LIMIT 1", (job_id,)).fetchone()
                or connection.execute('SELECT 1 FROM imported_source_files WHERE imported_job_id=? LIMIT 1', (job_id,)).fetchone()):
            raise PipelineError('Cancelled import has published files or changed job state.')
    stage = storage_paths(Path(workspace))['backup_root'] / '.incoming' / job_id
    if intent.get('complete'):
        incoming, tree = _contents(stage)
        if incoming != intent['incoming'] or tree:
            raise PipelineError('Cancelled import staging reappeared after cleanup.')
    else:
        _remove_proven_copies(stage, intent, lambda: ro._check(record['bindings']))
        _finish_intent(path, intent)
    if job['stage'] != 'cancelled':
        mark_cancelled(database, job_id, logs=logs)
    return True
