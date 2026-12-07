"""User-facing errors and their exit codes."""

from __future__ import annotations


class GphotoError(Exception):
    """Base class for expected errors shown to the user without a traceback."""

    exit_code = 1
