"""Traverse Takeout root directory and yield albums."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from .....errors import GphotoError
from .album import TakeoutAlbum


class TakeoutScanner:
    """Traverse Takeout root directory and yield albums."""

    def __init__(self, root: Path) -> None:
        self.root = self._validated_root(root)

    @staticmethod
    def _validated_root(root: Path) -> Path:
        try:
            resolved = root.resolve(strict=True)
        except OSError as exc:
            raise GphotoError(
                f"Cannot access ROOT {root}: {exc.strerror or exc}"
            ) from exc
        if not resolved.is_dir():
            raise GphotoError(f"ROOT is not a directory: {resolved}")
        return resolved

    def albums(self, db_path: Path) -> Iterator[TakeoutAlbum]:
        try:
            for path in sorted(self.root.iterdir(), key=lambda p: p.name):
                if not path.is_dir():
                    continue
                try:
                    resolved_album = path.resolve(strict=True)
                except OSError:
                    resolved_album = path.resolve()
                if resolved_album == db_path or db_path.is_relative_to(resolved_album):
                    continue
                yield TakeoutAlbum(path)
        except OSError as exc:
            raise GphotoError(
                f"Cannot scan {exc.filename or self.root}: {exc.strerror or exc}"
            ) from exc
