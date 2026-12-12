"""Encapsulates a Takeout album directory."""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from .....errors import GphotoError
from .file import TakeoutFile


@dataclass(frozen=True)
class TakeoutAlbum:
    """Encapsulates a Takeout album directory."""

    path: Path

    @property
    def name(self) -> str:
        return self.path.name

    def files(self, db_path: Path) -> Iterator[TakeoutFile]:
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

        for directory, _, names in os.walk(self.path, onerror=onerror):
            for name in sorted(names):
                path = Path(directory, name)
                if path.is_file():
                    try:
                        resolved_file = path.resolve(strict=True)
                    except OSError:
                        resolved_file = path.resolve()
                    if resolved_file in db_files:
                        continue
                    yield TakeoutFile(path)
