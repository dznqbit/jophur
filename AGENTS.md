# AGENTS.md

jophur is a MIDI "message blaster" for quickly switching device
patches during a set. The repo has three parts:

| Path | What |
|-|-|
| `circuit-python/` | Firmware (CircuitPython). `code.py` is the entry point; project code is in `lib/jophur/`; everything else in `lib/` is vendored Adafruit `.mpy` bundles. |
| `kicad/` | Hardware: KiCad 10 project (`jophur.kicad_sch`, `jophur.kicad_pcb`). |
| `case/` | Enclosure, written as build123d (Python CAD) code; exports STEP/DXF to `case/out/` for SendCutSend. |

Python tooling in `circuit-python/` and `case/` is managed with
[uv](https://docs.astral.sh/uv/): each has its own `pyproject.toml` and
`uv.lock`. Run `uv sync` once in each, then `uv run <cmd>`.

## Division of labor

- **Agent:** schematic edits, footprint/value assignment, libraries, ERC, BOM,
  netlists, exports, schematic→PCB sync, DRC, fab outputs, design review.
- **Human:** PCB placement and routing. Don't move footprints or route tracks.

## KiCad

`kicad-cli` should be on PATH (if not, it's at
`/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`):

```sh
cd kicad
kicad-cli sch erc --severity-all -o /tmp/erc.rpt jophur.kicad_sch
kicad-cli sch export bom -o /tmp/bom.csv jophur.kicad_sch
kicad-cli sch export pdf -o /tmp/jophur.pdf jophur.kicad_sch
kicad-cli pcb drc --schematic-parity -o /tmp/drc.rpt jophur.kicad_pcb
```

Libraries:

- Stock KiCad libraries for standard parts.
- Anything custom goes in the project library `jophur`:
  symbols in `kicad/lib/jophur.kicad_sym`, footprints in
  `kicad/lib/jophur.pretty/`, registered via `kicad/sym-lib-table` and
  `kicad/fp-lib-table` (`${KIPRJMOD}` paths). Don't reference libraries that
  live outside the repo.

Rules:

- **Never edit a `.kicad_sch` / `.kicad_pcb` while it is open in KiCad.** A lock
  file (`kicad/~<name>.lck`) means it's open — ask the human to close it, edit,
  then have them reopen. Otherwise one side silently overwrites the other.
- KiCad rewrites `used_designators` in `jophur.kicad_pro` on open. That diff is
  noise; don't commit it on its own.
- Run ERC after every schematic edit.
- kicad-happy analysis output goes in `kicad/analysis/` (gitignored); config is
  `kicad/.kicad-happy.json`. Run analyzers from inside `kicad/`.
- Known kicad-happy false positives (its suppressions only cover EMC/thermal
  findings, so these still show): PU-001 on U1 ENABLE (the Feather has an
  on-board pull-up; J6 is a power-switch header), and EP-AUD ESD notes on the
  J3–J5 button headers.

## Firmware

Run from `circuit-python/`:

```sh
uv run pytest              # tests in tests/ (add --cov for coverage)
./script/deploy.sh         # copy code.py, lib/, setlists/ to /Volumes/CIRCUITPY
./script/read.sh           # copy code.py and lib/ back from the board
```

- Tests run on desktop Python. `tests/conftest.py` mocks CircuitPython
  built-ins and the vendored Adafruit `.mpy` libraries (`MOCK_MODULES`); add new
  hardware imports there. `tests/import_test.py` checks every module imports.
- Setlists are plain text in `circuit-python/setlists/`, one song per line.
  `code.py` loads `setlists/ftg.txt` at boot.
- Pin assignments are documented in the `Readme.md` table; the schematic is
  becoming the source of truth for wiring. Keep the two in agreement.
- `boot_out.txt` is from an older Feather M4 Express; the PCB targets the
  Feather RP2040.

## Case

Run from `case/`:

```sh
uv run python <script>.py  # build the model, write STEP/DXF to out/
```

- The script is the master copy; STEP/DXF in `out/` are generated (gitignored).
- Size the case from the board: `kicad-cli pcb export step` gives the PCB with
  its parts, which the case script can import.
- Viewing: the ocp_vscode VS Code extension (live preview from the script), or
  open the exported STEP in FreeCAD.
- Design within SendCutSend's published limits (bend radii, minimum flange,
  hole-to-bend distance) for the chosen material and thickness.

## CI

GitHub Actions in `.github/workflows/`, each run only when its folder changes:

- `kicad.yml`: ERC (fails on any violation) in the `kicad/kicad:10.0` image;
  schematic PDF and BOM uploaded as the `kicad-schematic` artifact.
- `firmware.yml`: pytest with coverage, and pylint with `--fail-under=8`
  (raise the threshold as the code is cleaned up).

## Git

- Work on a branch; `main` is the PR base.
- Small, focused commits. Gig-prep setlist changes get their own commits,
  separate from code or hardware.
- Don't push or open PRs unless asked.
