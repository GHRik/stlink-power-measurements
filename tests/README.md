# Tests

Test directories follow the source layout where practical:

- `cli/`: command-line capture and measurement options.
- `stlink/`: shared acquisition helpers and telemetry.
- `controllers/`: standalone measurement-time controllers.
- `gui/desktop/backend/`: desktop API, capture, results and comparison.
- `gui/desktop/frontend/`: shared GUI JavaScript behavior across layouts.
- `hardware/`: USB hub discovery and control, relay drivers, and Arduino uploader.
- `hil/`: HIL sequencing and configuration behavior.
- `gui_demo/backend/`: synthetic demo API.
- `gui_demo/frontend/`: demo wiring and API contract checks.
- `integration/`: behavior spanning multiple packages.

The integration group also builds the wheel, installs it in a temporary virtual environment, and runs all four installed console entry points with `--help`.

Hardware is mocked; automated tests do not require an STLINK, relay, or USB hub.

## Run everything

Install the project with GUI and CLI dependencies in a virtual environment, install Node.js 20 or newer, then run from the repository root:

```powershell
python -m pip install -e ".[gui]"
python tests/test.py
```

The runner discovers all Python tests, then runs the frontend tests. It stops on the first failure.

## Run one side

```powershell
python -m unittest discover -s tests -t . -v
node tests/gui/desktop/frontend/run_frontend_tests.cjs
```

## CI jobs

Every push and pull request runs five independent jobs: Backend Test, Frontend Test, Integration Test, Ruff, and Ruff format. Backend and integration tests run separately; the local `python tests/test.py` command still runs all tests.

## Automatic Python formatting

Install the development tools and activate the repository's Git hook once:

```powershell
python -m pip install -e ".[dev]"
pre-commit install
```

On each commit, the hook runs Ruff lint with safe fixes and formats staged Python files. If a hook changes a file, stage it again and retry the commit. CI checks lint and formatting across the repository.

## Hardware checks

Automated tests do not exercise physical serial devices. Validate hardware-specific changes on the supported setup with a connected STLINK-V3PWR and the relevant hub or relay, then record device models and firmware versions used.
