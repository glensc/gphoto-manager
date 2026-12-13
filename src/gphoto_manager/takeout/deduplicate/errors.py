"""Deduplicate Takeout errors."""

from __future__ import annotations

from pathlib import Path

from ...errors import GphotoError


class DeduplicateError(GphotoError):
    """Base class for deduplicate errors."""


class FingerprintError(DeduplicateError):
    """Base class for fingerprint errors."""

    @classmethod
    def db_inside_root(cls, db_path: Path) -> FingerprintError:
        return cls(f"Database path must not be inside ROOT: {db_path}")

    @classmethod
    def cannot_use_db(cls, db_path: Path, exc: Exception) -> FingerprintError:
        return cls(f"Cannot use fingerprint database {db_path}: {exc}")

    @classmethod
    def cannot_access_root(cls, root: Path, exc: OSError) -> FingerprintError:
        return cls(f"Cannot access ROOT {root}: {exc.strerror or exc}")

    @classmethod
    def root_not_directory(cls, resolved: Path) -> FingerprintError:
        return cls(f"ROOT is not a directory: {resolved}")

    @classmethod
    def cannot_scan(
        cls, path: Path | str, exc: OSError | None = None
    ) -> FingerprintError:
        if exc is not None:
            return cls(f"Cannot scan {path}: {exc.strerror or exc}")
        return cls(f"Cannot scan {path}")

    @classmethod
    def cannot_stat(cls, path: Path, exc: OSError) -> FingerprintError:
        return cls(f"Cannot stat {path}: {exc.strerror or exc}")

    @classmethod
    def cannot_read(cls, path: Path, exc: OSError) -> FingerprintError:
        return cls(f"Cannot read {path}: {exc.strerror or exc}")
