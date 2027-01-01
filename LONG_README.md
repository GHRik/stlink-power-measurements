[![Cite this repository](https://img.shields.io/badge/Cite%20this%20repository-CITATION.cff-blue)](CITATION.cff)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24866989.svg)](https://doi.org/10.5281/zenodo.24866989)

# STLINK Power Measurements

**Software Quality**

[![Backend Tests](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fbackend-tests.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![Frontend Tests](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Ffrontend-tests.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![OS Integration](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fos-integration.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![Code Quality](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fcode-quality.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)

**Runtime Security**

[![Offline Runtime](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Foffline.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![No Unexpected Processes](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fno-hidden-process.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![No Hanging Resources](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fno-hanging-resources.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)

**Software Supply Chain Security**

[![CodeQL](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fsecurity.json)](https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster)
[![Release Provenance](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-provenance.json)](https://github.com/GHRik/stlink-power-measurements/releases/latest)
[![Release SBOM](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-sbom.json)](https://github.com/GHRik/stlink-power-measurements/releases/latest)

**An open-source framework for automated power measurement, analysis, and comparison of embedded systems.**

The Python framework uses STLINK-V3PWR to automate current capture, firmware upload, and relay- or hub-based HIL runs. It preserves raw samples and metadata, then produces plots and repeat-level statistics for analyzing and comparing boards, firmware, and power paths through the CLI or desktop GUI.

The CI checks verify software behavior without physical hardware. They cover offline CLI and headless demo scenarios, runtime cleanup, and unexpected subprocesses during selected CLI operations. CI badges identify the tested commit, and release badges identify the published release. See the [workflow coverage and limitations](.github/workflows/README.md) and [CI status manifest](https://github.com/GHRik/stlink-power-measurements/blob/badges/status.json).

[![Example current traces](docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg)](docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg)

**Contents:** [Capabilities](#what-the-repository-provides) · [Example studies](#example-measurement-studies) · [Quick start](#quick-start) · [GUI and comparison](#desktop-gui) · [Documentation](#documentation-and-validation) · [Citation](#citation-and-license)

## What the repository provides

- **Measurement CLI:** repeated STLINK captures, port discovery, saved-session analysis, and synthetic demo data.
- **Arduino uploader:** compile and upload `.ino` sketches using named board profiles.
- **HIL automation:** sequentially upload firmware, switch USB hubs and relays, and capture measurements across connected DUTs.
- **Desktop GUI:** configure StandAlone, One hub, One relay, and HIL layouts; run single tests or queues; monitor progress and current; browse and compare results.
- **Measurement controllers:** run a user-provided Python script alongside each capture.
- **Demo mode:** explore the shared GUI frontend and comparison workflow without connected hardware.

## Example measurement studies

The firmware examples show how to use the tool to investigate power behavior, not only how to operate the meter:

[![Cite NodeMCU dataset](https://img.shields.io/badge/Cite-NodeMCU%20dataset-blue)](https://doi.org/10.5281/zenodo.24862301)

- [NodeMCU idle scenarios](firmware/nodemcu_nocode_cycles/README.md) compare an empty sketch with Wi-Fi, radio, and serial settings, forced Wi-Fi sleep, loop delay, and deep sleep. The recorded sessions report mean current, repeat-to-repeat variation, and estimated energy under the documented capture conditions. [Dataset DOI](https://doi.org/10.5281/zenodo.24862301).
- [NodeMCU LED and sleep cycles](firmware/nodemcu_led_cycles/README.md) examine how LED activity and modem, light, or deep sleep affect a repeating workload. Current traces help distinguish active, sleep, and wake-up portions of the cycle; the README marks scenarios whose measurements are still ongoing. [Dataset DOI](https://doi.org/10.5281/zenodo.24862301).

These examples can be adapted to compare other boards, firmware, or measurement paths while keeping capture settings and wiring documented.

## Quick start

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

<details>
<summary>Manual virtual environment installation</summary>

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

</details>

### CLI

The installed commands cover measurement, firmware upload, and HIL orchestration:

| Command | Functions |
| --- | --- |
| `stlink-measure` | `ports` lists serial ports; `capture` records repeated measurements; `analyze` rebuilds reports from saved data; `demo` generates synthetic results. |
| `arduino-upload` | Compiles and uploads an `.ino` sketch using a named board profile. |
| `stlink-hil` | Validates and runs a configured multi-board upload, switching, and measurement sequence. |

```powershell
stlink-measure ports
stlink-measure capture --port COM18 --name pico2w_empty --notes "Pico 2 W; empty sketch" --repeats 10 --seconds 30 --hz 1000
stlink-measure analyze --root results/pico2w_empty_20261205_120000_123456
```

The commands are the same on every platform; only the serial port name differs. `COM18` is a Windows example. On macOS, pass the `/dev/cu.*` name printed by `stlink-measure ports`.

`stlink-measure capture` saves a timestamped session under `results/`; replace the example analysis path with the exact path printed after capture. Analysis can be repeated later without connecting to the meter. See [CLI commands and examples](src/cli/README.md).

For HIL, copy `src/cli/configuration/config.example.jsonc` to `src/cli/configuration/config.local.jsonc`, edit the device settings, then validate and run:

```powershell
stlink-hil --config src/cli/configuration/config.local.jsonc --dry-run
stlink-hil --config src/cli/configuration/config.local.jsonc
```

The [HIL guide](src/hil/README.md) contains the wiring diagram, configuration reference, and run sequence. For direct STLINK-to-DUT wiring, see [measurement methodology](docs/methodology.md).

### Desktop GUI

```powershell
stlink-gui
stlink-gui --demo
```

The demo uses synthetic data and does not switch hardware. The recording below shows the GUI layouts, live measurement view, and results comparison.

[![GUI demo: wiring, live current, and generated reports](docs/images/gui-demo.gif)](docs/images/gui-demo.gif)

### Compare measurement sessions

The comparison window overlays current traces from selected sessions and shows each repeat's mean current in a second plot. Large markers and error bars summarize the session mean and sample SD across repeats. This makes it easier to compare DUTs, firmware versions, or Reference and HIL paths, and to spot both systematic offsets and repeat-to-repeat variation.

Select sessions and individual repeats, adjust the analysis time range, and export the figures or selected samples for further analysis or reporting.

[![Measurement comparison: overlaid current traces and per-repeat means with sample SD](docs/images/comparison-view.png)](docs/images/comparison-view.png)

See the [GUI guide](src/gui/README.md).

## Documentation and validation

- [Measurement methodology and calibration](docs/methodology.md)
- [Output files](docs/outputs.md) · [Interpreting plots](docs/interpretation.md)
- [HIL wiring and configuration](src/hil/README.md) · [GUI guide](src/gui/README.md)
- [Testbench validation notes](docs/testbench_validation/README.md)
- [Software architecture](docs/ARCHITECTURE.md)

Run the test suite from the repository root with `python tests/test.py`. Frontend tests require Node.js 20 or newer; automated hardware access is mocked. See [tests/README.md](tests/README.md).

## Citation and license

Use the metadata in [`CITATION.cff`](CITATION.cff) when citing the software. Version 0.1.2 is archived on Zenodo: [10.5281/zenodo.24866989](https://doi.org/10.5281/zenodo.24866989). The project is distributed under the [MIT license](LICENSE.txt).
