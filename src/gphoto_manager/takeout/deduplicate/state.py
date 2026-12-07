"""SQLite-backed state for Takeout file fingerprints."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass(frozen=True)
class FileIdentity:
    """Filesystem values used to decide whether a digest remains valid."""

    size: int
    mtime_ns: int
    device: int
    inode: int


class ScanState:
    """Persist album file digests and reuse them while their identities match."""

    def __init__(self, path: Path) -> None:
        self.connection = sqlite3.connect(path)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA synchronous=NORMAL")
        self._create_schema()

    def __enter__(self) -> ScanState:
        return self

    def __exit__(self, *_: object) -> None:
        self.connection.close()

    def _create_schema(self) -> None:
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS albums (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                path TEXT NOT NULL UNIQUE,
                scanned_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY,
                album_id INTEGER NOT NULL REFERENCES albums(id),
                rel_path TEXT NOT NULL,
                size INTEGER NOT NULL,
                mtime_ns INTEGER NOT NULL,
                device INTEGER NOT NULL,
                inode INTEGER NOT NULL,
                sha256 TEXT NOT NULL,
                UNIQUE(album_id, rel_path)
            );
            """
        )

    def album_id(self, name: str, path: Path) -> int:
        """Create or refresh an album record and return its identifier."""
        path_text = str(path)
        scanned_at = datetime.now(UTC).isoformat()
        self.connection.execute(
            """
            INSERT INTO albums(name, path, scanned_at) VALUES (?, ?, ?)
            ON CONFLICT(path) DO UPDATE SET name = excluded.name, scanned_at = excluded.scanned_at
            """,
            (name, path_text, scanned_at),
        )
        row = self.connection.execute(
            "SELECT id FROM albums WHERE path = ?", (path_text,)
        ).fetchone()
        assert row is not None
        return int(row[0])

    def digest_for(
        self, album_id: int, rel_path: str, identity: FileIdentity
    ) -> str | None:
        """Return a cached digest only when the complete file identity matches."""
        row = self.connection.execute(
            """
            SELECT size, mtime_ns, device, inode, sha256
            FROM files WHERE album_id = ? AND rel_path = ?
            """,
            (album_id, rel_path),
        ).fetchone()
        if row is None or tuple(row[:4]) != (
            identity.size,
            identity.mtime_ns,
            identity.device,
            identity.inode,
        ):
            return None
        return str(row[4])

    def store_digest(
        self, album_id: int, rel_path: str, identity: FileIdentity, digest: str
    ) -> None:
        """Insert or replace a file fingerprint."""
        self.connection.execute(
            """
            INSERT INTO files(album_id, rel_path, size, mtime_ns, device, inode, sha256)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(album_id, rel_path) DO UPDATE SET
                size = excluded.size,
                mtime_ns = excluded.mtime_ns,
                device = excluded.device,
                inode = excluded.inode,
                sha256 = excluded.sha256
            """,
            (
                album_id,
                rel_path,
                identity.size,
                identity.mtime_ns,
                identity.device,
                identity.inode,
                digest,
            ),
        )

    def commit(self) -> None:
        """Commit the current scan atomically."""
        self.connection.commit()
