# Material Supply

Flares carry items from the core to fixed targets, for example silicon and phase fabric to overdrive domes. There are two versions that solve this in different ways. Both handle up to 24 targets.

| | [Version 1](version-1/) | [Version 2](version-2/) |
|---|---|---|
| Idea | Every flare has its own target | A target that runs low takes any free flare |
| Strong at | High, steady demand: a loaded flare is always waiting at the target | Many targets with few flares, losses, changes |
| Flares for 11 targets | 11 | 3 |
| Made by | Darko, November 2023 | Darko, together with Claude Code, December 2026 |

## Schematics

| | Without targets | Example with 11 targets of one certain map |
|---|---|---|
| Version 1 | [Delivery](version-1/schematics/Delivery.msch) | [ddelivery](version-1/schematics/ddelivery.msch) |
| Version 2 | [Material_Supply_Empty](version-2/schematics/Material_Supply_Empty.msch) | [Material_Supply](version-2/schematics/Material_Supply.msch) |

To import without downloading, copy a text from the `clipboard` folder of the version and import it from the clipboard in the game.

## Which one to use

How much of the time a target was without its item, with 11 targets, 35 to 127 tiles from the core. Each value is the average of 6 simulated worlds.

| Use per target | Flares | Version 1 | Version 2 |
|---|---|---|---|
| 1 item every 5 s, like an overdrive dome | 4 | 64 % | 0 % |
| | 8 | 27 % | 0 % |
| | 11 | 0 % | 0 % |
| 1 item every 2 s | 4 | 64 % | 11 % |
| | 8 | 27 % | 0.3 % |
| | 11 | **0 %** | 0.4 % |

With 3 flares, version 2 has no gaps at one item every 5 s either.

| Situation | Version 1 | Version 2 |
|---|---|---|
| Core upgraded | Press the switch once | Keeps working |
| A flare dies | Keep about 2 spare flares, or press the switch after replacing it | The other flares take over |
| Items in the core run low | Delivers down to the last one | Leaves 100 in the core |
| Units flagged by other processors | Takes them over | Leaves them alone |

## Setup, version 1

1. Build the schematic, a message block and a switch. Link both to the processor, their names have to be `message1` and `switch1`.
2. Open the processor. Set `num_dest` to the number of targets and enter position and item of each target, starting with `dest1_x`, `dest1_y`, `ore1`. Leave `dest_units` at 1.
3. Build one flare per target.

The switch resets the program. `Delivery` uses a micro processor, `ddelivery` a logic processor. The micro processor is enough for normal demand. At one item every 2 seconds it reacts too slowly, use a logic processor there.

## Setup, version 2

1. Build the schematic and a few flares. Message block and switch are included and linked.
2. Open the processor and enter position and item of each target, `ore` 0 means not used.

| Line | Meaning |
|---|---|
| `set UNIT @flare` | Which unit flies, `@poly` for example |
| `set KEEP 100` | This much of every item stays in the core |
| `set FILL 0.6` | A target is refilled when it drops below 60 % of its capacity |

- A flare loads what is missing at the target, plus 2 items for its use during the flight. Leftovers go on to the next target if they cover at least half of what it needs. Otherwise the flare refills at the core first. It does not wait at a target with less than 3 items.
- At very high demand the processor is the limit, not the distance. Build the schematic twice and split the targets, or use a hyper processor (needs cryofluid). A micro processor is too slow for version 2.
- A single distant target with very high demand can be entered in two slots, then two flares serve it. For all other targets this makes things worse.
- The switch releases all units of this type that no other processor is controlling. Use it if they still carry the flag of another program, such as version 1.
- Several of these processors can share the same flares.
- If there is no building at a target, the message block says so. The program looks again every 20 seconds.
- Turrets work as targets, but one loaded flare waits at each of them all the time. Plan one extra flare per turret.
- Code and schematics are built by [a Python script](version-2/generator/delivery_generator.py) (standard library only).

In both versions a building that needs two items gets two targets.

[German guide](docs/ANLEITUNG.md)

Tested with the classes of build 28082 in a simulated world, version 2 also briefly in a running game.
