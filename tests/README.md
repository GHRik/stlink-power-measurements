# Tests

Tests are grouped by application side:

- `backend/`: Python CLI, measurement protocol and analysis, desktop backend, and HIL orchestration. Hardware access is mocked; no STLINK, relay, or USB hub is required.
- `frontend/`: JavaScript behavior tests run with Node.js's built-in test runner; no npm packages or browser are required.

## Run everything

Install the project and GUI dependencies in a virtual environment, install Node.js 20 or newer, then run from the repository root:

```powershell
python -m pip install -e ".[gui]"
python scripts/test.py
```

The runner executes the backend suite first and then the frontend suite. It stops on the first failure.

## Automatic Python formatting

Install the development tools and activate the repository's Git hook once:

```powershell
python -m pip install -e ".[dev]"
pre-commit install
```

On each commit, the hook runs `ruff format` on staged Python files. If it changes a file, stage that file again and retry the commit. The backend CI also checks formatting for changed Python files.

## Run one side

```powershell
python -m unittest discover -s tests/backend -t . -v
node scripts/run_frontend_tests.cjs
```

The GitHub Actions workflows use these separate commands. A change to backend paths runs only backend tests; a change to frontend paths runs only frontend tests. If a change touches both, both workflows run.

## Hardware checks

Automated tests do not exercise physical serial devices. Validate hardware-specific changes on the supported setup with a connected STLINK-V3PWR and the relevant hub or relay, then record the device models and firmware versions used.
