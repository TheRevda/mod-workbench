# Mod Workbench

[![checks](https://github.com/TheRevda/mod-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/TheRevda/mod-workbench/actions/workflows/ci.yml)

Small tools for checking creature data before it reaches a game engine.

A balance edit can look harmless in JSON and still introduce a zero-second cooldown, an attack that costs more stamina than its owner has, or two creatures with the same key. This project catches those mistakes, keeps a record of each release, and gives a quick way to compare damage over a limited combat window.

It has three parts that work together:

| Part | Job |
| --- | --- |
| Python CLI | Validate creature packs, import releases, export simulator input |
| SQLite / SQL | Store immutable balance revisions and compare matched abilities |
| C++17 simulator | Calculate attacks and damage while accounting for stamina and regeneration |

The examples are fictional. This is an independent development tool, an official Alderon tool, or a substitute for an engine playtest.

## Try the Python and SQL parts

Python 3.11 or newer is enough. There are no runtime packages to install.

From this folder:

```console
python scripts/demo.py
```

The demo validates two sample releases, imports them into a temporary SQLite database, and prints the differences. It cleans up its database afterward.

To keep a database of your own:

```console
python -m modworkbench validate examples/creatures-1.0.0.json
python -m modworkbench import examples/creatures-1.0.0.json --db balance.db
python -m modworkbench import examples/creatures-1.1.0.json --db balance.db
python -m modworkbench compare marsh_creatures 1.0.0 1.1.0 --db balance.db
```

For the Reed Runner, the example change takes nominal DPS from `35.000` to `28.889`. That figure is useful for spotting a change, but it assumes attacks can keep firing. The simulator handles the stamina limit.

You can also install the command locally with `python -m pip install -e .`, then use `mod-workbench` instead of `python -m modworkbench`.

## Build the C++ simulator

Use CMake 3.20+ and a C++17 compiler. On Windows, install Visual Studio's C++ desktop tools. On Linux, a normal GCC or Clang installation works.

```console
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

On Windows, the executable is usually `build/Release/balance-sim.exe`. With a single-config Linux generator it is `build/balance-sim`.

```console
build/Release/balance-sim.exe examples/simulation.csv 10 5
```

The last two arguments are the combat window in seconds and stamina regenerated per second. The result is CSV, so it is easy to inspect or bring into a spreadsheet.

To simulate another validated release:

```console
python -m modworkbench export-sim examples/creatures-1.1.0.json > simulation.csv
build/Release/balance-sim.exe simulation.csv 10 5
```

The exporter selects the first ability by default. Use `--ability-index 1` to select the second ability for each creature. It fails before writing output if that selection is missing.

## What is actually tested

```console
python -m unittest discover -s tests -v
```

Tests cover error paths, non-finite numbers, duplicate keys, unusable stamina costs, repeated imports, attempts to overwrite an existing version, SQL constraints, version comparisons, and CLI exit codes. The C++ tests cover stamina depletion, regeneration, time boundaries and invalid inputs. GitHub Actions is configured to run both suites on Windows and Linux.

## A few deliberate limits

- The simulator uses one attack per creature. It does not model positioning, armor, hit chance, latency, interruptions or mixed rotations.
- An attack is allowed at `t=0` and exactly at the window endpoint. A ten-second window with a one-second cooldown can therefore contain eleven attacks.
- Regeneration is continuous, including during attack cooldowns. Real game rules may be different.
- SQL comparisons show abilities present in both versions; additions and removals are not shown as deltas yet.
- The data format is project-owned. There is no claimed compatibility with a private SDK.

See [the walkthrough](docs/walkthrough.md) for an example review and [design notes](docs/design.md) for the reasoning behind the implementation.

This project was The code, tests and limitations are available here so the work can be inspected rather than taken on trust.
