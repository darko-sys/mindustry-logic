# Impact reactor island

An impact reactor with its own power network. When the rest of the grid collapses, the reactor keeps running, and it can start again when there is no power left anywhere. The texts in the game are in German, the table below translates them.

![Layout](docs/Bauplan.png)

| Schematic | Size | When to use it |
|---|---|---|
| [Schlagreaktor_Insel](schematics/Schlagreaktor_Insel.msch) | 13x20 | The normal choice. A closed ring of plastanium walls keeps power nodes outside from linking themselves to the island |
| [Schlagreaktor_Insel_ohne_Wand](schematics/Schlagreaktor_Insel_ohne_Wand.msch) | 11x20 | Without the walls, 310 plastanium cheaper. Only where no foreign power node is in range |

To import without downloading, copy a text from [clipboard](clipboard/) and import it from the clipboard in the game.

## How it works

Three networks, connected only by diodes that the processor switches:

- **Island** (yellow): the reactor, its cryofluid supply and small batteries.
- **Reserve** (red): three large batteries that start the reactor. Two RTG generators (pink) charge them if the grid cannot.
- **Grid** (green): four batteries on the right side. Your base goes here.

The reactor starts from the reserve, refills it, runs calmly for 10 seconds, and only then feeds the grid. If its warmth drops, it disconnects first.

## Setup

1. Blast compound on the left bridge at the top, titanium on the right one. One item per belt. Water and cryofluid are made inside.
2. Thorium on the bridge at the bottom, or fill the container once by hand. 300 thorium are enough for about 12 emergency starts.
3. Connect your grid to one of the four batteries on the right.

More details in the [German guide](docs/ANLEITUNG.md).

| Message | Meaning |
|---|---|
| AUS (Schalter) | Off, the switch is the main switch |
| WARTET auf Material oder Reserve | Waits for 20 blast compound, 20 titanium and 40 % reserve |
| KÜHLUNG FÜLLEN | Fills up cryofluid, the reactor is still off |
| FÄHRT HOCH | Heats up from the reserve |
| LÄDT DIE RESERVE | Runs and refills the reserve |
| STABIL, gibt Strom ab | Stable, feeds the grid |
| STÖRUNG, Netz getrennt | Warmth drops, disconnected from the grid |
| START ABGEBROCHEN | Material or reserve ran out during the start |
| Notstarter lädt die Reserve | The RTG generators charge the reserve |
| NOTSTARTER OHNE THORIUM | No thorium for the emergency start |
| NETZE VERBUNDEN! | Two of the three networks are connected, remove the foreign link |

## Measured

With the classes of build 28082 in a simulated world, not yet in a running game.

| Situation | Result |
|---|---|
| Start from a full reserve | feeds the grid after about 72 s |
| Everything empty, grid overloaded | feeds the grid after 193 s, uses 24 thorium |
| Grid overloaded for 10 minutes | warmth stays at 100 %, reserve stays full |
| Output | about 6300 power units per second |
| Blast compound or titanium runs out | disconnects, starts again by itself when it is back |
| Large power node built nearby first, 10 places | with walls never connected to the island, without walls every time |

## Good to know

- **If the processor is destroyed, the reactor keeps running, but the reserve drains and the RTG generators use up thorium.** A rebuilt processor takes over the running reactor.
- The walls do not help against a power node built inside the ring.
- `START` and `NOTSTART` at the top of the [code](code/Schlagreaktor_Insel.mlog) are the reserve levels for the start and for the RTG generators. `NOTSTART` has to be the higher one.
- Code and schematics are built by [a Python script](generator/reaktor_generator.py) (standard library only).
- The [power meter](../power-meter/) shows the state of your grid. Connect it to the grid, not to the island.

By Darko, made together with Claude Code.
