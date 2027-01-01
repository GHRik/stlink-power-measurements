# GitHub Actions

| Workflow or check | What question does it answer? | Limits |
| --- | --- | --- |
| [Backend and Frontend Tests](ci.yml) | Do Python and JavaScript tests pass? | Synthetic data and simulated hardware only. |
| [Code Quality](ci.yml) | Do Ruff lint and format checks pass? | Covers lint and formatting rules. |
| [OS Integration](ci.yml) | Can the wheel run demo, analysis and HIL dry-run on Windows, Ubuntu and macOS? Does pipx install and remove it cleanly? | GUI startup uses a headless adapter. Physical devices and native rendering are outside scope. |
| [Offline Runtime](ci.yml) | Do demo, analysis and HIL dry-run work offline without observed IP connection or addressed-send attempts? | Linux only. Covers the traced scenarios after dependency installation. |
| [No Unexpected Processes](ci.yml) | Does the offline wheel install match expectations, and does the installed CLI launch only allowed processes? | Linux only. Runtime tracing covers demo, analysis and HIL dry-run. |
| [No Hanging Resources](ci.yml) | Do tested scenarios clean up child processes, temporary files and mocked serial connections? | Linux only. File checks cover test directories and allow the expected controller stop file. |
| [CodeQL](codeql.yml) | Do the Python and JavaScript scans complete and submit their findings? | Scan success does not establish that the code is vulnerability-free. |
| [Detect changed paths](changed-paths.yml) | Which checks should run for this change? | Uncertain changes, tags and manual CI runs trigger the full suite. Skipped checks provide no result for that commit. |
| [Release Security](release-security.yml) | Did full CI pass for the tag's commit, and did both attestations verify for the same wheel? | Only version tag runs publish releases. Manual runs verify and upload artifacts. The SBOM lists Python runtime dependencies resolved on Linux. |
| [README badges](badges.yml) | What ran, and what was the result for this commit or release? | Badge images may be cached. Check the displayed SHA or tag against the [status manifest](https://github.com/GHRik/stlink-power-measurements/blob/badges/status.json). |

Physical accuracy, calibration and electrical behavior are covered separately in [Testbench validation](../../docs/testbench_validation/README.md).

Before creating a version tag, run `python .github/scripts/sync_citation.py` from the
repository root, or run **Release Security** on `master` with **sync_citation** enabled.
The tag build checks that the citation version matches the package.

Release Security reuses a complete, successful CI run from a push to `master` for the
exact tagged commit. It waits for a matching run already in progress. If that run
finishes without a full pass, or no matching run appears, Release Security runs full CI
itself. If master CI remains in progress after 20 minutes, rerun Release Security once it finishes. In both cases it builds and verifies the release artifacts for the tag.

If GitHub records that a hosted runner could not be acquired, the release can proceed
with at least one successful OS integration job and all other required checks passing.
The release notes list the platforms that passed.
