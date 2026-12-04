# Tests

Test directories follow the source layout where practical:

- `cli/`: command-line capture and measurement options.
- `stlink/`: shared acquisition helpers and telemetry.
- `controllers/`: standalone measurement-time controllers.
- `gui/standalone/backend/`: desktop API, capture, results and comparison.
- `gui/frontend/`: shared GUI JavaScript behavior across layouts.
- `gui/hil/backend/`: HIL sequencing, hub, relay and upload behavior.
- `gui_demo/backend/`: synthetic demo API.
- `gui_demo/frontend/`: demo wiring and API contract checks.
- `integration/`: behavior spanning multiple packages.

Hardware is mocked; automated tests do not require an STLINK, relay, or USB hub.

## Run everything

Install the project and GUI dependencies in a virtual environment, install Node.js 20 or newer, then run from the repository root:

```powershell
python -m pip install -e ".[gui]"
python tests/test.py
```

The runner discovers all Python tests, then runs the frontend tests. It stops on the first failure.

## Run one side

```powershell
python -m unittest discover -s tests -t . -v
node tests/gui/frontend/run_frontend_tests.cjs
```

## CI selection

CI follows the source layout and runs the matching group. Cross-package checks run with the related group:

| Changed source | CI tests |
| --- | --- |
| `src/cli/` | `tests/cli/`; `stlink_measure.py` also runs `tests/integration/` |
| `src/stlink/` | `tests/stlink/`, `tests/cli/`; `events.py` also runs `tests/integration/` |
| `src/controllers/` | `tests/controllers/`, `tests/stlink/` |
| `src/gui/standalone/backend/` | Standalone and HIL backend tests |
| `src/gui/hil/` | HIL and Standalone backend tests |
| `src/gui_demo/backend/` | `tests/gui_demo/backend/` and `tests/gui_demo/frontend/test_demo_wiring.cjs` |
| `src/gui/standalone/frontend/` | `tests/gui/frontend/` and the demo integration check in `tests/gui_demo/frontend/` |
| `src/gui_demo/frontend/` | `tests/gui_demo/frontend/` |

Changes to shared test infrastructure, dependencies or backend workflow settings run the full backend suite. The frontend runner accepts `gui`, `demo` or `all`; `python tests/test.py` still runs everything locally.

## Automatic Python formatting

Install the development tools and activate the repository's Git hook once:

```powershell
python -m pip install -e ".[dev]"
pre-commit install
```

On each commit, the hook runs `ruff format` on staged Python files. If it changes a file, stage that file again and retry the commit. The backend CI also checks formatting for changed Python files.

## Hardware checks

Automated tests do not exercise physical serial devices. Validate hardware-specific changes on the supported setup with a connected STLINK-V3PWR and the relevant hub or relay, then record device models and firmware versions used.
