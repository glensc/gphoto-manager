"""Summary of fingerprinting process."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FingerprintSummary:
    """Counts collected while fingerprinting a Takeout tree."""

    albums: int
    files: int
    hashed: int
    cached: int
