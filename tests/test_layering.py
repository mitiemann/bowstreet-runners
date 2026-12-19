"""The core layers must not depend on the adapters.

``bowstreet.cli`` (and, later, ``bowstreet.server``) are renderers of the
harness. If a core layer imported one of them, the loop would be tied to a
terminal and a webservice would have to fork it. This test is the cheap
version of that guarantee: it reads the source rather than trusting review.
"""

import ast
from pathlib import Path

import pytest

import bowstreet

CORE_LAYERS = ("runners", "dispatch", "sandbox", "model", "telemetry")
ADAPTERS = ("cli", "server")
ADAPTER_DEPENDENCIES = ("typer", "rich", "click", "fastapi", "starlette", "uvicorn")

PACKAGE_ROOT = Path(bowstreet.__file__).parent


def _imported_modules(path: Path) -> set[str]:
    """Every module named in an ``import`` or ``from ... import`` in ``path``."""
    tree = ast.parse(path.read_text(), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.add(node.module)
    return modules


def _core_sources() -> list[Path]:
    return [
        path for layer in CORE_LAYERS for path in (PACKAGE_ROOT / layer).rglob("*.py")
    ]


def test_core_layers_exist() -> None:
    # A silently empty glob would make the checks below vacuous.
    assert _core_sources()


@pytest.mark.parametrize(
    "path", _core_sources(), ids=lambda p: str(p.relative_to(PACKAGE_ROOT))
)
def test_core_does_not_import_adapters(path: Path) -> None:
    forbidden = {f"bowstreet.{adapter}" for adapter in ADAPTERS}
    offending = {
        module
        for module in _imported_modules(path)
        if any(module == f or module.startswith(f"{f}.") for f in forbidden)
    }
    assert not offending, (
        f"{path.relative_to(PACKAGE_ROOT)} imports adapter(s): {sorted(offending)}"
    )


@pytest.mark.parametrize(
    "path", _core_sources(), ids=lambda p: str(p.relative_to(PACKAGE_ROOT))
)
def test_core_does_not_import_adapter_dependencies(path: Path) -> None:
    offending = {
        module
        for module in _imported_modules(path)
        if module.split(".")[0] in ADAPTER_DEPENDENCIES
    }
    assert not offending, (
        f"{path.relative_to(PACKAGE_ROOT)} imports {sorted(offending)}"
    )
