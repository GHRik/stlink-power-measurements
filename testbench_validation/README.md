# Testbench validation

Raspberry Pi Pico 2 W current measurements compare direct STLINK connection (Reference) with the relay-based HIL path. Each investigation follows the same format: question, test, conclusion, and action.

## Contents

- [Test conditions](#test-conditions)
- [Does DUT position affect the reading?](#does-dut-position-affect-the-reading)
- [Does a connected DUT USB hub affect the reading?](#does-a-connected-dut-usb-hub-affect-the-reading)
- [Why did the earlier HIL traces look smoother?](#why-did-the-earlier-hil-traces-look-smoother)
- [What differences remain with the correct VSYS connection?](#what-differences-remain-with-the-correct-vsys-connection)
  - [Does the Numato USB connection explain the offset?](#does-the-numato-usb-connection-explain-the-offset)
  - [Does a higher HIL setpoint explain the offset?](#does-a-higher-hil-setpoint-explain-the-offset)
- [Open questions](#open-questions)
- [Data and reproduction](#data-and-reproduction)

## Test conditions

- DUT: Raspberry Pi Pico 2 W running the same empty sketch.
- Reference: STLINK OUT and GND connected directly to the DUT.
- HIL: STLINK OUT and GND routed through the selected relay.
- Correct Pico supply connection: OUT → VSYS, GND → GND. Do not use the Pico's 3V3 output as a supply input.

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

[![DUT1 direct connection: position A to B to A](dut1_aba.png)](dut1_aba.svg)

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

[![USB connection: repeat means and sample SD](dut1_usb_aba_statistics.png)](dut1_usb_aba_statistics.svg)

[![USB connection: current traces and startup](dut1_usb_aba.png)](dut1_usb_aba.svg)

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

[![DUT1: overlaid current traces, startup and centered traces](dut1_reference_vs_hil.png)](dut1_reference_vs_hil.svg)

[![DUT2: overlaid current traces, startup and centered traces](dut2_reference_vs_hil.png)](dut2_reference_vs_hil.svg)

[![DUT3: overlaid current traces, startup and centered traces](dut3_reference_vs_hil.png)](dut3_reference_vs_hil.svg)

</details>

## What differences remain with the correct VSYS connection?

**Question:** After correcting the supply pin and disconnecting DUT USB, how closely do HIL and direct Reference agree?

**Test:** DUT1 was measured directly and through HIL at 3.3 V, using 30 repeats of 30 s at 1 kHz. A separate 10 kHz series was collected to resolve startup behavior. HIL leads were also twisted; an unloaded path was checked directly and through Numato.

**Conclusion:** At 1 kHz, HIL mean current is 2.0105 mA (9.68%) above Reference, while between-repeat SD is similar. At 10 kHz, the mean offset is 1.7819 mA (8.46%); the largest sampled startup values were 513.3 mA for Reference and 607.3 mA for HIL. Twisting the leads changed the HIL mean by only −0.0418 mA. The unloaded path measured near zero; that does not characterize a loaded path.

**Action:** Compare direct and relay paths using a 150 Ω, 1%, 0.25 W resistor at the DUT connection. Measure the resistor voltage under load and compare STLINK current with V/R. Also measure VSYS-to-GND at the DUT under load in both setups.

### Corrected VSYS measurements

| Setup | Mean current ± SD [mA] | Mean energy [J] | Mean startup max, 0–0.2 s [mA] |
|---|---:|---:|---:|
| Reference, OUT → VSYS | 20.7655 ± 0.0310 | 2.0558 | 103.72 |
| HIL, OUT → VSYS | 22.7760 ± 0.0374 | 2.2548 | 184.53 |

#### Startup at 1 kHz and 10 kHz

At 1 kHz, samples are 1 ms apart; at 10 kHz, they are 0.1 ms apart. The higher rate captures brief startup peaks that the 1 kHz series misses. Across 30 repeats, the largest sample in the first 20 ms was **513.3 mA Reference** and **607.3 mA HIL** at 10 kHz, versus **105.8 mA** and **188.2 mA** at 1 kHz. These are sampled maxima, not continuous-time peak values.

[![DUT1 startup at 1 kHz and 10 kHz, Reference and HIL](dut1_vsys_startup_sampling.png)](dut1_vsys_startup_sampling.svg)

The shaded area shows the minimum-to-maximum sample range across 30 repeats at each timestamp. The plot is limited to the first 20 ms to make the acquisition-start transient readable.

<details>
<summary><h3>📊 Corrected VSYS Reference vs HIL · Click to expand</h3></summary>

[![DUT1 VSYS current traces, startup and centered traces](dut1_vsys.png)](dut1_vsys.svg)

[![DUT1 VSYS repeat means and sample SD](dut1_vsys_statistics.png)](dut1_vsys_statistics.svg)

[Repeat statistics](data/dut1_vsys_repeats.csv) · [Plot data](data/dut1_vsys_traces.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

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

[![DUT1 VSYS HIL voltage setpoint sweep compared with the 3.3 V Reference](dut1_vsys_voltage_sweep.png)](dut1_vsys_voltage_sweep.svg)

[Sweep data](data/dut1_vsys_voltage_sweep.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

## Open questions

1. What electrical path causes the USB-hub connection to change the reading?
2. What causes the remaining HIL mean-current offset?
3. What causes the different sampled startup maxima?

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
python testbench_validation/generate.py
```
