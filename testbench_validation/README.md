# Testbench validation

Raspberry Pi Pico 2 W measurements with the same [empty sketch](../firmware/nodemcu_nocode_cycles/01_empty/01_empty.ino): direct connection vs HIL, followed by connection-position checks on DUT1 and DUT2.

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

## Reference vs HIL

Reference: direct STLINK → DUT. HIL: relay-and-USB-hub setup. The position check above shows that these differences cannot be attributed to the relays alone.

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

## Research questions

1. Why does HIL smooth the current traces?
2. Why are startup current peaks different between HIL and StandAlone?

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
- [Source manifest](data/source_sessions.json): original session paths, acquisition metadata and SHA-256 hashes of the source CSVs. Full-resolution source CSVs remain local; they are not duplicated here.

Regenerate the figures from the published plot data using the repository environment:

```powershell
python testbench_validation/generate.py
```
