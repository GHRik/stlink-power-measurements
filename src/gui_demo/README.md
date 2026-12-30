# GUI demo

Run with `stlink-gui --demo`.

The demo loads the same frontend as the hardware GUI. Run, Run Queue, progress, live-current display, wiring updates, and results use the same frontend functions. `backend/api.py` implements the desktop API with synthetic capture events and simulated device state; it never opens serial ports or switches hardware. `src/gui/desktop/frontend/demo.js` supplies synthetic traces and seed results for the shared Results view; it sits next to `index.html` because the window can only load files from that directory. The gallery includes saved repository results and temporary synthetic demo captures; synthetic files are removed when the demo closes, while repository results stay untouched.

Demo result files live in a temporary directory and are removed when the GUI closes.
