<h2 align="right"><a href="LONG_README.md">FULL README</a></h2>

[![Cite this repository](https://img.shields.io/badge/Cite%20this%20repository-CITATION.cff-blue)](CITATION.cff)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24866989.svg)](https://doi.org/10.5281/zenodo.24866989)

# STLINK Power Measurements

A desktop app and CLI for measuring embedded-system power consumption with STLINK-V3PWR. Capture and compare current traces, or automate firmware uploads and repeated measurements.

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
