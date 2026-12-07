from __future__ import annotations

from dataclasses import dataclass

from rich.console import Console


@dataclass
class CliContext:
    """State shared by the root command and its subcommands."""

    console: Console
    verbose: int
