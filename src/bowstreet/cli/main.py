"""The ``bowstreet`` command.

Deliberately empty of behaviour for now: it establishes the entry point and
the version flag, so that the shape of the command surface is settled before
any runner is wired into it.
"""

import typer

from bowstreet import __version__

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="An agent harness for studying prompt-injection defences.",
)


def _show_version(value: bool) -> None:
    if value:
        typer.echo(f"bowstreet {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_show_version,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """An agent harness for studying prompt-injection defences."""
