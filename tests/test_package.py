"""Smoke tests: the package imports, its layers exist, and the version is set."""

import types

import bowstreet
from bowstreet import dispatch, model, runners, sandbox, telemetry


def test_version_is_set() -> None:
    assert bowstreet.__version__


def test_layers_are_importable() -> None:
    # Each subpackage is a layer of the harness; if one disappears or is
    # renamed, the import path readers learn from the README breaks.
    for layer in (runners, dispatch, sandbox, model, telemetry):
        assert layer.__doc__


def test_import_root_has_no_implementation() -> None:
    # The API lives in subpackages so that an import path says which layer
    # is being touched. Anything in the root that is not a subpackage (or a
    # dunder) would be implementation leaking upward.
    # Note: importing a subpackage binds it as an attribute of the package,
    # so submodules are expected here; callables and data are not.
    leaked = {
        name
        for name, value in vars(bowstreet).items()
        if not name.startswith("_") and not isinstance(value, types.ModuleType)
    }
    assert leaked == set()
