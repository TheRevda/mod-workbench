# Reviewing a balance change

The example pack contains two invented creatures: a fast Reed Runner and a slower Marsh Guard. The numbers are demonstration data, not statistics copied from a game.

In `1.1.0`, the Runner's bite drops from 28 to 26 damage, its cooldown increases from 0.8 to 0.9 seconds, and stamina cost rises from 10 to 12. The Guard's bite increases from 72 to 78 damage.

Run `python scripts/demo.py`. The comparison should show:

| Ability | Old nominal DPS | New nominal DPS | Difference |
| --- | ---: | ---: | ---: |
| heavy_bite | 32.727 | 35.455 | +2.728 |
| quick_bite | 35.000 | 28.889 | -6.111 |

Next, export each release to a separate CSV and run the C++ simulator with the same duration and regeneration settings. This distinguishes a cooldown change from a stamina bottleneck. Keep those settings alongside the results; a DPS number without its assumptions is easy to misread.

For a quick failure check, copy the JSON and set a cooldown to zero. Validation should exit with code 2 and identify the affected ability. Try importing altered data under `1.0.0`: the importer should reject the edit and leave the original release intact.

These are also useful things to demonstrate in a short recording: one successful run, one rejected input, and a version comparison. There is no need to present the tool as older or more complete than it is.
