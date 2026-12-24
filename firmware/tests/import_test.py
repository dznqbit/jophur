"""
Smoke test: every firmware module imports on desktop Python with the
CircuitPython mocks from conftest.py. If this fails after adding a new
hardware import, add the module to MOCK_MODULES.
"""
import importlib
from pathlib import Path

import pytest

MODULES = sorted(
    p.stem for p in (Path(__file__).parents[1] / "lib" / "jophur").glob("*.py")
)


@pytest.mark.parametrize("name", MODULES)
def test_module_imports(name):
    importlib.import_module(f"lib.jophur.{name}")
