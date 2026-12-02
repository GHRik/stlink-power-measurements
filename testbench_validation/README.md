# Testbench validation

Raspberry Pi Pico 2 W measurements with the same [empty sketch](../firmware/nodemcu_nocode_cycles/01_empty/01_empty.ino): direct connection vs HIL, followed by USB and DUT-position checks.

## Contents

- [Findings at a glance](#findings-at-a-glance)
- [USB connection: A–B–A](#usb-connection--dut1-a--b--a-vs-hil)
- [DUT position: A–B–A](#direct-connection--position-checks)
- [Earlier measurements powered through 3V3](#earlier-3v3-fed-reference-vs-hil)
- [Corrected VSYS measurement: Reference vs HIL](#corrected-vsys--dut1-reference-vs-hil)
- [Startup peaks and decoupling](#startup-peaks-and-decoupling)
- [HIL voltage sweep and the 2 mA offset](#open-question-why-does-hil-read-about-2-ma-higher)
- [Data and reproduction](#data-and-reproduction)

## Findings at a glance

- **The DUT USB connection changes the reading.** In the DUT1 A–B–A check, connecting the USB hub with its port OFF lowered current; disconnecting it restored the higher reading. This confirms USB-path influence, but does not by itself prove a ground loop as the electrical mechanism.
- **The earlier Pico 2 W runs used the wrong power pin.** STLINK OUT was connected to 3V3, which is the board regulator's output. The corrected connection is OUT → VSYS. Do not combine the old 3V3-fed readings with the new VSYS-fed results.
- **The supply-pin correction changed both series.** For DUT1, the earlier 3V3-fed means were 19.9270 mA (Reference) and 19.4006 mA (HIL); the corrected VSYS means are 20.7655 mA and 22.7760 mA. These are separate sessions, not a simultaneous A/B test, but they show that the previous readings cannot stand in for the VSYS setup.
- **The correction did not remove the HIL offset.** With OUT → VSYS in both setups, HIL DUT1 still reads about 2.01 mA (9.68%) above direct Reference. See the new comparison below.
- **The earlier trace smoothing was caused by the incorrect 3V3 connection.** With corrected VSYS wiring, between-repeat SD is similar for Reference (**0.0310 mA**) and HIL (**0.0374 mA**). The remaining differences are the roughly **2 mA** higher HIL mean and larger HIL startup peak.

VSYS is the Pico 2 W supply input; the onboard regulator generates 3V3 from it. The board schematic also shows input decoupling at VSYS (47 µF and 100 nF) and output capacitors, so a missing onboard decoupling capacitor is not supported by the design documentation. ([Raspberry Pi Pico 2 W schematic](https://pip-assets.raspberrypi.com/categories/1088-raspberry-pi-pico-2-w/documents/RP-008306-DS-1-pico-2-w-schematic.pdf#page=1))

> **Wiring correction:** The earlier USB, DUT-position and DUT1–DUT3 Reference/HIL sessions used STLINK OUT on **3V3**, the onboard regulator's output. The Pico 2 W supply input is **VSYS**. Those earlier results describe the 3V3-fed setup; the corrected DUT1 VSYS Reference/HIL run is reported separately below. Do not pool the two wiring configurations. See the [Pico 2 W datasheet](https://pip-assets.raspberrypi.com/categories/1088-raspberry-pi-pico-2-w/documents/RP-008304-DS-4-pico-2-w-datasheet.pdf#page=9).

Conditions: **3.3 V · 1000 Hz · 30 repeats × 30 s per session · 180 s warm-up · 1 s OUT-off interval**.

## USB connection — DUT1, A → B → A vs HIL

With breadboards removed, connecting the DUT to the hub with its port OFF lowered the current reading and reduced the spread between repeat means; disconnecting USB restored the higher readings. The connected-hub reference was within **0.27% of HIL**, so physically disconnecting DUT USB before measurement avoids this observed influence and keeps reference and HIL connection conditions consistent.

| Session | DUT USB connection | Mean ± SD [mA] | Startup peak [mA] |
|---|---|---:|---:|
| A1 — Reference | Disconnected | 19.7751 ± 0.1815 | 82.20 |
| B — Reference | Hub connected, port OFF | 19.3410 ± 0.0351 | 79.17 |
| A2 — Reference | Disconnected again | 19.8828 ± 0.1235 | 80.48 |
| HIL | Hub connected, port OFF | 19.3937 ± 0.0312 | 101.81 |

<details>
<summary><h3>📊 DUT1 USB A → B → A vs HIL · Click to expand</h3></summary>

[![USB connection: repeat means and sample SD](dut1_usb_aba_statistics.png)](dut1_usb_aba_statistics.svg)

[![USB connection: current traces and startup](dut1_usb_aba.png)](dut1_usb_aba.svg)

[Statistics](dut1_usb_aba_summary.csv) · [Repeats](data/dut1_usb_aba_repeats.csv) · [Plot data](data/dut1_usb_aba_traces.csv) · [Source sessions and hashes](data/dut1_usb_aba_sources.json)

</details>

## Direct connection — position checks

The **same physical DUT1** was measured in A → B → A order. DUT2 was then checked at the DUT1 position. All sessions below used **STLINK → DUT directly; Numato was not in the measurement path**. Wires were also moved, so this tests the connection arrangement, not the breadboard alone.

| Physical board | Stage | Position | Mean ± SD [mA] | Change vs own reference [%] | Startup peak [mA] |
|---|---|---|---:|---:|---:|
| DUT1 | A1 — reference | DUT1 | 19.9270 ± 0.1449 | — | 180.99 |
| DUT1 | B — moved | DUT2 | 19.2561 ± 0.0343 | −3.37 | 81.33 |
| DUT1 | A2 — returned | DUT1 | 19.7935 ± 0.1121 | −0.67 | 165.13 |
| DUT2 | Reference | DUT2 | 19.3081 ± 0.0888 | — | 81.85 |
| DUT2 | Moved | DUT1 | 19.7110 ± 0.2085 | +2.09 | 172.14 |

**The position effect was observed on both boards:** the DUT1 position produced higher mean current and startup peaks than the DUT2 position. DUT1 partly recovered its original values after returning. The responsible component has not been isolated. All rows contain 30 repeats; changes are relative to each physical board's own reference.

DUT2 check: `no-code-DUT2_OnPlace_DUT1_20261201_093608_078923` · [Repeat statistics and source hashes](data/dut2_on_dut1_repeats.csv).

<details>
<summary><h3>📊 DUT1 A → B → A — current traces and startup · Click to expand</h3></summary>

[![DUT1 direct connection: A → B → A](dut1_aba.png)](dut1_aba.svg)

Sessions, in order:

1. `A1_reference-no_code_DUT1_20261130_201844_058308`
2. `B_no-code-DUT1_OnPlace_DUT2_20261130_222201_301802`
3. `A2_no-code-DUT1_OnPlace_DUT1_20261130_230200_614133`

[Statistics](dut1_aba_summary.csv) · [Repeats](data/dut1_aba_repeats.csv) · [Plot data](data/dut1_aba_traces.csv) · [Source manifest](data/dut1_aba_sources.json)

</details>

## Earlier 3V3-fed Reference vs HIL

These are the earlier Pico 2 W comparisons, made with STLINK OUT connected to the **3V3 regulator output**. They are retained for the historical wiring and USB/position investigations; they are not the corrected VSYS measurement.

| DUT | Reference mean ± SD [mA] | HIL mean ± SD [mA] | HIL − Reference [mA] | Difference [%] |
|---|---:|---:|---:|---:|
| DUT1 | 19.9270 ± 0.1449 | 19.4006 ± 0.0215 | −0.5264 | −2.64 |
| DUT2 | 19.3081 ± 0.0888 | 19.3635 ± 0.0317 | +0.0554 | +0.29 |
| DUT3 | 19.4549 ± 0.0409 | 19.2994 ± 0.0250 | −0.1555 | −0.80 |

Means and energy use the full 30 s records. SD is the sample standard deviation of the 30 repeat means, not the measurement uncertainty. Relative difference = (HIL − Reference) / Reference × 100%.

| DUT | Reference startup peak [mA] | HIL startup peak [mA] |
|---|---:|---:|
| DUT1 | 180.99 | 163.57 |
| DUT2 | 81.85 | 97.65 |
| DUT3 | 181.43 | 114.30 |

Startup values are the **mean of the repeat maxima within 0–0.2 s**, measured at 1000 Hz; they do not establish the true instantaneous peak.

## Corrected VSYS — DUT1 Reference vs HIL

Both sessions used STLINK OUT → **VSYS**, GND → GND, 3.3 V setpoint, 1000 Hz and 30 × 30 s repeats. Reference was measured directly; HIL used the relay path. The HIL mean was **2.0105 mA (9.68%) higher**. Repeat-to-repeat SDs are similar, so this is a stable difference between these sessions, not random scatter in one or two repeats.

| Setup | Mean current ± SD [mA] | Mean energy [J] | Mean max, 0–0.2 s [mA] |
|---|---:|---:|---:|
| Reference, OUT → VSYS | 20.7655 ± 0.0310 | 2.0558 | 103.72 |
| HIL, OUT → VSYS | 22.7760 ± 0.0374 | 2.2548 | 184.53 |

The startup maxima are the mean of each repeat's largest sampled value in 0–0.2 s. Acquisition is 1 kHz, so these are sampled maxima, not guaranteed instantaneous peaks.

<details>
<summary><h3>📊 DUT1 VSYS Reference vs HIL · Click to expand</h3></summary>

[![DUT1 VSYS current traces, startup and centered traces](dut1_vsys.png)](dut1_vsys.svg)

[![DUT1 VSYS repeat means and sample SD](dut1_vsys_statistics.png)](dut1_vsys_statistics.svg)

[Repeat statistics](data/dut1_vsys_repeats.csv) · [Plot data](data/dut1_vsys_traces.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

## Startup peaks and decoupling

The Pico 2 W schematic lists C1 = 47 µF and C20 = 100 nF on VSYS, plus two 47 µF capacitors on the regulator's 3V3 output. Therefore, the hypothesis that these peaks come from a **missing board decoupling capacitor** does not match the documented board design. Charging the existing VSYS capacitance when OUT turns on is a plausible contributor to the initial inrush; it does not, by itself, explain why the HIL sampled maxima are higher than Reference.

ST's [AN5999](https://www.st.com/resource/en/application_note/an5999-how-to-use-stlinkv3pwr-to-monitor-power-consumption-on-stm32-mcus-stmicroelectronics.pdf#page=6) shows that decoupling capacitance can filter fast current transients and that sampling rate affects observed pulse amplitude. These captures use 1 kHz, so the plotted startup maxima characterize the acquired samples, not the full transient waveform. The different HIL and Reference peaks remain an open measurement-path question.

## Open question: Why does HIL read about 2 mA higher?

Raising the HIL setpoint moved mean current toward the 3.3 V Reference. The Reference was not measured at 3.4 V or 3.5 V.

| Setup | OUT setpoint [V] | Mean current ± SD [mA] | Mean STLINK-estimated output power [mW] | Current delta vs 3.3 V Reference [mA] |
|---|---:|---:|---:|---:|
| Reference, VSYS | 3.3 | 20.7655 ± 0.0310 | 68.53 | — |
| HIL, VSYS | 3.3 | 22.7760 ± 0.0374 | 75.16 | +2.0105 |
| HIL, VSYS | 3.4 | 21.7309 ± 0.0256 | 73.89 | +0.9655 |
| HIL, VSYS | 3.5 | 21.3154 ± 0.0300 | 74.60 | +0.5500 |

At 3.4 V and 3.5 V, mean current was closer to Reference, while estimated output power remained **7.8–9.7% higher**. This may reflect the Pico's onboard regulator at a higher VSYS voltage; it does not confirm voltage drop in the leads.

<details>
<summary><h3>📊 DUT1 VSYS setpoint sweep · Click to expand</h3></summary>

[![DUT1 VSYS HIL voltage setpoint sweep compared with the 3.3 V Reference](dut1_vsys_voltage_sweep.png)](dut1_vsys_voltage_sweep.svg)

[Sweep data](data/dut1_vsys_voltage_sweep.csv) · [Source sessions and hashes](data/dut1_vsys_sources.json)

</details>

Next: measure VSYS-to-GND at the DUT under load in both Reference and HIL at 3.3 V, then repeat with shorter, thicker leads.

## Additional checks — 2 Dec 2026

| Check | Result |
|---|---|
| DUT1, 3.3 V, 10 kHz, 30 × 30 s | Reference **21.0668 ± 0.0408 mA**; HIL **22.8487 ± 0.0293 mA**. Mean offset **+1.7819 mA (8.46%)**. STLINK max: **500 vs 607 mA**; startup gap ~**100 mA**, unexplained. |
| HIL after twisting leads | **22.8068 ± 0.0299 mA**; mean change **−0.0418 mA**. STLINK max stayed at **607 mA**. |
| Empty output, no DUT, 5 × 10 s | Direct **0.035 µA**; via Numato **0.097 µA** — both near zero. |
| Path resistance | **0.4 Ω**; at 22 mA that implies ~**8.8 mV** drop (`V = I × R`), estimated from resistance, not measured under load. |

Next: test a **150 Ω, 1%, 0.25 W resistor** directly and through the relay; measure voltage under load and compare STLINK current with `V/R`.

## Research questions

1. What electrical path causes the USB-hub connection to change the reading?
2. Why does HIL read about 2 mA higher than direct Reference at the same VSYS voltage?
3. Why are the sampled startup peaks different between HIL and Reference?

<details>
<summary><h3>📊 DUT1 — Reference vs HIL plots · Click to expand</h3></summary>

[![DUT1: overlaid current traces, startup and centered traces](dut1_reference_vs_hil.png)](dut1_reference_vs_hil.svg)

</details>

<details>
<summary><h3>📊 DUT2 — Reference vs HIL plots · Click to expand</h3></summary>

[![DUT2: overlaid current traces, startup and centered traces](dut2_reference_vs_hil.png)](dut2_reference_vs_hil.svg)

</details>

<details>
<summary><h3>📊 DUT3 — Reference vs HIL plots · Click to expand</h3></summary>

[![DUT3: overlaid current traces, startup and centered traces](dut3_reference_vs_hil.png)](dut3_reference_vs_hil.svg)

</details>

## Data and reproduction

The main panels overlay all repeats using **100 ms means over 5–30 s**. Startup panels use original **1 ms samples over 0–0.2 s**. The 0.2–5 s interval is omitted from the figures only. The lower panel subtracts each repeat's mean over 5–30 s to expose variation independently of its baseline.

- [Session statistics](summary.csv): full-record current, SD, energy and startup peaks.
- Repeat statistics: [DUT1](data/dut1_repeats.csv), [DUT2](data/dut2_repeats.csv), [DUT3](data/dut3_repeats.csv).
- Plot data: [DUT1](data/dut1_traces.csv), [DUT2](data/dut2_traces.csv), [DUT3](data/dut3_traces.csv), containing 100 ms bins and original startup samples.
- Corrected VSYS comparison: [DUT1 repeat statistics](data/dut1_vsys_repeats.csv), [plot data](data/dut1_vsys_traces.csv), and [source sessions and hashes](data/dut1_vsys_sources.json).
- VSYS setpoint sweep: [summary data](data/dut1_vsys_voltage_sweep.csv); Reference is available at 3.3 V only.
- [Source manifest](data/source_sessions.json): original session paths, acquisition metadata and SHA-256 hashes of the source CSVs. Full-resolution source CSVs remain local; they are not duplicated here.

Regenerate the figures from the published plot data using the repository environment:

```powershell
python testbench_validation/generate.py
```
