# Standalone GUI backend

This package provides the Python side of the desktop interface. It serves the local frontend, exposes its native file and hardware APIs, starts STLINK capture processes, and opens result galleries and Matplotlib comparisons.

| Area | Modules |
| --- | --- |
| Desktop lifecycle | `launcher.py`, `app.py`, `api.py`, `file_picker.py`, `dialogs.py` |
| Measurement UI | `capture.py`, `capture_worker.py`, `meter_power.py`, `serial_ports.py` |
| Results | `results_gallery.py`, `comparison.py`, `comparison_window.py` |
| Preferences | `config.py`, `preferences.py` |
| Hardware automation | [`../../hil/backend/`](../../hil/backend/) — shared hub, relay and upload adapters |
| Frontend | [`../frontend/README.md`](../frontend/README.md) |

Capture and HIL subprocesses use the measurement components in [`../../../stlink/`](../../../stlink/) and the CLI entry point in [`../../../cli/`](../../../cli/). GUI telemetry is sent through `STLINK_GUI_EVENT_FILE`; ordinary CLI captures do not emit it unless the variable is set.
