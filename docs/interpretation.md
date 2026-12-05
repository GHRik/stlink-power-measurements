# Interpreting measurement results

[Quick Start](../README.md#quick-start) · [Methodology](methodology.md) · [Output files](outputs.md)

- Measurements cover the whole DUT powered by STLINK OUT, including its regulator and onboard peripherals.
- Energy is estimated from sampled current and the configured output voltage. The voltage is not independently sampled.
- Mean ± SD summarizes variation between valid repeat means. It is not the sample-to-sample variation or the trace's minimum-to-maximum range.
- Trace previews are reduced to time bins: the line is the bin mean and the shaded area is the bin minimum–maximum. Statistics use the original samples.
- The startup panel shows 0–0.2 s from acquisition start; peak values are sampled maxima, not continuous-time maxima. Sampling frequency and trigger delay affect which transients are recorded.
- Analysis time ranges include `From` and exclude `To`. Apply the same range and repeat selection when comparing sessions.
- Fixed-duration captures do not detect task-cycle boundaries. A capture may therefore contain different numbers of cycles.
- Calibration or stream resynchronization during acquisition invalidates that repeat; its raw data are retained for inspection.

## Check without hardware

```powershell
.\.venv\Scripts\python.exe tests/test.py
.\.venv\Scripts\python.exe -m src.cli.stlink_measure demo
```

The test runner executes backend and frontend suites. Node.js 20+ is required for frontend tests; see [tests/README.md](../tests/README.md). Demo creates **synthetic data** in `demo_results/`.
