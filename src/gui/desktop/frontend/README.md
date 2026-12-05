# Desktop GUI frontend

The HTML, CSS, and JavaScript frontend for `stlink-gui`. It is shared by the hardware app and `stlink-gui --demo`.

Run from the repository root:

```powershell
python -m pip install -e ".[gui]"
stlink-gui
stlink-gui --demo
```

Open `index.html` directly in a browser for a visual preview; desktop dialogs and hardware controls require the app launcher.

Run frontend tests with Node.js 20+:

```powershell
node tests/gui/desktop/frontend/run_frontend_tests.cjs
```

See the [GUI guide](../../README.md).