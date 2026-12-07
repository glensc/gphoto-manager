"""Command-line entry point for gphoto-manager."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated

import typer
from rich.console import Console

from .__version__ import __version__

app = typer.Typer(no_args_is_help=True, help="Manage Google Photos")
takeout_app = typer.Typer(no_args_is_help=True, help="Google Takeout import commands")
app.add_typer(takeout_app, name="takeout")


@dataclass
class CliContext:
    """State shared by the root command and its subcommands."""

    console: Console
    verbose: int


def _version_callback(value: bool) -> bool:
    if value:
        typer.echo(__version__)
        raise typer.Exit()
    return value


@app.callback()
def main(
    ctx: typer.Context,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            callback=_version_callback,
            is_eager=True,
            expose_value=False,
            help="Show the version and exit.",
        ),
    ] = False,
    verbose: Annotated[
        int,
        typer.Option(
            "-v",
            "--verbose",
            count=True,
            help="Increase verbosity; repeat for more (-v, -vv, ...).",
        ),
    ] = 0,
) -> None:
    """Manage Google Photos."""
    ctx.obj = CliContext(console=Console(), verbose=verbose)
