from __future__ import annotations

from typer.testing import CliRunner

from gphoto_manager import cli
from gphoto_manager.__version__ import __version__
from gphoto_manager.cli import CliContext, app

runner = CliRunner()


def test_root_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "takeout" in result.output


def test_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_takeout_help() -> None:
    result = runner.invoke(app, ["takeout", "--help"])
    assert result.exit_code == 0


def test_unknown_command() -> None:
    result = runner.invoke(app, ["unknown"])
    assert result.exit_code == 2


def test_takeout_unknown_command() -> None:
    result = runner.invoke(app, ["takeout", "unknown"])
    assert result.exit_code == 2


def test_global_verbosity_counts_repeated_flags(monkeypatch) -> None:
    context_type = CliContext
    for args, expected in [
        ([], 0),
        (["-v"], 1),
        (["-vv"], 2),
        (["-v", "-v"], 2),
        (["--verbose", "--verbose"], 2),
    ]:
        captured: list[int] = []

        def capture_context(*, console, verbose):
            captured.append(verbose)
            return context_type(console=console, verbose=verbose)

        monkeypatch.setattr(cli, "CliContext", capture_context)
        result = runner.invoke(app, [*args, "takeout", "unknown"])
        assert result.exit_code == 2
        assert captured == [expected]
