# MIGOL: Conway's Game of Life for Mindustry

Wrapping worlds (torus), random soup or presets by switch, name and generation on a message block.

![Patterns of the lead processor version](docs/preview-lead-processor.png)

## Pick a version

| Version | World | Processors | Schematics | Guide (German) |
|---|---|---|---|---|
| **Lead processor** | 104 x 12 per worker, e.g. 104x96 with 8 | 1 lead + any number of workers | [4 workers](schematics/GoLN_Start4.msch), [8 workers](schematics/GoLN_Mittel8.msch), [10 workers, largest display](schematics/GoLN_Max10.msch), [single worker to extend](schematics/GoLN_Rechenprozessor.msch) | [Anleitung](docs/ANLEITUNG_LEITPROZESSOR.md) |
| **Four processors** | 96x52 | 4 | [tile wall](schematics/GoL4_Kachelwand.msch) | [Anleitung](docs/ANLEITUNG_4_PROZESSOREN.md) |
| **One processor** | 48x24 | 1 | [tile wall](schematics/GoL_Kachelwand.msch), [large display](schematics/GoL_Display.msch) | [Anleitung](docs/ANLEITUNG.md) |

- All of them use hyper processors. They need cryofluid, and an overdrive dome (power, phase fabric, silicon) makes them 2.5 times faster.
- Every version except the single worker also comes as `_Sandbox` with infinite sources built in. Start with [the 8 worker sandbox](schematics/GoLN_Mittel8_Sandbox.msch).
- To import without downloading, copy a text from [clipboard](clipboard/) and import it from the clipboard in the game.
- Names and messages inside the game are in German.

## How it works

- One line of up to 52 cells is one number. Bitwise operations compute all cells of a line at once.
- Only lines that changed, and their neighbours, are computed again, and only changed cells are drawn.
- Processors read the border lines straight from the variables of their neighbours. No memory cells are needed.
- The lead processor counts the workers, splits the world between them and shows the number of workers and the largest useful display on a message block. Workers can be added or removed while it runs.

The code is in [code](code/). The Python scripts in [generator](generator/) build code and schematics (standard library only). Run them inside that folder, the result goes to `ausgabe/`.

Tested against the logic classes of Mindustry build 28082 (bleeding edge) in a simulated world, not yet in a long running game.

## Before that: the 2021 attempt

I tried this by hand in May 2021 and got to an 11x11 world: [archive-2021](archive-2021/). My wish list back then said that only the changed cells and their neighbours should be computed. That is what the current versions do.

| | [2021](archive-2021/) | now |
|---|---|---|
| World | 11x11 = 121 cells | up to 104x120 = 12480 cells with 10 workers, more is possible |
| World stored in | memory banks, one value per cell | variables, up to 52 cells per number |
| Computed per generation | every cell | changed lines and their neighbours |
| Written | by hand | together with Claude Code |
