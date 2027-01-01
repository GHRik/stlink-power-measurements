# GitHub Actions

| Workflow | What it checks |
| --- | --- |
| [CI](ci.yml) | Runs backend and frontend tests, exercises the installed wheel on Windows, macOS, and Ubuntu, and checks Python linting and formatting with Ruff. |
| [CodeQL](codeql.yml) | Scans Python and JavaScript/TypeScript for security issues and feeds the **Code Security (CodeQL)** badge. The workflow also has a weekly schedule. |
| [E2E No Internet Connection](offline-runtime.yml) | Installs the package, then generates and analyzes demo data in a network namespace without external access. |
| [Test no hanging resources](no-hanging-resources.yml) | Checks for leftover processes and unexpected empty files after CLI commands and after both cooperative and forced controller shutdown. The controller's empty stop marker is expected. |
| [No Unexpected Processes](no-hidden-process.yml) | Inspects the wheel for Python startup hooks and checks what it installs. Then it traces demo and analysis in the installed CLI, allowing only the CLI and Matplotlib's font-listing helper. |
| [Detect changed paths](changed-paths.yml) | Selects which jobs need to run using the rules in [changed_paths.py](../scripts/changed_paths.py). Jobs outside the selected groups appear as **Skipped**. |
| [README badges](badges.yml) | Updates the public badges from the latest completed runs on `master`, with skipped checks shown separately from passes. |

Pushing a tag enables the full suite of tests and code scans regardless of the changed files. Badges reflect branch runs on `master`.
