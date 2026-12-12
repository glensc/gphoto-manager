from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .album import TakeoutAlbum

import hashlib
from dataclasses import dataclass
from pathlib import Path

from .....errors import GphotoError
from ...state import FileIdentity

CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class TakeoutFile:
    """Encapsulates a file inside a Takeout album."""

    path: Path

    def relative_to(self, album: TakeoutAlbum) -> str:
        return self.path.relative_to(album.path).as_posix()

    def identity(self) -> FileIdentity:
        try:
            stat = self.path.stat()
        except OSError as exc:
            raise GphotoError(
                f"Cannot stat {self.path}: {exc.strerror or exc}"
            ) from exc
        return FileIdentity(stat.st_size, stat.st_mtime_ns, stat.st_dev, stat.st_ino)

    def sha256(self) -> str:
        try:
            digest = hashlib.sha256()
            with self.path.open("rb") as file:
                for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
                    digest.update(chunk)
            return digest.hexdigest()
        except OSError as exc:
            raise GphotoError(
                f"Cannot read {self.path}: {exc.strerror or exc}"
            ) from exc
