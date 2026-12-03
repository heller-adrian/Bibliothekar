from __future__ import annotations

import os
from pathlib import Path, PurePath
import re
import stat
from typing import Iterator


# Betriebssystem-Verwaltungsbereiche sind keine Kameraquelle. Sie dürfen weder
# die Quellsignatur noch Manifest, Sicherung oder Metadatenanalyse beeinflussen.
LEGACY_REVIEW_STAGING = ".bibliothekar-legacy-review-stage"
LEGACY_REVIEW_PRIVATE_STAGING = ".bibliothekar-legacy-review-private"
LEGACY_REVIEW_VERIFIED_STAGING = ".bibliothekar-legacy-review-verified"

IGNORED_SOURCE_DIRECTORIES = {
    LEGACY_REVIEW_STAGING,
    LEGACY_REVIEW_PRIVATE_STAGING,
    LEGACY_REVIEW_VERIFIED_STAGING,
    ".trashes",
    ".spotlight-v100",
    ".fseventsd",
    ".temporaryitems",
    ".documentrevisions-v100",
    "system volume information",
    "$recycle.bin",
}

IGNORED_SOURCE_FILENAMES = {
    ".ds_store",
    "thumbs.db",
    "desktop.ini",
}


def should_ignore_source_relative(relative: str | PurePath) -> bool:
    path = PurePath(str(relative).replace("\\", "/"))
    parts = [str(part) for part in path.parts if str(part) not in {"", "."}]
    if not parts:
        return False

    for part in parts[:-1]:
        if part.casefold() in IGNORED_SOURCE_DIRECTORIES:
            return True

    name = parts[-1]
    folded = name.casefold()
    if folded in IGNORED_SOURCE_FILENAMES:
        return True
    if name.startswith("._"):
        return True
    return False


def _is_fujifilm_activity_log(relative: Path, path: Path) -> bool:
    if (len(relative.parts) != 2 or relative.parts[0].casefold() != "activity"
            or re.fullmatch(r"[0-9]{8}\.log", relative.name, re.IGNORECASE) is None):
        return False
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return False
            header = os.read(fd, 256).splitlines()
        finally:
            os.close(fd)
    except OSError:
        # An unreadable or uncertain file follows the ordinary source checks.
        return False
    return bool(header and header[0].startswith(b'H:"XLOG",') and b',MFR:"FUJIFILM",' in header[0])


def should_ignore_source_path(root: Path, path: Path, *, sd_card: bool = False) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return False
    return should_ignore_source_relative(relative) or (sd_card and _is_fujifilm_activity_log(relative, path))


def iter_source_files(root: Path) -> Iterator[Path]:
    for path in sorted(root.rglob("*")):
        if should_ignore_source_path(root, path):
            continue
        if path.is_file():
            yield path
