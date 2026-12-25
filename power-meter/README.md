# Power meter

Shows the state of a power network on a large logic display: battery level, inflow, demand, balance, time until full or empty, and the last 4 minutes. The texts are in German, the table below translates them.

![Loading, draining, shortage, outage](docs/Vorschau.png)

Schematic: [Energieanzeige](schematics/Energieanzeige.msch), 8x6. To import without downloading, copy the text from [clipboard](clipboard/Energieanzeige.txt) and import it from the clipboard in the game.

## What to connect it to

Your main grid, the one that feeds production and defense. Two ways:

- **Power node:** link the node of the schematic to your grid.
- **Processor:** link the processor to any battery or node, up to 22 tiles away. This only measures and does not connect any networks. The block linked last counts.

With the [impact reactor island](../impact-reactor-island/), use the grid side. To watch the island or its reserve too, build a second meter without its power node and link the processor to a battery there. **Never link the meter's power node to the island or the reserve**, that would join the networks.

## Header

| Header | Meaning |
|---|---|
| STABIL, LÄDT, VOLL | Stable, charging, full |
| SINKT | Draining, the remaining time is shown |
| BALD LEER | Less than 60 seconds until empty |
| LEER | Batteries empty, but the demand is met |
| MANGEL | Batteries empty, only part of the demand is met |
| AUSFALL | Less than 10 % of the demand is met |
| STROMLOS | No producer, consumer or battery in the network |
| KEIN NETZ | No power block linked to the processor |

ZUFLUSS is inflow, BEDARF is demand, BILANZ is the balance, all per second. Power that arrives through diodes is included. VOLL IN and LEER IN are the time until full and until empty.

## Good to know

- The processor needs no power, so the meter also shows a total outage.
- Without batteries the graph shows how much of the demand is met.
- `VERLAUF` at the top of the [code](code/Energieanzeige.mlog) is the number of seconds per column of the graph.
- Code and schematic are built by [a Python script](generator/energie_generator.py) (standard library only).
- [German guide](docs/ANLEITUNG.md)

Tested with the classes of build 28082 in a simulated world, not yet in a running game.

By Darko, made together with Claude Code. The idea comes from the schematic "Power level meter" by GrimReaper. The code is written from scratch.
