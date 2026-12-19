"""The CLI is a thin adapter: it starts, it reports the version, it exits."""

from typer.testing import CliRunner

import bowstreet
from bowstreet.cli.main import app

runner = CliRunner()


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert bowstreet.__version__ in result.stdout


def test_no_arguments_shows_help() -> None:
    result = runner.invoke(app, [])
    assert "prompt-injection" in result.stdout
