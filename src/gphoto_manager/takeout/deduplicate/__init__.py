from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from ...context import CliContext
from .errors import DeduplicateError
from .fingerprint import fingerprint_takeout

app = typer.Typer(no_args_is_help=True, help="Find duplicate Takeout files")


@app.command("fingerprint")
def fingerprint(
    ctx: typer.Context,
    root: Annotated[
        Path,
        typer.Argument(
            metavar="ROOT", help="Takeout directory containing album directories."
        ),
    ],
    db_path: Annotated[
        Path,
        typer.Option("--db", metavar="DB_PATH", help="SQLite database path."),
    ],
) -> None:
    """Create SHA-256 fingerprints for files in top-level Takeout albums."""
    context = ctx.obj if isinstance(ctx.obj, CliContext) else None
    try:
        summary = fingerprint_takeout(
            root,
            db_path,
            progress=(lambda message: typer.echo(message, err=True))
            if context and context.verbose
            else None,
        )
    except DeduplicateError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(exc.exit_code) from None
    if context and context.verbose:
        typer.echo(
            f"Fingerprint complete: {summary.albums} albums, {summary.files} files, "
            f"{summary.hashed} hashed, {summary.cached} cached",
            err=True,
        )
