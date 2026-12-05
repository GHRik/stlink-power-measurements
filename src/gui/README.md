# GUI architecture

The desktop application combines shared frontend layouts with a Python bridge. The demo uses the same frontend and a simulated backend.

| Area | Responsibility | Documentation |
| --- | --- | --- |
| `desktop/` | Desktop window, frontend, bridge, capture and result comparison | [Frontend guide](desktop/frontend/README.md) |
| `../hil/` | HIL configuration and measurement sequence | [HIL guide](../hil/README.md) |
| `../hardware/` | Reusable hub, relay and Arduino upload drivers | Source modules |
| `../gui_demo/` | Simulated backend for `stlink-gui --demo` | [Demo guide](../gui_demo/README.md) |
| `../controllers/` | Optional scripts run during capture | [Controller guide](../controllers/README.md) |

## Commands

```powershell
stlink-gui
stlink-gui --demo
stlink-hil --config src/cli/configuration/config.local.jsonc
arduino-upload nodemcu COM22 path/to/sketch.ino
```

All CLI entry points are documented in [src/cli](../cli/README.md). GUI code calls those command interfaces for capture, upload and HIL execution.
