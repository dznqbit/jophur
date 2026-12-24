"""
Test setup for running jophur's CircuitPython code on desktop Python.

CircuitPython-only modules and the vendored Adafruit .mpy libraries can't be
imported on desktop Python, so they are replaced with MagicMocks.

Kudos https://ntoll.org/article/circuitpython-tests/
"""
from pathlib import Path
import sys
from unittest.mock import MagicMock

ROOT = Path(__file__).parents[1].resolve()

# Firmware imports modules both as `lib.jophur.x` (needs the circuit-python/
# root on the path) and as `jophur.x` (on the board, lib/ is on the path).
# Append, so the standard library still wins over lib/'s CircuitPython ports
# (e.g. lib/asyncio).
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "lib"))

# Fully qualified names of modules to mock away. Parent packages are mocked
# automatically.
MOCK_MODULES = [
    # CircuitPython built-ins
    "alarm",
    "analogio",
    "board",
    "busio",
    "digitalio",
    "displayio",
    "keypad",
    "rotaryio",
    "terminalio",
    "ulab",
    "usb_midi",
    # Vendored Adafruit libraries (.mpy in lib/)
    "adafruit_display_text.label",
    "adafruit_displayio_ssd1306",
    "adafruit_midi.control_change",
    "adafruit_midi.midi_message",
    "adafruit_midi.note_off",
    "adafruit_midi.note_on",
    "adafruit_midi.pitch_bend",
    "adafruit_midi.program_change",
    "adafruit_midi.timing_clock",
]


def mock_imported_modules():
    """
    Mocks away the modules named in MOCK_MODULES, so the module under test
    can be imported with modules which may not be available.
    """
    module_paths = set()
    for m in MOCK_MODULES:
        namespaces = m.split(".")
        ns = []
        for n in namespaces:
            ns.append(n)
            module_paths.add(".".join(ns))
    for m_path in module_paths:
        sys.modules[m_path] = MagicMock()


def pytest_runtest_setup(item):
    """
    Called immediately before any test function is called.
    Recreates afresh the mocked away modules so state between tests remains
    isolated. (Modules already imported keep the mocks they were imported
    with.)
    """
    mock_imported_modules()


# Initial mocking needed to stop ImportError when importing module under test.
mock_imported_modules()
