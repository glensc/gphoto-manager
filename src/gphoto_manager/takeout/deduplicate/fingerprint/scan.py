"""Traverse Takeout albums and store SHA-256 fingerprints."""

from __future__ import annotations

import hashlib
import os
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ....errors import GphotoError
from ..state import FileIdentity, ScanState

CHUNK_SIZE = 1024 * 1024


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
    root = _validated_root(root)
    db_path = db_path.resolve()
    if db_path.is_relative_to(root):
        raise GphotoError(f"Database path must not be inside ROOT: {db_path}")

    albums = files = hashed = cached = 0
    try:
        try:
            entries = []
            for path in sorted(root.iterdir(), key=lambda path: path.name):
                if not path.is_dir():
                    continue
                try:
                    resolved_album = path.resolve(strict=True)
                except OSError:
                    resolved_album = path.resolve()
                if resolved_album == db_path or db_path.is_relative_to(resolved_album):
                    continue
                entries.append(path)
        except OSError as exc:
            raise GphotoError(
                f"Cannot scan {exc.filename or root}: {exc.strerror or exc}"
            ) from exc

        with ScanState(db_path) as state:
            for album in entries:
                albums += 1
                _report(progress, f"Scanning album: {album.name}")
                album_id = state.album_id(album.name, album)
                for file_path in _album_files(album, db_path):
                    files += 1
                    rel_path = file_path.relative_to(album).as_posix()
                    identity = _file_identity(file_path)
                    if state.digest_for(album_id, rel_path, identity) is not None:
                        cached += 1
                        _report(progress, f"Cached: {album.name}/{rel_path}")
                        continue
                    digest = _sha256(file_path)
                    state.store_digest(album_id, rel_path, identity, digest)
                    hashed += 1
                    _report(progress, f"Hashed: {album.name}/{rel_path}")
            state.commit()
    except sqlite3.Error as exc:
        raise GphotoError(f"Cannot use fingerprint database {db_path}: {exc}") from exc

    return FingerprintSummary(albums=albums, files=files, hashed=hashed, cached=cached)


def _validated_root(root: Path) -> Path:
    try:
        root = root.resolve(strict=True)
    except OSError as exc:
        raise GphotoError(f"Cannot access ROOT {root}: {exc.strerror or exc}") from exc
    if not root.is_dir():
        raise GphotoError(f"ROOT is not a directory: {root}")
    return root


def _album_files(album: Path, db_path: Path):
    def onerror(error: OSError) -> None:
        raise GphotoError(
            f"Cannot scan {error.filename}: {error.strerror or error}"
        ) from error

    db_files = {
        db_path,
        db_path.with_name(db_path.name + "-wal"),
        db_path.with_name(db_path.name + "-shm"),
        db_path.with_name(db_path.name + "-journal"),
    }

    for directory, _, names in os.walk(album, onerror=onerror):
        for name in sorted(names):
            path = Path(directory, name)
            if path.is_file():
                try:
                    resolved_file = path.resolve(strict=True)
                except OSError:
                    resolved_file = path.resolve()
                if resolved_file in db_files:
                    continue
                yield path


def _file_identity(path: Path) -> FileIdentity:
    try:
        stat = path.stat()
    except OSError as exc:
        raise GphotoError(f"Cannot stat {path}: {exc.strerror or exc}") from exc
    return FileIdentity(stat.st_size, stat.st_mtime_ns, stat.st_dev, stat.st_ino)


def _sha256(path: Path) -> str:
    try:
        digest = hashlib.sha256()
        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError as exc:
        raise GphotoError(f"Cannot read {path}: {exc.strerror or exc}") from exc


def _report(progress: Callable[[str], None] | None, message: str) -> None:
    if progress is not None:
        progress(message)
