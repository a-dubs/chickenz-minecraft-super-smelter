# Chickenz Minecraft Super Smelter

A four-arm, 96-furnace smelter for vanilla Minecraft Java 1.21.11. The target is **9.6 items per second** across four banks of 24 furnaces. A single input loop carries each batch from the balcony through all four arms.

**[Open the design notebook](super-smelter.html)** by downloading the HTML file and opening it locally in a browser. The layout, calculations, circuit notes, interactive 3D viewer, recorded loader run and decision journal work offline. GitHub displays the source when you follow the file link.

## Try the loader in Creative

The [Litematica schematic](slope-loader-96.litematic) covers the **96-item loading bench**. The rest of the smelter is in design. You can also inspect the [standalone 3D replay](work/loader-viewer.html) locally without Minecraft.

1. Download the schematic and put it in your Minecraft instance’s `schematics` directory. Load it with Litematica in a Creative test world. Keep the original orientation for the first trial.
2. Check that the copper bulb is lit, the activator rail is powered and the piston stop is extended. Leave the air gap above the rail clear.
3. Put **97 sand** in the purple shulker and **one empty hopper minecart** in the dispenser. Press the stone button once.
4. Expect 96 sand in the departing cart and one in the box. Remove the cart from the brake rails before repeating.

The automated test exports the bench, reads it back through Litemapy and tests the converted structure in vanilla GameTest. A client-side Litematica paste still needs a Creative check.

## What we measured

The recorded run covered 35 scheduled launches and 3,110 items, including a 37-item batch and 18 consecutive loads from a full shulker. All 34 intervals between departures were 200 game ticks. At 20 ticks per second, each cycle has 96 ticks of loading and 104 ticks (5.2 seconds) for everything else.

| Event | Game ticks after the start pulse |
| --- | ---: |
| Cart appears | 7 |
| First pickup | 29 |
| Item 96 enters the cart on a full load | 124 |
| Pickup disabled | 125 |
| Stop retracts | 131 |
| Exit detector triggered | 157 |
| Next scheduled start | 200 |
| Next first pickup | 229 |

The harness supplies boxes and carts, schedules the starts and removes departing carts. **The next experiment is an automatic changeover between two 96-item boxes.** Waiting for the exit detector leaves 43 ticks before the next scheduled start. Verify clearance, shell recovery and the next launch together. The full 104-tick gap includes the departing cart’s travel and the next cart’s startup.

## Check the results

From the repository root, run the offline checks with Python 3.10 or newer. No game or third-party packages are needed.

```sh
python3 gametest/check.py
```

For the per-cart timing table, run `python3 work/check-loader-timing.py`. The [first-cart trace](work/first-cart.txt) explains the signals. The [test evidence](work/loader-test-evidence.zip) and [timing and replay archive](work/loader-timing-and-replay.zip) preserve the original logs and scripts.

### Run a fresh GameTest

Use Java 21, Python 3.12 and your own official vanilla **1.21.11 server JAR**. Supply the JAR path as the last argument. The runner checks its version by hash.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r gametest/requirements.txt
.venv/bin/python gametest/run.py /path/to/1.21.11.jar
```

Each run uses a temporary world. **Keep the test functions out of player worlds.** They clear dropped items and hopper minecarts. The runner writes a new schematic, block layout, vanilla structure, logs, scene data and viewer under `build/trial-*/`. It also checks that an intentionally late launch fails the timing test. Compare the results before replacing any published file.

## Follow the design history

The notebook’s Journal explains the decisions. Git tags [draft-01](https://github.com/a-dubs/chickenz-minecraft-super-smelter/tree/draft-01) through [draft-07](https://github.com/a-dubs/chickenz-minecraft-super-smelter/tree/draft-07) preserve the seven original snapshots. To inspect an older plan without changing your checkout, run

```sh
git show draft-06:super-smelter.html > /tmp/super-smelter-06.html
git diff draft-06 draft-07 --stat
```

The early [timing model](work/smelter-timing.html), [plus-shaped loop study](work/plus-loop.html) and [loader study](work/loader-trial.html) are retained for reference. Use the current notebook for design decisions and [AGENTS.md](AGENTS.md) for the editing and validation workflow.
