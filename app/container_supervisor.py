from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable

from app.source_profile import SOURCE_HELPER_ENABLED as HELPER_ENABLED


WEB_UID = int(os.environ.get("KAMERA_WEB_UID", "568"))
WEB_GID = int(os.environ.get("KAMERA_WEB_GID", "568"))



def web_command() -> list[str]:
    return [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "0.0.0.0",
        "--port",
        "8080",
    ]


def helper_command() -> list[str]:
    return [
        sys.executable,
        "-m",
        "uvicorn",
        "app.source_helper:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8090",
    ]


def _drop_web_privileges() -> None:
    if os.geteuid() != 0:
        return
    os.setgroups([])
    os.setgid(WEB_GID)
    os.setuid(WEB_UID)


def _web_preexec() -> Callable[[], None] | None:
    return _drop_web_privileges if os.geteuid() == 0 else None


def _terminate(process: subprocess.Popen[bytes] | None) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()


def run() -> int:
    if HELPER_ENABLED and os.geteuid() != 0:
        print(
            "KAMERA_SOURCE_HELPER_ENABLED=true benoetigt einen als root gestarteten Container.",
            file=sys.stderr,
            flush=True,
        )
        return 64

    # Image-only folder installations also drop privileges before preparation.
    # The catalog deployment starts non-root from its first process.
    if not HELPER_ENABLED:
        _drop_web_privileges()

    helper: subprocess.Popen[bytes] | None = None
    web: subprocess.Popen[bytes] | None = None
    stopping = False

    def stop(_signum: int, _frame) -> None:
        nonlocal stopping
        stopping = True
        _terminate(web)
        _terminate(helper)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    try:
        helper_available = HELPER_ENABLED
        print('Source helper: '+('enabled by KAMERA_SOURCE_HELPER_ENABLED' if HELPER_ENABLED else 'disabled (standard profile)'), flush=True)
        from app.appdata import root as appdata_root
        if appdata_root():
            # Create app subdirectories using actual web credentials, not root.
            # Failure is reported by the authenticated web recovery surface.
            prepared = subprocess.run([sys.executable,'-c','from app.appdata import prepare; prepare()'],
                                      preexec_fn=_web_preexec())
            if prepared.returncode:
                helper_available = False
            elif helper_available:
                try:
                    from app.removable_runtime import prepare
                    prepare()
                except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                    print('Removable helper unavailable: '+str(error)+'; web recovery remains available.',flush=True)
                    helper_available = False
        if helper_available:
            helper = subprocess.Popen(helper_command())

        web = subprocess.Popen(
            web_command(),
            preexec_fn=_web_preexec(),
        )

        while True:
            web_rc = web.poll()
            helper_rc = helper.poll() if helper is not None else None

            if web_rc is not None:
                _terminate(helper)
                return int(web_rc)

            if helper is not None and helper_rc is not None:
                print(
                    f"Der Quellen-Helper wurde unerwartet beendet (Exit {helper_rc}).",
                    file=sys.stderr,
                    flush=True,
                )
                _terminate(web)
                return int(helper_rc or 1)

            if stopping:
                return 0

            time.sleep(0.25)
    finally:
        _terminate(web)
        _terminate(helper)
        for process in (web, helper):
            if process is None:
                continue
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(run())
