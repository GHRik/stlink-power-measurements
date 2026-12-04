# Desktop GUI and HIL

The GUI frontend and its Python bridge are in `standalone/`. Hardware-in-the-loop sequencing and device adapters are in `hil/`.

| Area | Contents |
| --- | --- |
| [Standalone GUI](standalone/frontend/README.md) | Desktop interface, browser demo, wiring layouts, live plots and results comparison |
| [HIL runner](hil/README.md) | Board profiles, upload configuration, relays, USB hubs and automated capture |
| [Measurement controllers](../controllers/README.md) | Optional scripts shared by Standalone, HIL and the CLI |
| [GUI demo](../gui_demo/README.md) | Synthetic backend shared by all GUI layouts |
| `standalone/backend/` | Desktop app lifecycle, UI bridge, capture, results gallery and comparison window |
| `hil/backend/` | Hub, relay and upload adapters shared by the GUI and HIL runner |

## Commands

```powershell
stlink-gui
stlink-gui --demo
stlink-hil --config src/gui/hil/config.local.jsonc
arduino-upload nodemcu COM22 path/to/sketch.ino
```

The GUI uses the shared measurement and analysis modules in [`../stlink/`](../stlink/). The CLI entry point is in [`../cli/`](../cli/).
