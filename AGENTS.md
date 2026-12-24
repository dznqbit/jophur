# AGENTS.md

jophur is a foot-controller MIDI "message blaster" for quickly switching device
patches during a set. The repo has two halves:

| Path | What |
|-|-|
| `circuit-python/` | Firmware (CircuitPython). `code.py` is the entry point; project code is in `lib/jophur/`; everything else in `lib/` is vendored Adafruit `.mpy` bundles. |
| `kicad/` | Hardware: KiCad 10 project (`jophur.kicad_sch`, `jophur.kicad_pcb`). |

## Division of labour

- **Agent:** schematic edits, footprint/value assignment, libraries, ERC, BOM,
  netlists, exports, schematic→PCB sync, DRC, fab outputs, design review.
- **Human:** PCB placement and routing. Don't move footprints or route tracks.

## KiCad

The CLI is not on PATH:

```sh
KICAD_CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cd kicad
$KICAD_CLI sch erc --severity-all -o /tmp/erc.rpt jophur.kicad_sch
$KICAD_CLI sch export bom -o /tmp/bom.csv jophur.kicad_sch
$KICAD_CLI sch export pdf -o /tmp/jophur.pdf jophur.kicad_sch
$KICAD_CLI pcb drc --schematic-parity -o /tmp/drc.rpt jophur.kicad_pcb
```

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
python3 -m pytest          # tests in tests/ (pytest must be installed)
./script/deploy.sh         # copy code.py, lib/, setlists/ to /Volumes/CIRCUITPY
./script/read.sh           # copy code.py and lib/ back from the board
```

- Setlists are plain text in `circuit-python/setlists/`, one song per line.
  `code.py` loads `setlists/ftg.txt` at boot.
- Pin assignments are documented in the `Readme.md` table; the schematic is
  becoming the source of truth for wiring. Keep the two in agreement.
- `boot_out.txt` is from an older Feather M4 Express; the PCB targets the
  Feather RP2040.

## Git

- Work on a branch; `main` is the PR base.
- Small, focused commits. Gig-prep setlist changes get their own commits,
  separate from code or hardware.
- Don't push or open PRs unless asked.
