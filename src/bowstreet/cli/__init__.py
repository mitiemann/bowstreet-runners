"""The command-line adapter.

This package is a *renderer* of the harness, not part of it. It may import
the core layers; the core layers must never import this one. That rule is
what lets the same loop be driven by a terminal, a webservice, or a test
without forking it — see ``tests/test_layering.py``.

``typer`` lives in the ``cli`` extra so that embedding the harness in a
service does not drag a terminal framework along with it.
"""

import importlib.util

if importlib.util.find_spec("typer") is None:  # pragma: no cover - install-time guard
    raise SystemExit(
        "The bowstreet CLI needs typer. Install it with:\n\n"
        "    pip install 'bowstreet-runners[cli]'\n"
    )
