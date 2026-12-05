# Measurement methodology and calibration

[Quick Start](../README.md#quick-start) · [Output files](outputs.md) · [Plot interpretation](interpretation.md)

## Scope and test setup

The procedure below describes capture with STLINK-V3PWR. Record the DUT model, supply input, firmware, USB connections and other hardware conditions in the session notes; board-specific electrical limits and wiring come from that board's documentation.

| Component | Setup |
| --- | --- |
| Host | Python 3.10+; commands below use Windows PowerShell |
| Meter | STLINK-V3PWR, connected through its SMU COM port |
| DUT | Any supported target powered from STLINK OUT within the meter's limits |
| Supply and return | OUT to the documented DUT supply input; GND to DUT GND |

Board-specific wiring examples:

- **NodeMCU / ESP8266:** OUT to `3V3`, GND to `GND`.
- **Raspberry Pi Pico 2 W:** OUT to `VSYS`, GND to `GND`.

Do not treat these pin choices as interchangeable. Disconnect other power sources for a single-source measurement; if USB or another supply is intentionally connected, record it as part of the test condition.

## Capture settings

| Option | Default / purpose |
| --- | --- |
| `--name` | Required session label; date and time are appended to the result directory. |
| `--notes` | Optional description of DUT, firmware and wiring conditions. |
| `--repeats` | 10 independent captures. |
| `--seconds` | 100 seconds per capture. |
| `--hz` | 1000 samples per second. |
| `--trigger-delay-ms` | 0 ms; delay between target power-on and acquisition. |
| `--voltage` | 3.3 V; used for energy estimation and STLINK output configuration. |
| `--warmup-seconds` | 180 seconds with OUT enabled before the series; `0` skips the wait. |
| `--off-seconds` | 1 second with OUT off before each repeat. |
| `--controller` | Optional Python process run alongside a capture; see the [controller interface](../src/controllers/README.md). |

Keep voltage, sampling frequency, trigger delay, wiring and analysis range consistent across sessions being compared. Record any intentional differences in notes.

## Warm-up and calibration

The CLI warms the meter with OUT enabled, then performs calibration before each repeat. During warm-up the DUT is powered and runs its loaded firmware, but samples are not recorded. The configured trigger delay applies after target power-on when acquisition starts; use `0` when capturing the earliest available startup samples.

ST recommends leaving OUT enabled for several minutes before measurement to reduce meter-heating effects and automatic recalibration. The project's 180-second default is configurable; it is a procedure choice, not a manufacturer guarantee of thermal stability. See [ST UM3291, section 2.3, tables 26–27](https://www.st.com/resource/en/user_manual/um3291-getting-started-with-stlinkv3pwr-firmware-stmicroelectronics.pdf#page=11).

For each repeat, the script reads meter temperature, enables OUT for calibration preparation, requests calibration, checks the response and status, records fresh temperature, switches OUT off for `--off-seconds`, and starts acquisition. It records temperature again after capture. These are meter temperatures, not DUT temperatures.

On the tested STLINK firmware V4.J7.B3.P6, requesting calibration with OUT off returned `error calib`; this is an observed device-specific behavior. Calibration or stream resynchronization during acquisition invalidates the repeat because missing samples are not reconstructed. Raw data and metadata are retained for diagnosis.

## Reproducible comparisons

Use the same DUT and firmware when evaluating the measurement path. For comparisons between different firmware, keep the electrical setup and capture settings fixed, and state what changed. Analyze matching time ranges and include only valid repeats; inspect invalid-run metadata before drawing conclusions.
