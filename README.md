<p align="center">
  <a href="LONG_README.md"><img src="docs/images/full-readme-button.svg" width="240" height="48" alt="Full README"></a>
</p>

[![Cite this repository](https://img.shields.io/badge/Cite%20this%20repository-CITATION.cff-blue)](CITATION.cff)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24866989.svg)](https://doi.org/10.5281/zenodo.24866989)

# STLINK Power Measurements

A desktop app and CLI for measuring embedded-system power consumption with STLINK-V3PWR. Capture and compare current traces, or automate firmware uploads and repeated measurements.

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

[![Desktop demo showing setup, live current, and generated reports](docs/images/gui-demo.gif)](docs/images/gui-demo.gif)

<p>
  <a href="docs/images/comparison-view.png"><img src="docs/images/comparison-view.png" width="48%" alt="Desktop window comparing current traces and per-repeat statistics"></a>
  <a href="docs/images/testbench_annotated_landscape_eng.png"><img src="docs/images/testbench_annotated_landscape_eng.png" width="48%" alt="Annotated STLINK-V3PWR measurement testbench"></a>
</p>

## Quick install

Requires Python 3.10+ and [pipx](LONG_README.md#quick-start). If the [latest release](https://github.com/GHRik/stlink-power-measurements/releases/latest) includes a wheel, download it and replace `WHEEL_FILE.whl` with its filename:

```text
pipx install "./WHEEL_FILE.whl[gui]"
```

If no wheel is available, install from GitHub with Git on your PATH:

```text
pipx install "stlink-power-measurements[gui] @ git+https://github.com/GHRik/stlink-power-measurements.git@master"
```

Try the CLI and the hardware-free desktop demo:

```text
stlink-measure --help
stlink-gui --demo
```

[Setup, updates, and uninstall](LONG_README.md#quick-start) ? [Examples](LONG_README.md#example-measurement-studies) ? [CI coverage](.github/workflows/README.md)
