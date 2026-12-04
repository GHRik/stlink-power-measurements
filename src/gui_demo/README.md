# GUI demo

Run with `stlink-gui --demo`.

The demo loads the same frontend as the hardware GUI. Run, Run Queue, progress, live-current display, wiring updates, and results use the same frontend functions. `backend/api.py` implements the desktop API with synthetic capture events and simulated device state; it never opens serial ports or switches hardware. `frontend/demo.js` supplies synthetic traces and seed results for the shared Results view.

Demo result files live in a temporary directory and are removed when the GUI closes.
