from typer.testing import CliRunner

from gphoto_manager.__version__ import __version__
from gphoto_manager.cli import app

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
