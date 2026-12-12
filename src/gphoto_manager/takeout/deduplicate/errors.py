"""Deduplicate Takeout errors."""

from __future__ import annotations

from ...errors import GphotoError


class DeduplicateError(GphotoError):
    """Base class for deduplicate errors."""
