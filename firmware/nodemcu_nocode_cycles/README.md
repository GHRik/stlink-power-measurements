# NodeMCU idle-current measurements

[![NodeMCU dataset DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24862301.svg)](https://doi.org/10.5281/zenodo.24862301)

## Common setup

| Board | Core / clock | Upload | Capture conditions |
| --- | --- | --- | --- |
| NodeMCU V3 · NodeMCU 1.0 (ESP-12E) | ESP8266 Core 3.1.2 · 80 MHz | Erase All Flash | 10 × 100 s · 3.3 V · 1000 Hz · startup included |

Scenarios are independent; no LED state or access-point connection is configured. Measurement commands are in the [quick start](../../README.md). Raw captures are archived on [Zenodo](https://doi.org/10.5281/zenodo.24862301); plots are in `docs/images`, with the latest raw session also tracked under `results/`.

## Scenario map

| Scenarios | What changes | Quick read |
| --- | --- | --- |
| [01–06](#01--empty) | Empty `loop()`; Wi-Fi, radio, and serial settings vary | Idle-current baselines and radio-off behavior |
| [07, 10](#07--five-second-delay-in-loop) | Five-second loop delay; default or modem-sleep radio mode | Periodic active/sleep workload |
| [08–09](#08--five-second-deep-sleep-from-setup) | Five-second deep sleep; radio disabled or default wake mode | Deep-sleep current and wake configuration |

| Scenario | Key API / Config | Mean Current [mA] | SD [mA] | Energy / 100s [J] |
| --- | --- | ---: | ---: | ---: |
| [01 — Empty](01_empty.ino) | `Empty setup() / loop()` | 73.776 | 0.404 | 24.346 |
| [02 — Wi-Fi off](02_wifi_off.ino) | `WiFi.mode(WIFI_OFF)` | 73.697 | 0.420 | 24.320 |
| [03 — Serial off](03_serial_off.ino) | `Serial.end(); Serial1.end()` | 73.702 | 0.376 | 24.322 |
| [04 — Wi-Fi and Serial off](04_wifi_and_serial_off.ino) | `WIFI_OFF + both UARTs off` | 73.938 | 0.425 | 24.400 |
| [05 — RF disabled](05_RF_disabled.ino) | `RF_MODE(RF_DISABLED)` | 73.758 | 0.346 | 24.340 |
| [06 — Wi-Fi forced sleep](06_WifiForceSleep.ino) | `WiFi.forceSleepBegin(); delay(1)` | 20.826 | 0.016 | 6.872 |
| [07 — Five-second delay in loop](07_delay_5s_in_loop.ino) | `delay(5000)` | 16.777 | 0.007 | 5.536 |
| [08 — Five-second deep sleep from setup](08_deep_sleep_5s_setup.ino) | `ESP.deepSleep(5e6, WAKE_RF_DISABLED)` | 2.842 | 0.005 | 0.938 |
| [09 — Five-second deep sleep with default RF wakeup](09_deep_sleep_5s_Radio_on.ino) | `ESP.deepSleep(5e6)` | 3.597 | 0.004 | 1.187 |
| [10 — Automatic modem sleep with a five-second delay](10_modem_sleep_5s.ino) | `WiFi.setSleepMode(WIFI_MODEM_SLEEP); delay(5000)` | 16.804 | 0.003 | 5.545 |

Mean current and energy are averages across captures. SD is the sample standard deviation of capture mean currents; energy is estimated per 100 s capture.

## 01 — Empty

[Sketch](01_empty.ino). Empty `setup()` and `loop()`. Arduino runtime remains active.

| Current traces | Summary statistics |
| --- | --- |
| [![Empty sketch current traces](../../docs/images/empty_code2_flash_all_20261117_181652_994327_comparison_eng.svg)](../../docs/images/empty_code2_flash_all_20261117_181652_994327_comparison_eng.svg) | [![Empty sketch summary statistics](../../docs/images/empty_code2_flash_all_20261117_181652_994327_statistics_eng.svg)](../../docs/images/empty_code2_flash_all_20261117_181652_994327_statistics_eng.svg) |


## 02 — Wi-Fi off

[Sketch](02_wifi_off.ino). Calls `WiFi.persistent(false)` and `WiFi.mode(WIFI_OFF)`.

| Current traces | Summary statistics |
| --- | --- |
| [![Current traces](../../docs/images/wifi_off_flash_all_20261117_154814_125539_comparison_eng.svg)](../../docs/images/wifi_off_flash_all_20261117_154814_125539_comparison_eng.svg) | [![Summary statistics](../../docs/images/wifi_off_flash_all_20261117_154814_125539_statistics_eng.svg)](../../docs/images/wifi_off_flash_all_20261117_154814_125539_statistics_eng.svg) |


## 03 — Serial off

[Sketch](03_serial_off.ino). Calls `Serial.end()` and `Serial1.end()`. Boot-ROM output precedes `setup()` and is unaffected.

| Current traces | Summary statistics |
| --- | --- |
| [![Current traces](../../docs/images/serial_off_flash_all_20261117_161237_936001_comparison_eng.svg)](../../docs/images/serial_off_flash_all_20261117_161237_936001_comparison_eng.svg) | [![Summary statistics](../../docs/images/serial_off_flash_all_20261117_161237_936001_statistics_eng.svg)](../../docs/images/serial_off_flash_all_20261117_161237_936001_statistics_eng.svg) |


## 04 — Wi-Fi and Serial off

[Sketch](04_wifi_and_serial_off.ino). Combines scenario 02 with `Serial.end()` and `Serial1.end()`.

| Current traces | Summary statistics |
| --- | --- |
| [![Current traces](../../docs/images/wifi_and_serial_off_flash_all_20261117_165458_850712_comparison_eng.svg)](../../docs/images/wifi_and_serial_off_flash_all_20261117_165458_850712_comparison_eng.svg) | [![Summary statistics](../../docs/images/wifi_and_serial_off_flash_all_20261117_165458_850712_statistics_eng.svg)](../../docs/images/wifi_and_serial_off_flash_all_20261117_165458_850712_statistics_eng.svg) |


## 05 — RF disabled

[Sketch](05_RF_disabled.ino). Selects `RF_MODE(RF_DISABLED)` before SDK RF initialization; `setup()` and `loop()` are empty.

| Current traces | Summary statistics |
| --- | --- |
| [![RF disabled current traces](../../docs/images/rf_disabled_flash_all_20261117_172443_712074_comparison_eng.svg)](../../docs/images/rf_disabled_flash_all_20261117_172443_712074_comparison_eng.svg) | [![RF disabled summary statistics](../../docs/images/rf_disabled_flash_all_20261117_172443_712074_statistics_eng.svg)](../../docs/images/rf_disabled_flash_all_20261117_172443_712074_statistics_eng.svg) |


## 06 — Wi-Fi forced sleep

[Sketch](06_WifiForceSleep.ino). Calls `WiFi.forceSleepBegin()` and `delay(1)` in `setup()`. CPU continues through an empty `loop()`.

| Current traces | Summary statistics |
| --- | --- |
| [![Wi-Fi forced sleep current traces](../../docs/images/wifi_forceSleep_flash_all_20261117_175245_740211_comparison_eng.svg)](../../docs/images/wifi_forceSleep_flash_all_20261117_175245_740211_comparison_eng.svg) | [![Wi-Fi forced sleep summary statistics](../../docs/images/wifi_forceSleep_flash_all_20261117_175245_740211_statistics_eng.svg)](../../docs/images/wifi_forceSleep_flash_all_20261117_175245_740211_statistics_eng.svg) |


## 07 — Five-second delay in loop

[Sketch](07_delay_5s_in_loop.ino). Empty `setup()`; `delay(5000)` on every loop iteration.

| Current traces | Summary statistics |
| --- | --- |
| [![Five-second delay current traces](../../docs/images/delay_loop_5s_flash_all_20261117_184108_287151_comparison_eng.svg)](../../docs/images/delay_loop_5s_flash_all_20261117_184108_287151_comparison_eng.svg) | [![Five-second delay summary statistics](../../docs/images/delay_loop_5s_flash_all_20261117_184108_287151_statistics_eng.svg)](../../docs/images/delay_loop_5s_flash_all_20261117_184108_287151_statistics_eng.svg) |


## 08 — Five-second deep sleep from setup

[Sketch](08_deep_sleep_5s_setup.ino). Calls `ESP.deepSleep(5e6, WAKE_RF_DISABLED)` in `setup()`: five-second sleep, restart with RF disabled, then sleep again. Timed wakeup requires **D0 / GPIO16 → RST**.

| Current traces | Summary statistics |
| --- | --- |
| [![Current traces](../../docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg)](../../docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg) | [![Summary statistics](../../docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_statistics_eng.svg)](../../docs/images/deep_sleep_5s_flash_all_20261117_190910_277967_statistics_eng.svg) |


## 09 — Five-second deep sleep with default RF wakeup

[Sketch](09_deep_sleep_5s_Radio_on.ino). Same cycle as 08, using `ESP.deepSleep(5e6)` with `RF_DEFAULT`. RF initialization on wakeup follows SDK configuration; radio remains off during deep sleep. Timed wakeup requires **D0 / GPIO16 → RST**.

| Current traces | Summary statistics |
| --- | --- |
| [![Current traces](../../docs/images/wifi_deep_sleep_5s_flash_all_20261117_193250_090805_comparison_eng.svg)](../../docs/images/wifi_deep_sleep_5s_flash_all_20261117_193250_090805_comparison_eng.svg) | [![Summary statistics](../../docs/images/wifi_deep_sleep_5s_flash_all_20261117_193250_090805_statistics_eng.svg)](../../docs/images/wifi_deep_sleep_5s_flash_all_20261117_193250_090805_statistics_eng.svg) |


## 10 — Automatic modem sleep with a five-second delay

[Sketch](10_modem_sleep_5s.ino). Calls `WiFi.setSleepMode(WIFI_MODEM_SLEEP)` in `setup()` and `delay(5000)` in `loop()`. No access-point connection; five seconds is the loop delay, not a fixed radio-sleep interval.

| Current traces | Summary statistics |
| --- | --- |
| [![Automatic modem sleep current traces](../../docs/images/wifi_modem_sleep_5s_flash_all_20261117_200057_785780_comparison_eng.svg)](../../docs/images/wifi_modem_sleep_5s_flash_all_20261117_200057_785780_comparison_eng.svg) | [![Automatic modem sleep summary statistics](../../docs/images/wifi_modem_sleep_5s_flash_all_20261117_200057_785780_statistics_eng.svg)](../../docs/images/wifi_modem_sleep_5s_flash_all_20261117_200057_785780_statistics_eng.svg) |


## Lab notes

- Baseline: scenario 01 uses an empty sketch; the initialized baseline is documented separately in [NodeMCU measurements](../nodemcu_led_cycles/README.md#00--no-code).
- Rejected baseline `empty_code_flash_all_20261115_205305_543823` is retained locally; it is not included in the repository dataset.
- Use a distinct `--name` per sketch. Record sketch, board, Core version, clock, flash-erasure setting and wiring in `--notes`; keep other conditions fixed.

## References

- [RF mode definitions and default deepSleep argument](https://github.com/esp8266/Arduino/blob/3.1.2/cores/esp8266/Esp.h#L44); [pre-initialization hook](https://github.com/esp8266/Arduino/blob/3.1.2/cores/esp8266/core_esp8266_phy.cpp).
- [Automatic modem sleep and DTIM](https://arduino-esp8266.readthedocs.io/en/3.1.2/esp8266wifi/generic-class.html#wi-fi-power-management-dtim).
