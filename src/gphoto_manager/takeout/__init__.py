from __future__ import annotations

import typer

from .deduplicate import app as deduplicate_app

app = typer.Typer(no_args_is_help=True, help="Google Takeout commands")

app.add_typer(deduplicate_app, name="deduplicate")
