# Storage Control 2

Shows the fill level of 16 items of a vault, container or core and unloads everything above a limit (95 %).

![Layout](docs/layout.png)

| Schematic | What happens to the surplus |
|---|---|
| [Storage_Control](schematics/Storage_Control.msch) | Leaves through the 8 unloaders. Connect conveyors to them |
| [Storage_Control_Incinerators](schematics/Storage_Control_Incinerators.msch) | Is burned. Connect power to the node |

To import without downloading, copy a text from [clipboard](clipboard/) and import it from the clipboard in the game.

The vault is filled from the left, the blue area in the picture (not part of the schematic). A micro processor does all the work, it needs no power.

## Which unloader handles what

Two items share an unloader. If both are above the limit, the fuller one goes first.

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| surge alloy, copper | phase fabric, lead | plastanium, metaglass | silicon, coal | graphite, scrap | titanium, spore pod | thorium, pyratite | blast compound, sand |

One unloader moves about 11 items per second. If a pair receives more than that for long, the storage fills up.

## Good to know

- `LIMIT` at the top of the [code](code/storage_control.mlog) is the limit in percent.
- To use a container or a core instead of the vault, remove the vault and link the other storage to the processor. The linked block with the largest capacity counts.
- If the storage is missing, the message block says so. A new one in the same place is found again by itself.
- **If the processor is destroyed, unloaders keep running and empty the storage.** The old version has the same weakness.
- Code and schematics are built by [a Python script](generator/storage_control_generator.py) (standard library only).

## Compared to the version of April 2021

The [original](archive-2021/) was written by hand and still runs unchanged on build 28082. This rework was made together with Claude Code. Both were measured with the game's own classes in a simulated world, not yet in a long running game.

| | [2021](archive-2021/) | now |
|---|---|---|
| Storage destroyed and rebuilt | stops unloading | keeps working |
| Storage built after the processor | never starts | starts by itself |
| Full vault, all 16 items, level after 100 s | 919 to 932 of 1000 | 942 to 949 of 1000 |
| Two items at 10 per second each on one unloader | first item wins, second is blocked | both get the same share |
| Instructions | 287 | 150 |
| Schematic contains | the processor | everything |
