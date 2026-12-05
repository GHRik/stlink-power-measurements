# CLI commands

Run commands from the repository root in an activated virtual environment. Install the CLI with `python -m pip install -e .` if the commands are not available yet.

## HIL batch

Copy `src/cli/configuration/config.example.jsonc` to `src/cli/configuration/config.local.jsonc`, edit the device and port settings, then validate and run. `stlink-hil -h` shows this path, the setup sequence and output-directory option:

```powershell
stlink-hil --config src/cli/configuration/config.local.jsonc --dry-run
stlink-hil --config src/cli/configuration/config.local.jsonc
```

See the [HIL guide](../hil/README.md) for the configuration fields and sequence.

## Arduino upload

```powershell
arduino-upload nodemcu COM22 firmware/nodemcu_led_cycles/00_no_code.ino
```

This compiles and uploads using the selected profile from
[`board_profiles.json`](configuration/board_profiles.json). Install that profile's Arduino core
first. The uploader accepts an `.ino` path directly, stages it in a temporary Arduino CLI-compatible
directory and leaves the original files unchanged. Run `arduino-upload -h` to see current profiles,
FQBNs and examples.

## STLINK capture and analysis

### Find the STLINK port

```powershell
stlink-measure ports
```

Use the STLINK-V3PWR **SMU** port, not a board's debug UART.

### Capture a measurement

```powershell
stlink-measure capture `
  --port COM18 `
  --name pico2w_empty `
  --notes "Pico 2 W; empty sketch; OUT to VSYS" `
  --repeats 10 `
  --seconds 30 `
  --hz 1000
```

The defaults are 10 repeats, 100 seconds per repeat, 1000 Hz, 3.3 V output, 180 seconds of warm-up, and 1 second with OUT off between repeats. Override them as needed:

```powershell
stlink-measure capture --port COM18 --name pico2w_deep_sleep `
  --repeats 10 --seconds 30 --hz 1000 --voltage 3.3 `
  --warmup-seconds 0 --trigger-delay-ms 5
```

To run a script alongside each acquisition, add `--controller path\to\controller.py`. See the [controller documentation](../controllers/README.md).

Each run is saved under `results/<name>_<timestamp>/`. The command prints the exact output path when finished; use that path for analysis.

### Analyze saved data

Analysis reads saved CSVs and does not connect to the STLINK. Rebuild the reports for a session:

```powershell
stlink-measure analyze --root results/pico2w_empty_20261205_120000_123456
```

Analyze only a time window (the end is excluded):

```powershell
stlink-measure analyze --root results/pico2w_empty_20261205_120000_123456 `
  --from-s 5 --to-s 30
```

### Other commands

Generate clearly labeled synthetic example results without hardware:

```powershell
stlink-measure demo --out demo_results
```
