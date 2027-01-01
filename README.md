[![Cite this repository](https://img.shields.io/badge/Cite%20this%20repository-CITATION.cff-blue)](CITATION.cff)
[![Software Quality](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-quality.json)](https://github.com/GHRik/stlink-power-measurements/releases/latest)
[![Runtime Security](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-runtime.json)](https://github.com/GHRik/stlink-power-measurements/releases/latest)
[![Software Supply Chain Security](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-supply-chain.json)](https://github.com/GHRik/stlink-power-measurements/releases/latest)

# STLINK Power Measurements

A desktop app and CLI for measuring embedded-system power consumption with STLINK-V3PWR. Record current traces, compare results, and automate repeated measurements.

[![Desktop demo showing setup, live current, and generated reports](docs/images/gui-demo.gif)](docs/images/gui-demo.gif)

## Quick start

Requires Python 3.10+ and [pipx](docs/installation.md). If the [latest release](https://github.com/GHRik/stlink-power-measurements/releases/latest) includes a wheel, download it and replace `WHEEL_FILE.whl` with its filename:

```text
pipx install "./WHEEL_FILE.whl[gui]"
```

If no wheel is available, install from GitHub with Git on your PATH:

```text
pipx install "stlink-power-measurements[gui] @ git+https://github.com/GHRik/stlink-power-measurements.git@master"
```

Try the desktop or CLI demo with synthetic data. Both run without hardware.

```text
stlink-gui --demo
stlink-measure demo --out results/demo
```

[Platform setup, updating, and uninstalling](docs/installation.md)

## What you can do

- Capture repeated current measurements and save raw samples, plots, and statistics.
- Compare boards, firmware, or power paths by overlaying traces and inspecting repeat-level results.
- Run hardware-in-the-loop measurements with automated firmware uploads, USB hub switching, and relays.

[![Desktop comparison with overlaid current traces and per-repeat statistics](docs/images/comparison-view.png)](docs/images/comparison-view.png)

## Documentation

- [CLI commands](src/cli/README.md)
- [Desktop GUI](src/gui/README.md)
- [HIL wiring and configuration](src/hil/README.md)
- [Measurement examples](docs/measurement_examples.md)
- [Methodology](docs/methodology.md)
- [Testbench validation](docs/testbench_validation/README.md)
- [Output files](docs/outputs.md)
- [Interpreting plots](docs/interpretation.md)
- [Architecture](docs/ARCHITECTURE.md)

## CI status

<p align="center">
  <strong>Software Quality</strong><br>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fbackend-tests.json" alt="Backend Tests"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Ffrontend-tests.json" alt="Frontend Tests"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fos-integration.json" alt="OS Integration"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fcode-quality.json" alt="Code Quality"></a>
</p>

<p align="center">
  <strong>Runtime Security</strong><br>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Foffline.json" alt="Offline Runtime"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fno-hidden-process.json" alt="No Unexpected Processes"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fno-hanging-resources.json" alt="No Hanging Resources"></a>
</p>

<p align="center">
  <strong>Software Supply Chain Security</strong><br>
  <a href="https://github.com/GHRik/stlink-power-measurements/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Fsecurity.json" alt="CodeQL"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/releases/latest"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-provenance.json" alt="Release Provenance"></a>
  <a href="https://github.com/GHRik/stlink-power-measurements/releases/latest"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FGHRik%2Fstlink-power-measurements%2Fbadges%2Frelease-sbom.json" alt="Release SBOM"></a>
</p>

- [Workflow coverage and limits](.github/workflows/README.md)
- [Running tests locally](tests/README.md)

## Citation and license

[![Cite this repository](https://img.shields.io/badge/Cite%20this%20repository-CITATION.cff-blue)](CITATION.cff)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24866989.svg)](https://doi.org/10.5281/zenodo.24866989)

The project is distributed under the [MIT license](LICENSE.txt).
