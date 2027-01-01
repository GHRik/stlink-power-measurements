# Example measurement studies

The firmware examples show how to use the tool to investigate power behavior, not only how to operate the meter:

[![Cite NodeMCU dataset](https://img.shields.io/badge/Cite-NodeMCU%20dataset-blue)](https://doi.org/10.5281/zenodo.24862301)

- [NodeMCU idle scenarios](../firmware/nodemcu_nocode_cycles/README.md) compare an empty sketch with Wi-Fi, radio, and serial settings, forced Wi-Fi sleep, loop delay, and deep sleep. The recorded sessions report mean current, repeat-to-repeat variation, and estimated energy under the documented capture conditions. [Dataset DOI](https://doi.org/10.5281/zenodo.24862301).
- [NodeMCU LED and sleep cycles](../firmware/nodemcu_led_cycles/README.md) examine how LED activity and modem, light, or deep sleep affect a repeating workload. Current traces help distinguish active, sleep, and wake-up portions of the cycle; the README marks scenarios whose measurements are still ongoing. [Dataset DOI](https://doi.org/10.5281/zenodo.24862301).

These examples can be adapted to compare other boards, firmware, or measurement paths while keeping capture settings and wiring documented.

[![Example current traces](images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg)](images/deep_sleep_5s_flash_all_20261117_190910_277967_comparison_eng.svg)
