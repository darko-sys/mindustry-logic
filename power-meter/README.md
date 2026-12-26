# Power meter

Shows the state of a power network on a large logic display: battery level, inflow, demand, balance, time until full or empty, and the last 4 minutes. The texts are in German, the table below translates them.

![Full, charging, draining, shortage](docs/Vorschau.png)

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

ZUFLUSS is inflow, BEDARF is demand, BILANZ is the balance, all per second. The values are averaged, a big change shows after about 5 seconds. Power that arrives through diodes is included. VOLL IN and LEER IN are the time until full and until empty.

## Good to know

- The processor needs no power, so the meter also shows a total outage.
- Without batteries the graph shows how much of the demand is met.
- The newest value of the graph is on the right. Each column is the average of 6 seconds, stored in the two memory cells next to the processor.
- At the top of the [code](code/Energieanzeige.mlog), `VERLAUF` is the number of seconds per column and `GLATT` the smoothing in milliseconds.
- Code and schematic are built by [a Python script](generator/energie_generator.py) (standard library only).
- [German guide](docs/ANLEITUNG.md)

## New in 1.1

- **Steady values.** The game reports power from diodes multiplied by the jitter of the frame rate. With a constant 3,600/s the old version showed anything from 688 to 12,000 when the game stuttered, now it shows 3,585 to 3,609. The inflow is worked out from the demand and the change of the batteries.
- **No false dip in the graph.** It scrolls now. Before, it was overwritten in circles, and the gap in front of the newest column looked like a dip.
- The header no longer flips between VOLL and SINKT.
- Coming from 1.0, rebuild the whole meter, the memory cells are new.

Tested with the classes of build 28082 in a simulated world, not yet in a running game.

By Darko, made together with Claude Code. The idea comes from the schematic "Power level meter" by GrimReaper. The code is written from scratch.
