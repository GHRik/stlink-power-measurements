# Output files

[Quick Start](../README.md#quick-start) · [Methodology](methodology.md) · [Plot interpretation](interpretation.md)

Each capture creates a session directory: `results/<name>_<date>_<time>/`. It contains one repeat directory per requested capture; the count and names depend on the command options.

| Location / file | Contents |
| --- | --- |
| `repeat_NNN/` | Raw `samples.csv`, received `stream.bin`, metadata, command log, per-repeat analysis and current plot. |
| `comparison_eng.*` | Current traces for the session's valid repeats. |
| `statistics_eng.*` | Per-repeat means and energy, plus aggregate statistics. |
| `runs_summary.csv`, `statistics.csv` | Per-repeat and aggregate numeric results. |
| `session_config.json`, `warmup.json` | Capture configuration and warm-up information. |
| `excluded_runs.json` | Repeats excluded from analysis and their reasons. |

For new captures, `metadata.json` includes the STLINK acquisition summary, including its reported minimum and maximum current. The per-repeat plot distinguishes the API maximum from the maximum among samples saved by this tool.

Plots are exported as PNG and SVG. CSV files use semicolons and decimal points. New captures are ignored by Git. One recent example session is versioned under `results/`; plots shown in documentation are stored under `docs/images/`. Historical raw sessions remain local and should be archived separately.

## Optional controller output

When `--controller` is used, each repeat also contains `controller.log` and the controller shutdown marker. Controller-specific files are written by the controller itself, and its result is recorded in `metadata.json`.

The shutdown marker `controller.stop` is intentionally empty. Controllers have three seconds
to stop cooperatively. Windows uses a dedicated Job Object and Linux/macOS use a dedicated process
group, so a child in the same scope is cleaned up even if the script exits first. A POSIX worker
that creates a different session or process group is outside cleanup. On Windows, processes
started by an external broker outside the job are also outside cleanup. Controller scripts
should keep their workers in the managed scope and wait for them before exiting.

## Recreate reports

Run from the repository root and replace the example path with your session directory:

```powershell
.\.venv\Scripts\python.exe -m src.cli.stlink_measure analyze --root results/my_test_20261205_120000_123456
```

Append `--from-s 4 --to-s 8` to analyze a time range. The start is included and the end is excluded. Reports and plots are regenerated; raw sample CSV files are preserved.
