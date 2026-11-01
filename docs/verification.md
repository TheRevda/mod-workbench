# Local verification

Checked on Windows with Python 3.13 and MSVC 19.50 on 2026-12-11.

- Python unit/CLI tests: 11 passed.
- CMake Release build: succeeded.
- CTest: simulation contract suite passed.
- `python scripts/demo.py`: validated/imported both example releases and produced the expected comparison.
- Simulator CLI: matched `examples/expected-10s-5regen.csv` for a 10-second window with 5 stamina regenerated per second.
- Python wheel: built successfully; an isolated install could find and execute the packaged SQL schema.

The first published GitHub Actions run also passed on **Windows and Linux**: [view the run and logs](https://github.com/TheRevda/mod-workbench/actions/runs/48820540175). Both jobs ran the Python tests, demo, C++ build, CTest suite and simulator CLI. The README badge tracks the current workflow status rather than assuming later commits pass.
