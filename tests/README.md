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

The integration suite builds the wheel, tests the installed commands and demo scenarios, and checks that pipx uninstalls the commands and its application environment.

Hardware is mocked; automated tests do not require an STLINK, relay, or USB hub.

## Run everything

Activate a local virtual environment with Python 3.12 to match CI, install Node.js 20 or newer, then run from the repository root:

```powershell
python -m pip install -e ".[gui,dev]" pipx
python tests/test.py
ruff check .
ruff format --check .
```

The test runner discovers the Python tests, including integration, then runs the frontend tests. It stops on the first failure.

## Run one side

```powershell
python -m unittest discover -s tests -t . -v
node tests/gui/desktop/frontend/run_frontend_tests.cjs
python -m unittest tests.integration.test_events tests.integration.test_ci_verification tests.integration.test_installed_wheel -v
```

## CI jobs

The [CI workflow](../.github/workflows/ci.yml) selects jobs based on changed files. Local integration tests cover the operating system you run them on. GitHub Actions runs the integration matrix on Windows, Ubuntu, and macOS.

On Linux, use the commands in the CI workflow to reproduce the runtime checks. They use `unshare` for namespace isolation, and the offline and process checks also use `strace`. GitHub publishes CodeQL results, release attestations, and badge updates from its workflows. See the [workflow overview](../.github/workflows/README.md) for what each check covers.

## Automatic Python formatting

Install the development tools and activate the repository's Git hook once:

```powershell
python -m pip install -e ".[dev]"
pre-commit install
```

On each commit, the hook runs Ruff lint with safe fixes and formats staged Python files. If a hook changes a file, stage it again and retry the commit. CI checks lint and formatting across the repository.

## Hardware checks

Automated tests do not exercise physical serial devices. Validate hardware-specific changes on the supported setup with a connected STLINK-V3PWR and the relevant hub or relay, then record device models and firmware versions used.
