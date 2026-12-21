"""Bow Street Runners — supervising agents you cannot trust.

The distribution is published as ``bowstreet-runners``; the import root is
``bowstreet``. Subpackages are the layers of the harness, and their names are
meant to be read literally:

``bowstreet.runners``
    The loop that turns a request into tool calls — the agents under
    supervision.
``bowstreet.dispatch``
    The single choke point every tool call passes through. Control-flow
    integrity lives here.
``bowstreet.sandbox``
    Process confinement (sandlock).
``bowstreet.model``
    The model interface: scripted and live implementations.
``bowstreet.telemetry``
    Spans and the content-addressed message store.

Import root is deliberately sparse: the API lives in the subpackages so that
an import path tells the reader which layer they are touching.
"""

from importlib.metadata import version as _version

__version__ = _version("bowstreet-runners")
