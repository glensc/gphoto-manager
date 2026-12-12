"""Traverse Takeout albums and store SHA-256 fingerprints."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ....errors import GphotoError
from ..state import ScanState
from .models import TakeoutScanner


@dataclass(frozen=True)
class FingerprintSummary:
    """Counts collected while fingerprinting a Takeout tree."""

    albums: int
    files: int
    hashed: int
    cached: int


def fingerprint_takeout(
    root: Path,
    db_path: Path,
    *,
    progress: Callable[[str], None] | None = None,
) -> FingerprintSummary:
    """Fingerprint files in each immediate child album directory of ``root``."""
    db_path = db_path.resolve()
    scanner = TakeoutScanner(root)
    if db_path.is_relative_to(scanner.root):
        raise GphotoError(f"Database path must not be inside ROOT: {db_path}")

    albums = files = hashed = cached = 0
    try:
        with ScanState(db_path) as state:
            for album in scanner.albums(db_path):
                albums += 1
                _report(progress, f"Scanning album: {album.name}")
                album_id = state.album_id(album.name, album.path)
                for file in album.files(db_path):
                    files += 1
                    rel_path = file.relative_to(album)
                    identity = file.identity()
                    if state.digest_for(album_id, rel_path, identity) is not None:
                        cached += 1
                        _report(progress, f"Cached: {album.name}/{rel_path}")
                        continue
                    digest = file.sha256()
                    state.store_digest(album_id, rel_path, identity, digest)
                    hashed += 1
                    _report(progress, f"Hashed: {album.name}/{rel_path}")
            state.commit()
    except sqlite3.Error as exc:
        raise GphotoError(f"Cannot use fingerprint database {db_path}: {exc}") from exc

    return FingerprintSummary(albums=albums, files=files, hashed=hashed, cached=cached)


def _report(progress: Callable[[str], None] | None, message: str) -> None:
    if progress is not None:
        progress(message)
