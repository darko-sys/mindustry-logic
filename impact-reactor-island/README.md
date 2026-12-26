# Impact reactor island

An impact reactor with its own power network. When the rest of the grid collapses, the reactor keeps running, and it can start again when there is no power left anywhere. The texts in the game are in German, the table below translates them.

![Layout with projector](docs/Bauplan_Projektor.png)

| Schematic | Size | When to use it |
|---|---|---|
| [Schlagreaktor_Insel_Projektor](schematics/Schlagreaktor_Insel_Projektor.msch) | 13x20 | The strongest one, with an overdrive projector inside the ring. Shows how much power it delivers and how much is still available |
| [Schlagreaktor_Insel_Projektor_ohne_Wand](schematics/Schlagreaktor_Insel_Projektor_ohne_Wand.msch) | 12x20 | The same without the walls. Only where no foreign power node is in range |
| [Schlagreaktor_Insel](schematics/Schlagreaktor_Insel.msch) | 13x20 | Without projector, needs less than half the material ([layout](docs/Bauplan.png)) |
| [Schlagreaktor_Insel_ohne_Wand](schematics/Schlagreaktor_Insel_ohne_Wand.msch) | 11x20 | Without projector and without walls |

The closed ring of plastanium walls keeps power nodes outside from linking themselves to the island. It costs 310 plastanium.

To import without downloading, copy a text from [clipboard](clipboard/) and import it from the clipboard in the game.

## How it works

Three networks, connected only by diodes that the processor switches:

- **Island** (yellow): the reactor, its cryofluid supply and small batteries.
- **Reserve** (red): three large batteries that start the reactor. Two RTG generators (pink) charge them if the grid cannot.
- **Grid** (green): four batteries on the right side. Your base goes here.

The reactor starts from the reserve, refills it, and only then feeds the grid. The version without projector also runs calmly for 10 seconds before it does. If the warmth drops, the island disconnects first.

## With or without projector

| At full load | Feeds the grid with | Blast compound | Titanium | A full vault lasts |
|---|---|---|---|---|
| Without projector | 5,900/s | 0.43/s | 0.63/s | 27 min |
| Projector without phase fabric | 8,650/s | 0.64/s | 0.93/s | 18 min |
| **Projector with phase fabric** | **13,090/s** | 0.96/s | 1.39/s | 12 min |

The projector hangs on the island network, so it keeps running when the grid collapses. It only runs while the reactor starts or works. You can delete it, for example when an overdrive dome is already in range: all networks stay connected and the island runs on. Leave the free space inside the ring empty.

## Setup

1. Blast compound on the left bridge at the top, titanium on the right one. One item per belt. Water and cryofluid are made inside.
2. Thorium on the bridge at the bottom, or fill the container once by hand. 300 thorium are enough for about 12 emergency starts.
3. Connect your grid to one of the four batteries on the right.
4. With projector: phase fabric on the bridge at the right edge, about 9 per minute.

More details in the German guides: [with projector](docs/ANLEITUNG_Projektor.md), [without](docs/ANLEITUNG.md).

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
| Abgabe | Only with projector: power that goes to the grid right now |
| Noch frei | Only with projector: power the island could deliver on top of that |
| Tempo | Only with projector: 100 % normal, 150 % with projector, 225 % with phase fabric |
| PHASENGEWEBE FEHLT | The projector has no phase fabric, the island runs slower |
| Kein Projektor | The projector was deleted or destroyed, the island runs at normal speed |
| NETZE VERBUNDEN! | Two of the three networks are connected, remove the foreign link |

## Measured

With the classes of build 28082 in a simulated world, not yet in a running game.

| Situation | Without projector | With projector and phase fabric |
|---|---|---|
| Start from a full reserve | feeds the grid after about 72 s | after 29 s |
| Everything empty, grid overloaded | after 193 s, uses 24 thorium | after 146 s, uses 24 thorium |
| Grid overloaded for 10 minutes | warmth stays at 100 %, reserve stays full | the same |
| Blast compound or titanium runs out | disconnects, starts again by itself when it is back | the same |

A large power node built nearby first, in 10 places, never connected to the island with walls, and every time without them.

## Good to know

- **If the processor is destroyed, the reactor keeps running, but the reserve drains and the RTG generators use up thorium.** A rebuilt processor takes over the running reactor.
- A diode only lets through what the grid uses, so a meter on the grid cannot see what the island could still deliver. "Noch frei" shows it. When the game stutters badly, the value can be off by about 10 %.
- The projector also speeds up machines up to about 12 tiles away, and their consumption rises with it.
- The walls do not help against a power node built inside the ring.
- `START` and `NOTSTART` at the top of the code ([with](code/Schlagreaktor_Insel_Projektor.mlog), [without projector](code/Schlagreaktor_Insel.mlog)) are the reserve levels for the start and for the RTG generators. `NOTSTART` has to be the higher one.
- Code and schematics are built by [a Python script](generator/reaktor_generator.py) (standard library only).
- The [power meter](../power-meter/) shows the state of your grid. Connect it to the grid, not to the island.

By Darko, made together with Claude Code.
