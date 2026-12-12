"""Traverse Takeout root directory and yield albums."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ...errors import FingerprintError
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
            raise FingerprintError.cannot_access_root(root, exc) from exc
        if not resolved.is_dir():
            raise FingerprintError.root_not_directory(resolved)
        return resolved

    def albums(self) -> Iterator[TakeoutAlbum]:
        try:
            for path in sorted(self.root.iterdir(), key=lambda p: p.name):
                if path.is_symlink() or not path.is_dir():
                    continue
                yield TakeoutAlbum(path)
        except OSError as exc:
            raise FingerprintError.cannot_scan(exc.filename or self.root, exc) from exc
