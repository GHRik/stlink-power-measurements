# Architecture

- `src/cli/` contains the `stlink-measure`, `stlink-hil` and `arduino-upload` entry points. Shared board profiles and HIL examples are in `src/cli/configuration/`.
- `src/stlink/` implements meter communication, capture, data storage, analysis and report generation.
- `src/hardware/` provides the USB hub, relay and Arduino upload drivers used by automation.
- `src/hil/` validates HIL configuration and sequences firmware upload, switching and measurement across DUTs.
- `src/controllers/` contains the optional scripts that can run alongside a measurement.
- `src/gui/` contains the desktop UI and its Python bridge; the UI reuses the project's capture and automation interfaces.
- `src/gui_demo/` supplies a simulated backend to the shared GUI frontend, including disposable sample results.
- `firmware/` holds example sketches used as measurement workloads.
- `tests/` mirrors the backend and frontend areas, with a separate integration group for cross-package and installed-wheel checks.
- `docs/` contains measurement instructions, output formats, testbench validation and supporting material.
