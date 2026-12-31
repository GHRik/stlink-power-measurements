# Testbench validation

[![Dataset DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24862355.svg)](https://doi.org/10.5281/zenodo.24862355) (restricted)

Raspberry Pi Pico 2 W current measurements compare direct STLINK connection (Reference) with the relay-based HIL path. Each investigation follows the same format: question, test, conclusion, and action.

## Summary

- **Scope:** Direct STLINK Reference vs. relay-based HIL measurements on Raspberry Pi Pico 2 W.
- **Setup effects:** A–B–A and USB checks showed that DUT position and a connected USB hub can affect readings. The corrected supply connection is OUT → VSYS; DUT USB is disconnected during capture.
- **Empty sketch:** HIL measured 2.0105 mA (9.68%) above Reference. The 150 Ω resistor comparison stayed within 0.51%, suggesting the offset depends on the Pico or its interaction with the setup.
- **Startup peaks:** At 20 kHz, the STLINK API reported a 607 mA maximum for both Reference and HIL. Lower sampling rates missed the brief peak.
- **DeepSleep:** The LED and sleep-entry sequence raise the full 10 s mean above 6 mA; steady-state current settles near 0.7 mA.
- **GUM:** DUT1 budgets combine repeat scatter with typical STLINK accuracy figures. They are indicative, not guaranteed uncertainty limits.

## Contents

- [Test conditions](#test-conditions)
- [Testbench revisions](#testbench-revisions)
- [Does DUT position affect the reading?](#does-dut-position-affect-the-reading)
- [Does a connected DUT USB hub affect the reading?](#does-a-connected-dut-usb-hub-affect-the-reading)
- [Why did the earlier HIL traces look smoother?](#why-did-the-earlier-hil-traces-look-smoother)
- [What differences remain with the correct VSYS connection?](#what-differences-remain-with-the-correct-vsys-connection)
  - [How does HIL compare in deep sleep?](#how-does-hil-compare-in-deep-sleep)
    - [3V3EN captures by analysis window](#3v3en-captures-by-analysis-window)
      - [DUT1/relay3 GUM estimate](#dut1relay3-gum-estimate)
  - [GUM budget for DeepSleep DUT1](#gum-budget-for-deepsleep-dut1)
  - [GUM budget for Empty DUT1](#gum-budget-for-empty-dut1)
  - [GUM comparison across three setups](#gum-comparison-across-three-setups)
  - [Why did the sampled startup peaks differ?](#why-did-the-sampled-startup-peaks-differ)
  - [Does a resistive load show the HIL offset?](#does-a-resistive-load-show-the-hil-offset)
  - [Does the Numato USB connection explain the offset?](#does-the-numato-usb-connection-explain-the-offset)
  - [Does a higher HIL setpoint explain the offset?](#does-a-higher-hil-setpoint-explain-the-offset)
- [Questions](#questions)
- [Data and reproduction](#data-and-reproduction)

## Test conditions

- DUT: Raspberry Pi Pico 2 W running the same empty sketch.
- Reference: STLINK OUT and GND connected directly to the DUT.
- HIL: STLINK OUT and GND routed through the selected relay.
- Correct Pico supply connection: OUT → VSYS, GND → GND. Do not use the Pico's 3V3 output as a supply input.

## Testbench revisions

### Step 1 — initial layout

[![Initial HIL testbench layout](../images/testbench_annotated_landscape_eng.png)](../images/testbench_annotated_landscape_eng.png)

### Step 2 — enclosed setup

[![HIL testbench in its enclosure](../images/testbench_dc20_enclosure_before_changes.jpg)](../images/testbench_dc20_enclosure_before_changes.jpg)

### Step 3 — revised setup in a hermetic case

[![Revised HIL testbench in a hermetic case](../images/testbench_034_hermetic_case_after_changes.jpg)](../images/testbench_034_hermetic_case_after_changes.jpg)

Changes from Step 2 to Step 3:

- Removed the breadboards.
- Replaced brass standoffs with nylon standoffs.
- Twisted the wires between STLINK and Numato.
- Added a common ground for all three DUTs.
- On DUT1 relay 3, bridged NO1 to NO2 and C1 to C2.
- Replaced the leads with Digi mini-grabbers.
- Disconnect the USB hub from the PC during measurements.

## Does DUT position affect the reading?

**Question:** Does moving a board between testbench positions change its measured current?

**Test:** DUT1 was measured at position A, moved to B, then returned to A. DUT2 was also measured in its own position and at DUT1's position. STLINK was connected directly; Numato was not in the current path. The board and leads were moved together. These historical runs used OUT → 3V3, not the corrected VSYS connection.

**Conclusion:** Yes, position-associated differences appeared in these runs. DUT1's mean fell by 3.37% at B and returned to within 0.67% of A1 at A2. DUT2's mean increased by 2.09% at DUT1's position. Because the leads moved too, this does not isolate the board position as the cause.

**Action:** Breadboards were removed and the mounting and wiring were revised. Keep DUT and leads fixed in future comparisons; repeat this A–B–A test with OUT → VSYS before assigning the effect to position alone.

| Board | Stage | Position | Mean ± SD [mA] | Change vs own reference | Startup peak [mA] |
|---|---|---|---:|---:|---:|
| DUT1 | A1 | DUT1 | 19.9270 ± 0.1449 | — | 180.99 |
| DUT1 | B | DUT2 | 19.2561 ± 0.0343 | −3.37% | 81.33 |
| DUT1 | A2 | DUT1 | 19.7935 ± 0.1121 | −0.67% | 165.13 |
| DUT2 | Reference | DUT2 | 19.3081 ± 0.0888 | — | 81.85 |
| DUT2 | Moved | DUT1 | 19.7110 ± 0.2085 | +2.09% | 172.14 |

All sessions contain 30 repeats. [DUT2 repeat statistics](data/dut2_on_dut1_repeats.csv)

<details>
<summary><h3>📊 DUT1 position A → B → A · Click to expand</h3></summary>

[![DUT1 direct connection: position A to B to A](../images/dut1_aba.png)](../images/dut1_aba.svg)

[Statistics](dut1_aba_summary.csv) · [Repeats](data/dut1_aba_repeats.csv) · [Plot data](data/dut1_aba_traces.csv) · [Source manifest](data/dut1_aba_sources.json)

</details>

## Does a connected DUT USB hub affect the reading?

**Question:** Does the USB connection change current even when the hub's downstream port is switched OFF?

**Test:** DUT1 was measured in A–B–A order: hub disconnected, hub connected with its port OFF, then hub disconnected again. The HIL result with the hub connected is included for comparison. Breadboards were removed; these runs used the historical OUT → 3V3 wiring.

**Conclusion:** Yes. Connecting the hub lowered the Reference mean from 19.7751/19.8828 mA to 19.3410 mA. The HIL mean with the hub connected was 19.3937 mA, within 0.27% of the connected-hub Reference. The electrical mechanism is not isolated by this test.

**Action:** After firmware upload, disconnect the DUT USB hub from the PC before capture. The HIL GUI displays a confirmation prompt; keep STLINK and the relay controller connected.

| Session | DUT USB | Mean ± SD [mA] | Startup peak [mA] |
|---|---|---:|---:|
| A1 — Reference | Disconnected | 19.7751 ± 0.1815 | 82.20 |
| B — Reference | Hub connected, port OFF | 19.3410 ± 0.0351 | 79.17 |
| A2 — Reference | Disconnected again | 19.8828 ± 0.1235 | 80.48 |
| HIL | Hub connected, port OFF | 19.3937 ± 0.0312 | 101.81 |

<details>
<summary><h3>📊 DUT1 USB connection A → B → A · Click to expand</h3></summary>

[![USB connection: repeat means and sample SD](../images/dut1_usb_aba_statistics.png)](../images/dut1_usb_aba_statistics.svg)

[![USB connection: current traces and startup](../images/dut1_usb_aba.png)](../images/dut1_usb_aba.svg)

[Statistics](dut1_usb_aba_summary.csv) · [Repeats](data/dut1_usb_aba_repeats.csv) · [Plot data](data/dut1_usb_aba_traces.csv) · [Source sessions and hashes](data/dut1_usb_aba_sources.json)

</details>

## Why did the earlier HIL traces look smoother?

**Question:** Was the lower variation in HIL caused by the relay path?

**Test:** The earlier Pico 2 W Reference/HIL sessions used STLINK OUT on the 3V3 regulator output. DUT1 was then remeasured with OUT connected to VSYS, the board's supply input.

**Conclusion:** The earlier smoothness came from comparing measurements made with the incorrect 3V3 supply connection. With corrected VSYS wiring, the DUT1 between-repeat SDs are similar: 0.0310 mA for Reference and 0.0374 mA for HIL. HIL still has a higher mean and a larger sampled startup peak.

**Action:** For Pico 2 W, connect OUT → VSYS and GND → GND. Keep the 3V3-fed results as historical data; do not combine them with VSYS results.

| DUT | Reference mean ± SD [mA] | HIL mean ± SD [mA] | HIL − Reference [mA] | Difference |
|---|---:|---:|---:|---:|
| DUT1, OUT → 3V3 | 19.9270 ± 0.1449 | 19.4006 ± 0.0215 | −0.5264 | −2.64% |
| DUT2, OUT → 3V3 | 19.3081 ± 0.0888 | 19.3635 ± 0.0317 | +0.0554 | +0.29% |
| DUT3, OUT → 3V3 | 19.4549 ± 0.0409 | 19.2994 ± 0.0250 | −0.1555 | −0.80% |

| DUT | Reference startup max [mA] | HIL startup max [mA] |
|---|---:|---:|
| DUT1 | 180.99 | 163.57 |
| DUT2 | 81.85 | 97.65 |
| DUT3 | 181.43 | 114.30 |

Startup values are the mean of repeat maxima from 0–0.2 s, sampled at 1 kHz; they are not guaranteed instantaneous peaks. Means use the full 30 s. SD is the sample SD of 30 repeat means.

<details>
<summary><h3>📊 Earlier 3V3-fed DUT1, DUT2 and DUT3 Reference/HIL traces · Click to expand</h3></summary>

[![DUT1: overlaid current traces, startup and centered traces](../images/dut1_reference_vs_hil.png)](../images/dut1_reference_vs_hil.svg)

[![DUT2: overlaid current traces, startup and centered traces](../images/dut2_reference_vs_hil.png)](../images/dut2_reference_vs_hil.svg)

[![DUT3: overlaid current traces, startup and centered traces](../images/dut3_reference_vs_hil.png)](../images/dut3_reference_vs_hil.svg)

</details>

## What differences remain with the correct VSYS connection?

**Question:** After correcting the supply pin and disconnecting DUT USB, how closely do HIL and direct Reference agree?

**Test:** DUT1 was measured directly and through HIL at 3.3 V, using 30 repeats of 30 s at 1 kHz. A separate 10 kHz series was collected to resolve startup behavior. HIL leads were also twisted; an unloaded path was checked directly and through Numato.

**Conclusion:** At 1 kHz, HIL mean current is 2.0105 mA (9.68%) above Reference, while between-repeat SD is similar. At 10 kHz, the mean offset is 1.7819 mA (8.46%); the largest sampled startup values were 513.3 mA for Reference and 607.3 mA for HIL. Twisting the leads changed the HIL mean by only −0.0418 mA. The unloaded path measured near zero; that does not characterize a loaded path.

**Action:** The 150 Ω, 0.25 W resistor comparison is complete; see the section below. The remaining offset is specific to the Pico test and needs a DUT-side investigation.

### Corrected VSYS measurements

| Setup | Mean current ± SD [mA] | Mean energy [J] | Mean startup max, 0–0.2 s [mA] |
|---|---:|---:|---:|
| Reference, OUT → VSYS | 20.7655 ± 0.0310 | 2.0558 | 103.72 |
| HIL, OUT → VSYS | 22.7760 ± 0.0374 | 2.2548 | 184.53 |

### How does HIL compare in deep sleep?

Same deep-sleep firmware, 3.3 V, 1 kHz, 10 repeats of 10 s. The direct Reference is DUT1; HIL was measured on DUT1–3.

The sketch keeps the built-in LED on for the first second; current is about 31–32 mA during that interval. The sleep-entry sequence then remains near 37–39 mA until roughly 1.6 s, before settling to about 0.7 mA by 2 s. The table reports the mean over the full 10 s, so it includes LED operation and sleep entry; the deep-sleep steady-state current is about 0.7 mA.

| Setup | Mean current ± SD [mA] | Δ vs DUT1 Reference [mA] | Difference |
|---|---:|---:|---:|
| Reference, DUT1 | 6.0858 ± 0.0013 | — | — |
| HIL, DUT1 | 6.3646 ± 0.0011 | +0.2787 | +4.58% |
| HIL, DUT2 | 6.5019 ± 0.0030 | +0.4160 | +6.84%* |
| HIL, DUT3 | 6.5087 ± 0.0032 | +0.4229 | +6.95%* |

*DUT2 and DUT3 are compared with DUT1's Reference, not with board-matched Reference runs. The like-for-like DUT1 comparison is +4.58%. Firmware: [deepSleep.ino](../../firmware/raspberryPico2W/deepSleep.ino).

#### 3V3EN captures by analysis window

Separate wiring configuration from the VSYS GUM tests above: STLINK OUT feeds the Pico 3V3 rail, with 3V3_EN tied to GND. Paired sessions: DUT1 Reference/HIL relay 3, DUT2 Reference/HIL relay 2, DUT3 Reference/HIL relay 1. Each session has 10 repeats at 3.3 V and 1 kHz. Values show the HIL mean-current difference relative to Reference. Window start is included; window end is excluded.

For this 3V3EN deep-sleep test, **DUT1 through HIL relay 3 is the working Reference/HIL benchmark path**. Its measured difference is small in the full capture and 2–30 s window; later-window results are listed separately below.

| Window | DUT1 HIL vs Reference | DUT2 HIL vs Reference | DUT3 HIL vs Reference |
|---|---:|---:|---:|
| 0–30 s | −0.08% (−1.96 µA) | +8.06% (+187.66 µA) | −1.21% (−27.46 µA) |
| 2–30 s | +0.07% (+0.46 µA) | +23.24% (+167.44 µA) | −2.61% (−15.04 µA) |
| 5–30 s | +2.41% (+14.40 µA) | +27.16% (+183.25 µA) | +4.64% (+23.51 µA) |
| 10–30 s | +4.27% (+24.79 µA) | +33.07% (+212.13 µA) | +5.08% (+24.60 µA) |
| 20–30 s | +4.93% (+28.57 µA) | +30.78% (+194.57 µA) | +3.51% (+16.93 µA) |

##### DUT1/relay3 GUM estimate

Measurand: `ΔI = I_HIL − I_Reference` for DUT1 through relay 3, using the full 0–30 s capture. The measured result is **−0.001956 mA (−1.96 µA; −0.08%)**, based on 10 repeats per path.

| Component | Calculation | Standard uncertainty [mA] |
|---|---|---:|
| A — repeatability | `sqrt((SD_HIL² + SD_Reference²) / 10)` | 0.004015 |
| B — STLINK accuracy | Range 4; `±(0.3% of reading + 200 µA)`; rectangular, independent between sessions | 0.169058 |
| Combined, `u_c` | `sqrt(u_A² + u_B²)` | **0.169106** |
| Expanded, `U` | `2 × u_c` (`k = 2`) | **0.338211** |

Under these assumptions: **`ΔI = (−0.002 ± 0.338) mA`, `k = 2`**. The interval includes zero. The startup samples exceed 60 mA, so this full-capture estimate uses the Range 4 typical accuracy from [UM3097 Table 13](https://www.st.com/resource/en/user_manual/um3097-source-measurement-unit-smu-and-debuggerprogrammer-for-stm32-microcontrollers-stmicroelectronics.pdf). The STLINK selects ranges automatically. The correlation of Type B errors between acquisitions was not measured; this estimate assumes `ρ = 0`. ST describes these figures as typical, not guaranteed.

For comparison, the 20–30 s steady-state window gives `ΔI = +0.028573 mA (+28.57 µA; +4.93%)`. Both means are below 4 mA, so that window uses Range 3 accuracy; its expanded uncertainty remains **`U = 0.054127 mA`** (`k = 2`).

The 0–30 s means include power-on, LED activity, and sleep entry. Late sample excursions are most visible on DUT2 in both paths (up to 1.61 mA Reference and 1.70 mA HIL after 5 s; the other sessions peak around 1.0–1.12 mA). These captures do not identify USB noise as the cause; USB state was not isolated from DUT behavior or other path effects.

#### GUM budget for DeepSleep DUT1

**Result:** `ΔI = I_HIL − I_Reference`, using `HIL_DeepSleep_20261203_145024_DUT1` and `REF_DeepSleep_DUT1_20261203_140241_574556` (3.3 V, 1 kHz, 10 × 10 s).

Type A describes the scatter across repeats. Type B uses the STLINK accuracy from its manual.

| Component | Calculation | Standard uncertainty [mA] |
|---|---|---:|
| A — repeatability | `sqrt((SD_HIL² + SD_Reference²) / 10)` | 0.000534 |
| B — STLINK accuracy | Range 3; rectangular limits, independent between series | 0.049912 |
| Combined, `u_c` | `sqrt(u_A² + u_B²)` | **0.049915** |
| Expanded, `U` | `2 × u_c` (`k = 2`) | **0.099831** |

The measured difference is **+0.278735 mA**; with the assumptions above: **`ΔI = (0.279 ± 0.100) mA`, `k = 2`**. For Type A, SD is calculated from the 10 repeat means in each session, not from individual samples. [ST's UM3097, Table 13](https://www.st.com/resource/en/user_manual/um3097-source-measurement-unit-smu-and-debuggerprogrammer-for-stm32-microcontrollers-stmicroelectronics.pdf) gives typical Range 3 accuracy as `±(0.5% of reading + 30 µA)`. The calculation treats these limits as rectangular and independent between sessions (`ρ = 0`). ST describes the figures as typical, not guaranteed; this is an estimate, not a guaranteed uncertainty interval.

#### GUM budget for Empty DUT1

**Result:** `ΔI = I_HIL − I_Reference`. These sessions use the empty firmware, OUT → VSYS, DUT USB disconnected, 3.3 V, 5 kHz and 30 × 10 s:
`HIL_DUT1_relay3_20261203_100438_556427` and `REF_DUT1_20261203_094606_366512`.

Type A describes the scatter across repeats. Type B uses the STLINK accuracy from its manual.

| Component | Calculation | Standard uncertainty [mA] |
|---|---|---:|
| A — repeatability | `sqrt((SD_HIL² + SD_Reference²) / 30)` | 0.017304 |
| B — STLINK accuracy | Range 4; rectangular limits, independent between series | 0.216643 |
| Combined, `u_c` | `sqrt(u_A² + u_B²)` | **0.217333** |
| Expanded, `U` | `2 × u_c` (`k = 2`) | **0.434667** |

The measured difference is **+1.573611 mA (+7.50%)**; with the assumptions above: **`ΔI = (1.574 ± 0.435) mA`, `k = 2`**. For Type A, SD is calculated from the 30 repeat means in each session, not from individual samples. ST's UM3097, Table 13, gives typical Range 4 accuracy as `±(0.3% of reading + 200 µA)`. The calculation treats these limits as rectangular and independent between sessions (`ρ = 0`). ST describes the figures as typical, not guaranteed; this is an estimate, not a guaranteed uncertainty interval.

### GUM comparison across three setups

These are separate GUM budgets for different power paths and analysis windows, shown side by side for comparison. They are not pooled into one uncertainty budget.

| Configuration | DUT1 window | `ΔI = HIL − Reference`, `k = 2` | Zero inside interval? |
|---|---|---:|:---:|
| [Empty, OUT → VSYS](#gum-budget-for-empty-dut1) | Full 30 s; 5 kHz | +1.574 ± 0.435 mA (+7.50%) | No |
| [DeepSleep, OUT → VSYS](#gum-budget-for-deepsleep-dut1) | Full 10 s; 1 kHz | +0.279 ± 0.100 mA (+4.58%) | No |
| [DeepSleep, OUT → 3V3; 3V3_EN → GND](#dut1relay3-gum-estimate) | Full 30 s; 1 kHz | −0.002 ± 0.338 mA (−0.08%) | Yes |

#### Startup at 1 kHz and 10 kHz

At 1 kHz, samples are 1 ms apart; at 10 kHz, they are 0.1 ms apart. The higher rate captures brief startup peaks that the 1 kHz series misses. Across 30 repeats, the largest sample in the first 20 ms was **513.3 mA Reference** and **607.3 mA HIL** at 10 kHz, versus **105.8 mA** and **188.2 mA** at 1 kHz. These are sampled maxima, not continuous-time peak values.

[![DUT1 startup at 1 kHz and 10 kHz, Reference and HIL](../images/dut1_vsys_startup_sampling.png)](../images/dut1_vsys_startup_sampling.svg)

The shaded area shows the minimum-to-maximum sample range across 30 repeats at each timestamp. The plot is limited to the first 20 ms to make the acquisition-start transient readable.

### Why did the sampled startup peaks differ?

**Question:** Was the lower Reference peak at 10 kHz a real difference from HIL?

**Test:** DUT1 was captured at 20 kHz for five 3 s repeats per path. This halves the sample interval from 100 µs at 10 kHz to 50 µs. The STLINK acquisition summary was saved for each repeat.

| Sampling rate | Reference maximum | HIL maximum | Repeats and duration |
|---|---:|---:|---|
| 10 kHz, saved samples | 513.3 mA | 607.3 mA | 30 × 30 s |
| 20 kHz, saved samples | 607.2–607.3 mA | 607.2 mA | 5 × 3 s |
| 20 kHz, STLINK API summary | 607.0 mA in all repeats | 607.0 mA in all repeats | 5 × 3 s |

**Conclusion:** The apparent peak-height gap at 10 kHz is consistent with undersampling a brief transient. At 20 kHz, both paths reach the same API-reported maximum and nearly identical sampled maxima. The first samples still have different shapes; these captures do not independently timestamp the DUT's voltage edge, so the remaining timing difference is unresolved.

**Action:** Use at least 20 kHz when comparing these startup peaks. Treat the 10 kHz maxima as sampled values that may miss the narrowest part of the transient.

The 20 kHz follow-up sessions were `HIL_20k_CheckPeak_DUT1_relay3_20261203_105746_036138` and `REF_20k_CheckPeak_DUT1_20261203_105247_921189`.

<details>
<summary><h3>📊 Corrected VSYS Reference vs HIL · Click to expand</h3></summary>

[![DUT1 VSYS current traces, startup and centered traces](../images/dut1_vsys.png)](../images/dut1_vsys.svg)

[![DUT1 VSYS repeat means and sample SD](../images/dut1_vsys_statistics.png)](../images/dut1_vsys_statistics.svg)

[Repeat statistics](data/dut1_vsys_repeats.csv) · [Plot data](data/dut1_vsys_traces.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

### Does a resistive load show the HIL offset?

**Question:** Does the HIL current path add the roughly 2 mA seen with the Pico 2 W?

**Test:** A 150 Ω, 0.25 W resistor replaced the DUT. Reference was measured directly; HIL used each of the three Numato relay channels. All captures used 3.3 V, 10 kHz and 10 repeats of 3 s.

| Setup | Mean current ± between-repeat SD [mA] | Delta vs Reference | Mean sampled max [mA] | Mean STLINK API max [mA] |
|---|---:|---:|---:|---:|
| Reference | 22.3344 ± 0.0222 | — | 22.506 | 22.47 |
| HIL, relay 1 | 22.4482 ± 0.0335 | +0.51% | 22.602 | 22.52 |
| HIL, relay 2 | 22.2886 ± 0.0203 | −0.21% | 22.454 | 22.41 |
| HIL, relay 3 | 22.2919 ± 0.0223 | −0.19% | 22.454 | 22.41 |

**Conclusion:** With this steady resistive load, HIL agrees with direct Reference within 0.51%; relay 2 and 3 are within 0.21%. The test does not show the roughly 2 mA increase seen with the Pico. This points toward the Pico's load or its interaction with the supply and measurement wiring, rather than a fixed offset in the relay path. It does not by itself prove a fault in the microcontroller.

**Action:** Treat the resistor as a path control. Focus the remaining investigation on Pico-specific power and load behavior.

Data: [summary CSV](data/150ohm_resistor_summary.csv) · [source sessions and summary hashes](data/150ohm_resistor_sources.json).

### 10 kHz follow-up and additional checks

| Check | Result |
|---|---|
| DUT1, 3.3 V, 10 kHz, 30 × 30 s | Reference **21.0668 ± 0.0408 mA**; HIL **22.8487 ± 0.0293 mA**. Largest sampled startup value: **513.3 vs 607.3 mA**. |
| HIL after twisting leads | **22.8068 ± 0.0299 mA**; mean change **−0.0418 mA**. Largest sampled value remained **607.3 mA**. |
| Empty output, no DUT, 5 × 10 s | Direct **0.035 µA**; via Numato **0.097 µA** — both near zero. |
| Manual path-resistance reading | **0.4 Ω**; at 22 mA this implies about **8.8 mV** (`V = I × R`), not measured under load. |

### Does the Numato USB connection explain the offset?

**Question:** Is the Numato USB connection or relay state responsible for the higher HIL mean?

**Test:** DUT1 current was routed through relay 3's NC contact with the Numato USB cable disconnected. The unpowered relay remained physically closed.

**Conclusion:** The mean stayed close to the usual HIL result. Using NC and removing the Numato USB connection did not remove the offset.

**Action:** Treat this as evidence against the Numato USB connection being the sole cause; the remaining measurement-path offset is unresolved.

### Does a higher HIL setpoint explain the offset?

**Question:** Does increasing the HIL output setpoint bring its current reading closer to Reference?

**Test:** HIL was measured at 3.3 V, 3.4 V and 3.5 V. Reference is available only at 3.3 V.

**Conclusion:** Yes, mean current moved closer to the 3.3 V Reference. This may reflect the Pico's onboard regulator drawing less input current at higher VSYS; it does not prove lead resistance is the cause. Estimated output power remained 7.8–9.7% above the 3.3 V Reference.

**Action:** Treat 3.4 V and 3.5 V as diagnostics, not like-for-like 3.3 V comparisons. Verify the loaded voltage at the DUT before changing the measurement wiring.

| Setup | OUT setpoint [V] | Mean current ± SD [mA] | STLINK-estimated output power [mW] | Delta vs 3.3 V Reference [mA] |
|---|---:|---:|---:|---:|
| Reference, VSYS | 3.3 | 20.7655 ± 0.0310 | 68.53 | — |
| HIL, VSYS | 3.3 | 22.7760 ± 0.0374 | 75.16 | +2.0105 |
| HIL, VSYS | 3.4 | 21.7309 ± 0.0256 | 73.89 | +0.9655 |
| HIL, VSYS | 3.5 | 21.3154 ± 0.0300 | 74.60 | +0.5500 |

<details>
<summary><h3>📊 DUT1 VSYS setpoint sweep · Click to expand</h3></summary>

[![DUT1 VSYS HIL voltage setpoint sweep compared with the 3.3 V Reference](../images/dut1_vsys_voltage_sweep.png)](../images/dut1_vsys_voltage_sweep.svg)

[Sweep data](data/dut1_vsys_voltage_sweep.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

## Questions

1. **What electrical path causes the USB-hub connection to change the reading?** The USB connection preserves a ground path even when VBUS and the data lines are disconnected. Galvanic isolation is also required.
2. **Why does HIL read roughly 2 mA higher with the Pico but not with the resistor load?** The LDO on the Raspberry Pi Pico 2 W caused the offset. After disabling it, the DUT1 direct Reference and relay-path measurements differ by 0.018%.
3. **What causes the remaining differences in the first samples' startup waveform shape?** A ground loop introduces noise. Physically unplugging USB or adding galvanic isolation resolves the issue.

## Data and reproduction

- [Session statistics](summary.csv): full-record current, SD, energy and startup peaks.
- Repeat statistics: [DUT1](data/dut1_repeats.csv), [DUT2](data/dut2_repeats.csv), [DUT3](data/dut3_repeats.csv).
- Plot data: [DUT1](data/dut1_traces.csv), [DUT2](data/dut2_traces.csv), [DUT3](data/dut3_traces.csv), containing 100 ms bins and original startup samples.
- Corrected VSYS comparison: [DUT1 repeat statistics](data/dut1_vsys_repeats.csv), [plot data](data/dut1_vsys_traces.csv), and [source sessions and hashes](data/dut1_vsys_sources.json).
- Startup sampling comparison: [1 kHz and 10 kHz samples from the first 20 ms](data/dut1_vsys_startup_sampling.csv), [10 kHz source runs](data/dut1_vsys_startup_sources.json); 30 valid repeats per mode and sampling rate.
- VSYS setpoint sweep: [summary data](data/dut1_vsys_voltage_sweep.csv); Reference is available at 3.3 V only.
- [Source manifest](data/source_sessions.json): original session paths, acquisition metadata and SHA-256 hashes of the source CSVs. Full-resolution source CSVs remain local; they are not duplicated here.

Regenerate the figures from the published plot data using the repository environment:

```powershell
python docs/testbench_validation/generate.py
```
