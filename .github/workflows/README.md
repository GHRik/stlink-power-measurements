# GitHub Actions

| Workflow | Verifies | Scope limits |
| --- | --- | --- |
| [CI](ci.yml) | Backend and frontend tests, Ruff, and installed-wheel demo, analysis, HIL dry-run, frontend assets and headless GUI demo on Windows, macOS and Ubuntu. Linux and macOS also run controller cleanup tests. | The GUI smoke test exercises the real desktop bootstrap and demo API behind a headless display adapter. Native webview rendering and physical measurements are outside its scope. |
| [CodeQL](codeql.yml) | Runs static analysis for Python and JavaScript/TypeScript and publishes results to code scanning. The badge reports whether the analyses ran successfully. | A green badge does not mean there are no alerts, vulnerabilities or malicious behaviors. |
| [E2E No Internet Connection](offline-runtime.yml) | Runs CLI demo, analysis, HIL dry-run and the headless GUI demo in an isolated Linux network namespace. A syscall trace rejects observed IPv4/IPv6 connection or addressed-send attempts, including failed attempts. A deliberate failed connection confirms the detector is working. | Dependency setup may use the internet. This covers the traced scenarios and IP syscalls, not native webviews, firmware downloads, arbitrary controller scripts or other application paths. |
| [Runtime Cleanup](no-hanging-resources.yml) | Checks for live descendants and unexpected empty files after demo, analysis, failed capture startup and controller shutdown. Exercises real GUI capture and HIL workers with simulated hardware, exceptions and cancellation, and checks their temporary directory. Covers serial closure with a mock port. | The documented empty controller.stop marker is expected. File checks are scoped to test output and temporary directories. The workflow does not audit all system resources. |
| [Wheel and CLI Process Check](no-hidden-process.yml) | Checks wheel startup hooks and packages installed by an offline wheel-only install. Separately traces the installed CLI's demo, analysis and HIL dry-run. Intentional executable and fork tests verify the detector. | Matplotlib may invoke fc-list during plotting. This does not inspect arbitrary Python code inside the CLI, every dependency's internals, native GUI processes or actual device operations. |
| [Detect changed paths](changed-paths.yml) | Selects affected groups using [changed_paths.py](../scripts/changed_paths.py). Shared fixtures and uncertain changes fall back to the full suite. | Skipped jobs provide no verification for that commit. |
| [Release Security](release-security.yml) | Builds one wheel and verifies its provenance and CycloneDX SBOM attestations. Tag runs publish both assets together. | Manual runs upload artifacts. The SBOM lists Python runtime packages resolved with the CLI and GUI extras on Linux. |
| [README badges](badges.yml) | Publishes pending, skipped, failed, cancelled and successful results for the current master SHA. Badges show the short SHA, and the [status manifest](https://github.com/GHRik/stlink-power-measurements/blob/badges/status.json) records the full commit and workflow run IDs. | Badge images may be cached temporarily. Match the displayed SHA to the commit you are reviewing. |

Pushing a tag enables the full suite. Manually starting a test workflow also enables all checks
in that workflow, regardless of changed files.
Automatic checks run on pushes to `master` and on pull requests. One badge publishing run
starts after the main CI workflow finishes on `master`. It waits up to five minutes for
the other checks on that commit and marks any unfinished checks as pending. Manually run
**README badges** to refresh CI results after a standalone check or a delayed result. Release
badges verify the wheel and SBOM from the latest published release and report its tag. Manual
runs do not update them.

These are software tests. Synthetic samples and mocked hardware verify decoding, conversions,
time windows, statistics, exported files and software cleanup. Physical accuracy, instrument
calibration, electrical behavior and hardware reliability require separate measurements.
See [Testbench validation](../../docs/testbench_validation/README.md).
