# Installation

Requires Python 3.10+. Use pipx to install the application and expose its commands on your PATH.

| Platform | Install pipx | Add its commands to PATH |
| --- | --- | --- |
| Windows | `py -m pip install --user pipx` | `py -m pipx ensurepath` |
| macOS | `brew install pipx` | `pipx ensurepath` |
| Ubuntu / Debian | `sudo apt install pipx` | `pipx ensurepath` |

For other Linux distributions, see the [pipx installation guide](https://pipx.pypa.io/stable/how-to/install-pipx.html). Open a new terminal after `ensurepath`.

Download the `.whl` from the [latest GitHub Release](https://github.com/GHRik/stlink-power-measurements/releases/latest) when it includes a wheel. In the download directory, replace `WHEEL_FILE.whl` with its actual filename:

```text
pipx install "./WHEEL_FILE.whl[gui]"
```

If the release has no wheel, or if you want the development version, install from GitHub with Git available on PATH:

```text
pipx install "stlink-power-measurements[gui] @ git+https://github.com/GHRik/stlink-power-measurements.git@master"
```

Use `[cli]` for CLI-only dependencies. To update a wheel installation, download the new wheel and repeat the install command with `pipx install --force`. For the GitHub installation, use `pipx upgrade stlink-power-measurements`. To uninstall, run `pipx uninstall stlink-power-measurements`.

On macOS, Homebrew's Python ships without Tk, which the comparison window needs. Install it once with `brew install python-tk` (the python.org installer already includes Tk). Firmware upload and USB hub switching call `arduino-cli` and `ykushcmd`; outside Windows, put them on `PATH` (or set `ARDUINO_CLI` for the Arduino CLI).

## Manual virtual environment

From the repository root, create and activate a virtual environment.

**Windows**

```powershell
py -m venv .venv
```

Activate it in **Command Prompt (CMD)**:

```cmd
.venv\Scripts\activate.bat
```

Or activate it in **PowerShell**:

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Then, on any platform, install either the CLI alone or the GUI (which includes the CLI):

```text
# CLI only
python -m pip install -e ".[cli]"

# GUI and CLI
python -m pip install -e ".[gui]"
```
