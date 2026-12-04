"""A library's explicit, read-only inventory job and its findings."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path, PurePosixPath
import time
from uuid import uuid4

from app.database import database_connection
from app.event_inventory import IGNORED_EVENT_FILES
from app.external_changes import record_notice, resolve_notice_key
from app.legacy_adoption_host import ExecutionError, inode
from app.legacy_adoption_package import completed_archive_backups
from app.legacy_adoption_paths import (
    AdoptionError, bound_directory, bound_file, bound_sha256, file_identity, walk_bound_files,
)
from app.root_operations import RootOperationBusy, RootOperationError, protect, validate_active_roots

_KEY = "archive_inventory_scan"
_ACTIVE = {"queued", "running", "interrupted", "cancelling"}
_KINDS = ("added", "missing", "moved", "changed", "unassigned")
_NOTICE_KIND = "archive_inventory_scan"
_ADOPTION_HOLDING_PREFIX = ".bibliothekar-adoption-"


class _ScanCancelled(Exception):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat()


def _get(connection):
    row = connection.execute("SELECT value_json FROM app_settings WHERE setting_key=?", (_KEY,)).fetchone()
    if row is None:
        return {"status": "idle", "last_success_at": None}
    state = json.loads(row[0])
    cancellation = state.pop("cancellation", None)
    if state["status"] == "idle" and cancellation in {"cancelling", "cancelled"}:
        state["status"] = cancellation
    return state


def _save(connection, state):
    if state["status"] in {"cancelling", "cancelled"}:
        # RC3 sees an idle scan on image rollback and cannot restart an
        # explicitly cancelled job or render an unknown status.
        state = dict(state, status="idle", cancellation=state["status"])
    connection.execute(
        """INSERT INTO app_settings(setting_key,value_json,updated_at) VALUES (?,?,?)
           ON CONFLICT(setting_key) DO UPDATE SET value_json=excluded.value_json,updated_at=excluded.updated_at""",
        (_KEY, json.dumps(state, sort_keys=True), _now()),
    )


def status(database_path):
    with database_connection(database_path) as connection:
        return _get(connection)


def enqueue(database_path):
    with database_connection(database_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        previous = _get(connection)
        if previous["status"] in _ACTIVE:
            return previous
        state = {
            "id": uuid4().hex, "status": "queued", "phase": "discovery", "attempt": 0,
            "checked": 0, "total": None, "percent": None, "eta_seconds": None,
            "last_success_at": previous["last_success_at"], "result": previous.get("result"),
            "technical_backups": previous.get("technical_backups", 0),
        }
        _save(connection, state)
        return state


def _cancelled(state):
    state.update(status="cancelled", eta_seconds=None)
    state.pop("error", None)


def cancel(database_path, scan_id):
    with database_connection(database_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        state = _get(connection)
        if state.get("id") != scan_id:
            return state
        if state["status"] == "running":
            state.update(status="cancelling", eta_seconds=None)
        elif state["status"] in {"queued", "interrupted"}:
            _cancelled(state)
        else:
            return state
        _save(connection, state)
        return state


def _catalogue(connection, archive_root):
    from app.event_access import event_file_rows
    from app.event_inventory import event_root_relative

    events = {}
    expected = defaultdict(set)
    for row in connection.execute("""
        SELECT e.*, latest.id AS proof_id
        FROM events e
        LEFT JOIN event_archive_verifications latest ON latest.id=(
            SELECT id FROM event_archive_verifications
            WHERE event_id=e.id AND job_id=e.job_id AND status='verified' AND archive_root=?
            ORDER BY created_at DESC,id DESC LIMIT 1
        )
        WHERE e.parent_event_id IS NULL AND COALESCE(TRIM(e.linkage_kind),'')=''
          AND (e.status='archived' OR (e.status='applied' AND latest.id IS NOT NULL))
        """, (str(archive_root),)).fetchall():
        event = dict(row)
        event_id = event["id"]
        events[event_id] = (event["job_id"], event["name"], str(event_root_relative(event)), event["revision"], event["proof_id"])
        proof = event["proof_id"]
        registered = {}
        locations = dict(connection.execute(
            "SELECT file_id,relative_path FROM event_archive_verified_file_locations WHERE event_id=?",
            (event_id,),
        ).fetchall())
        if proof:
            for file in connection.execute("""
                SELECT file_id,expected_relative_path,expected_size_bytes,expected_sha256
                FROM event_archive_verification_files WHERE verification_id=? AND status='verified'
                """, (proof,)):
                registered[file[0]] = tuple(file)[1:]
            for asset in connection.execute("""
                SELECT expected_relative_path,expected_size_bytes,expected_sha256
                FROM event_archive_verification_assets WHERE verification_id=? AND status='verified'
                """, (proof,)):
                expected[asset[0]].add((event_id, asset[1], asset[2]))
        for file in event_file_rows(connection, event_id):
            if file.get("current_root_kind") != "camera_archive" and file["file_id"] not in locations:
                continue
            path = file["current_relative_path"] if file.get("current_root_kind") == "camera_archive" else locations[file["file_id"]]
            digest = file["sha256_current"] or file["sha256_original"]
            if path and digest:
                registered[file["file_id"]] = (path, file["size_bytes"], digest)
        for path, size, digest in registered.values():
            expected[path].add((event_id, size, digest))
    return events, dict(expected)


def _backup_scripts(connection, archive_root):
    return {_ADOPTION_HOLDING_PREFIX + row["plan_id"]: dict(row) for row in connection.execute("""
        SELECT plan.id AS plan_id, plan.job_id, job.library_id, script.manifest_sha256, script.host_json
        FROM legacy_adoption_plans plan
        JOIN legacy_adoption_jobs job ON job.id = plan.job_id
        JOIN legacy_adoption_execution execution ON execution.plan_id = plan.id
        JOIN legacy_adoption_scripts script ON script.plan_id = plan.id
        WHERE plan.state = 'completed' AND execution.phase = 'completed' AND execution.method = 'script'
          AND job.archive_root = ?
        """, (str(archive_root),))}


def _findings(events, expected, actual):
    owners = defaultdict(set)
    for event_id, event in events.items():
        owners[event[2]].add(event_id)

    def owner(path):
        for folder in PurePosixPath(path).parents:
            matches = owners.get(str(folder))
            if matches:
                return next(iter(matches)) if len(matches) == 1 else None
        return None

    groups = defaultdict(lambda: {"counts": Counter(), "examples": []})

    def add(event_id, kind, path, **details):
        group = groups[event_id]
        group["counts"][kind] += 1
        if len(group["examples"]) < 30:
            group["examples"].append({"kind": kind, "path": path, **details})

    expected_content = Counter((size, digest) for variants in expected.values() for _, size, digest in variants)
    actual_content = Counter(actual.values())
    missing = {}
    for path, variants in sorted(expected.items()):
        if len(variants) != 1:
            add(None, "unassigned", path)
            continue
        event_id, size, digest = next(iter(variants))
        if path not in actual:
            missing[path] = (event_id, (size, digest))
        elif actual[path] != (size, digest):
            add(event_id, "changed", path)

    extras = defaultdict(list)
    for path in sorted(actual.keys() - expected.keys()):
        extras[actual[path]].append(path)
    for path, (event_id, content) in missing.items():
        if expected_content[content] == actual_content[content] == 1 and content in extras:
            target, = extras.pop(content)
            add(event_id, "moved", path, observed_path=target)
        else:
            add(event_id, "missing", path)
    for content, paths in extras.items():
        for path in paths:
            event_id = owner(path)
            if event_id is None or expected_content[content]:
                add(event_id, "unassigned", path)
            else:
                add(event_id, "added", path)
    return groups


def _publish(connection, state, events, groups, archive_root):
    now = _now()
    totals = dict.fromkeys(_KINDS, 0)
    remaining = {row[0] for row in connection.execute(
        "SELECT notice_key FROM external_change_notices WHERE kind=? AND status='open'", (_NOTICE_KIND,),
    )}
    for event_id, result in groups.items():
        key = f"{_NOTICE_KIND}:{event_id or 'unassigned'}"
        remaining.discard(key)
        job_id, event_name, prefix, _, _ = events.get(event_id, (None, "", "", None, None))
        for kind, count in result["counts"].items():
            totals[kind] += count
        record_notice(
            connection, notice_key=key, kind=_NOTICE_KIND, root_kind="camera_archive",
            title="Abweichungen im Archivbestand",
            detail="Die Archivprüfung hat Abweichungen festgestellt. Prüfe die gefundenen Pfade in den Aufgabendetails.",
            job_id=job_id, event_id=event_id, relative_path=prefix, action_required=True,
            details={**result, "event_name": event_name, "event_id": event_id, "job_id": job_id},
            now=now,
        )
        if event_id is None:
            continue
        # Preserve the proof as history. Supersede it using the same mechanism
        # as an applied-event edit, so batch release requires a current proof.
        proof = connection.execute("""
            SELECT * FROM event_archive_verifications WHERE event_id=? AND job_id=?
            ORDER BY created_at DESC,id DESC LIMIT 1
            """, (event_id, job_id)).fetchone()
        if proof and proof["status"] == "verified" and proof["archive_root"] == str(archive_root):
            connection.execute("""
                INSERT INTO event_archive_verifications(
                    id,job_id,event_id,status,archive_root,file_count,total_size_bytes,
                    details_json,error_message,created_at,updated_at,completed_at
                ) VALUES (?,?,?,'failed',?,?,?,?,'verification_invalidated_by_archive_scan',?,?,?)
                """, (
                uuid4().hex, job_id, event_id, str(archive_root), proof["file_count"], proof["total_size_bytes"],
                json.dumps({"supersedes_verification_id": proof["id"], "scan_id": state["id"]}), now, now, now,
            ))
    for key in remaining:
        resolve_notice_key(connection, key, now=now)
    state.update(status="completed", phase="complete", percent=100, eta_seconds=None,
                 last_success_at=now, result=totals)
    _save(connection, state)


@protect(workspace_arg="workspace_path", kind="inventory", error_type=AdoptionError, durable=False)
def run(database_path, workspace_path, archive_root, stopping):
    with database_connection(database_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        state = _get(connection)
        if state["status"] not in _ACTIVE or stopping():
            return False
        if state["status"] == "cancelling":
            _cancelled(state)
            _save(connection, state)
            return True
        state.update(status="running", phase="discovery", checked=0, total=None, total_bytes=None,
                     percent=None, eta_seconds=None, attempt=state["attempt"] + 1)
        state.pop("error", None)
        _save(connection, state)

    next_cancel_poll = 0

    def check_stop():
        nonlocal next_cancel_poll
        if stopping():
            raise InterruptedError("Archivscan beim Herunterfahren unterbrochen.")
        now = time.monotonic()
        if now >= next_cancel_poll:
            next_cancel_poll = now + 0.25
            current = status(database_path)
            if current.get("id") != state["id"] or current["status"] != "running":
                raise _ScanCancelled

    def check_current(connection):
        current = _get(connection)
        if current.get("id") != state["id"] or current["status"] != "running":
            raise _ScanCancelled

    def save_progress():
        with database_connection(database_path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            check_current(connection)
            _save(connection, state)

    try:
        archive_root = Path(archive_root).resolve(strict=True)
        with database_connection(database_path) as connection:
            connection.execute("BEGIN")
            events, expected = _catalogue(connection, archive_root)
            scripts = _backup_scripts(connection, archive_root)

        def files(root_fd):
            for path, parent, filename, info in walk_bound_files(
                root_fd, PurePosixPath(), lambda *_: check_stop(), validate_names=False,
            ):
                check_stop()
                if (path in expected or path.startswith(_ADOPTION_HOLDING_PREFIX)
                        or (filename not in IGNORED_EVENT_FILES and not filename.startswith("._"))):
                    yield path, parent, filename, info

        with bound_directory(archive_root) as directory:
            planned = {path: file_identity(info) for path, _, _, info in files(directory)}
            total = len(planned)
            total_bytes = sum(identity[2] for identity in planned.values())
            start = last_update = time.monotonic()
            read_bytes = 0
            actual = {}
            technical = set()
            backup_proofs = {}
            archive_identity = inode(os.fstat(directory))
            state.update(phase="hashing", total=total, total_bytes=total_bytes, percent=0)
            save_progress()

            def report(byte_count):
                nonlocal read_bytes, last_update
                read_bytes += byte_count
                now = time.monotonic()
                if now - last_update < 1:
                    return
                elapsed = now - start
                rate = read_bytes / elapsed
                state.update(
                    checked=len(actual) + len(technical),
                    percent=min(99, int(100 * (read_bytes / total_bytes if total_bytes else
                                              (len(actual) + len(technical)) / max(total, 1)))),
                    eta_seconds=round((total_bytes - read_bytes) / rate) if elapsed >= 5 and rate > 0 else None,
                )
                save_progress()
                last_update = now

            for path, parent, filename, _ in files(directory):
                if path not in planned:
                    raise AdoptionError("Der Archivbestand hat sich während der Erfassung geändert.")
                folder, _, basename = path.partition("/")
                proof = None
                if path not in expected and folder in scripts and basename == filename:
                    if folder not in backup_proofs:
                        try:
                            backup_proofs[folder] = completed_archive_backups(
                                scripts[folder], archive_identity, inode(os.fstat(parent)),
                            )
                        except (AdoptionError, ExecutionError, RootOperationError, OSError, ValueError, KeyError, TypeError):
                            # Missing or unqualified evidence leaves all files visible.
                            backup_proofs[folder] = {}
                    proof = backup_proofs[folder].get(filename)
                with bound_file(parent, filename, planned[path]) as (descriptor, info):
                    digest = bound_sha256(descriptor, check_stop, progress_callback=report)
                if proof == (planned[path][:4], digest):
                    technical.add(path)
                else:
                    actual[path] = (info.st_size, digest)
                report(0)
            if actual.keys() | technical != planned.keys():
                raise AdoptionError("Der Archivbestand hat sich während der Erfassung geändert.")

        check_stop()
        groups = _findings(events, expected, actual)
        with database_connection(database_path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            check_current(connection)
            validate_active_roots()
            if (_catalogue(connection, archive_root) != (events, expected)
                    or _backup_scripts(connection, archive_root) != scripts):
                raise AdoptionError("Der Bibliothekskatalog hat sich während der Erfassung geändert. Bitte erneut scannen.")
            state["checked"] = total
            state["technical_backups"] = len(technical)
            _publish(connection, state, events, groups, archive_root)
    except (_ScanCancelled, InterruptedError, AdoptionError, OSError, ValueError, RuntimeError) as error:
        with database_connection(database_path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            current = _get(connection)
            if current.get("id") != state["id"]:
                return True
            if current["status"] == "cancelling" or isinstance(error, _ScanCancelled):
                _cancelled(state)
            else:
                state.update(status="interrupted" if isinstance(error, InterruptedError) else "failed",
                             eta_seconds=None, error=str(error))
            _save(connection, state)
            if state["status"] == "failed":
                connection.execute("""
                    INSERT INTO audit_log(action,entity_type,entity_id,details_json,created_at)
                    VALUES ('archive_inventory_scan_failed','archive_inventory_scan',?,?,?)
                    """, (state["id"], json.dumps({"error": str(error)}), _now()))
    return True


def process_next(context, stopping):
    pending = status(context.database_path)
    if pending["status"] not in _ACTIVE or stopping():
        return False
    try:
        return run(context.database_path, context.workspace_root, context.archive_root, stopping)
    except AdoptionError as error:
        if isinstance(error.__cause__, RootOperationBusy):
            return False
        # The root reservation failed before the job could safely start.
        with database_connection(context.database_path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            state = _get(connection)
            if state.get("id") == pending["id"] and state["status"] in _ACTIVE:
                if state["status"] == "cancelling":
                    _cancelled(state)
                else:
                    state.update(status="failed", error=str(error), eta_seconds=None)
                _save(connection, state)
        return False
