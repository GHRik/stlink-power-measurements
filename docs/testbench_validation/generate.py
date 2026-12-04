"""Regenerate validation figures from the published trace and repeat tables.

Run from the repository root: python docs/testbench_validation/generate.py
"""

from pathlib import Path
import csv
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
COLORS = {"Reference": "#246ba2", "HIL": "#e38122"}


def generate(dut, *, stem=None, colors=COLORS, title=None):
    stem = stem or f"dut{dut}"
    traces = np.genfromtxt(
        ROOT / "data" / f"{stem}_traces.csv",
        delimiter=",",
        names=True,
        dtype=None,
        encoding="utf-8",
    )
    with (ROOT / "data" / f"{stem}_repeats.csv").open(newline="", encoding="utf-8") as file:
        repeats = list(csv.DictReader(file))
    fig = plt.figure(figsize=(13, 8))
    grid = fig.add_gridspec(2, 2, width_ratios=(3, 1.25), hspace=0.38, wspace=0.25)
    main = fig.add_subplot(grid[0, 0])
    startup = fig.add_subplot(grid[0, 1])
    centered = fig.add_subplot(grid[1, :])
    for mode, color in colors.items():
        for row in (r for r in repeats if r["mode"] == mode):
            data = traces[(traces["mode"] == mode) & (traces["repeat"] == int(row["repeat"]))]
            steady = data[(data["kind"] == "bin_100ms") & (data["time_s"] >= 5)]
            boot = data[data["kind"] == "startup_sample"]
            main.plot(steady["time_s"], steady["mean_mA"], color=color, alpha=0.3, lw=0.7)
            centered.plot(
                steady["time_s"],
                steady["mean_mA"] - float(row["mean_5_30_mA"]),
                color=color,
                alpha=0.3,
                lw=0.7,
            )
            startup.plot(boot["time_s"], boot["mean_mA"], color=color, alpha=0.3, lw=0.7)
    main.set(title="Current traces · 5–30 s", xlabel="Time [s]", ylabel="Current [mA]")
    startup.set(title="Startup · 0–0.2 s", xlabel="Time [s]", ylabel="Current [mA]", xlim=(0, 0.2))
    centered.set(
        title="Same traces with each repeat mean removed · 5–30 s",
        xlabel="Time [s]",
        ylabel="Current − repeat mean [mA]",
    )
    for ax in (main, startup, centered):
        ax.grid(alpha=0.22)
        ax.ticklabel_format(axis="y", style="plain", useOffset=False)
    centered.axhline(0, color="#7c8690", lw=0.7, zorder=0)
    handles = [
        Line2D(
            [],
            [],
            color=color,
            lw=2,
            label=f"{mode} · {sum(r['mode'] == mode for r in repeats)} repeats",
        )
        for mode, color in colors.items()
    ]
    fig.suptitle(
        title or f"DUT{dut} · Pico 2 W · empty setup() / loop() · Reference vs HIL", fontsize=15
    )
    fig.legend(
        handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.94), ncol=2, frameon=False
    )
    fig.text(
        0.5,
        0.025,
        "All completed repeats overlaid. Main panels: 100 ms means; startup: original 1 ms samples.\n"
        "The 0.2–5 s settling interval is omitted. Centering uses each repeat mean over 5–30 s.",
        ha="center",
        fontsize=9,
        color="#526171",
    )
    fig.subplots_adjust(top=0.84, bottom=0.13, left=0.08, right=0.97)
    for extension in ("png", "svg"):
        filename = f"{stem}_reference_vs_hil" if title is None else stem
        fig.savefig(ROOT / f"{filename}.{extension}", dpi=180)
    plt.close(fig)


def generate_usb_check():
    colors = {
        "A1: USB disconnected": "#289747",
        "B: hub connected; port OFF": "#e38122",
        "A2: USB disconnected": "#246ba2",
        "HIL: hub connected; port OFF": "#cb3541",
    }
    generate(
        1,
        stem="dut1_usb_aba",
        colors=colors,
        title="DUT1 · USB connection A → B → A vs HIL · no breadboards",
    )
    with (ROOT / "data/dut1_usb_aba_repeats.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    fig, ax = plt.subplots(figsize=(11, 6))
    for i, (mode, color) in enumerate(colors.items()):
        means = np.array([float(r["mean_mA"]) for r in rows if r["mode"] == mode])
        jitter = np.linspace(-0.11, 0.11, len(means))
        ax.scatter(i + jitter, means, color=color, s=22, alpha=0.8)
        ax.errorbar(
            i,
            means.mean(),
            yerr=means.std(ddof=1),
            fmt="o",
            color=color,
            markeredgecolor="black",
            markersize=9,
            capsize=7,
            lw=2,
        )
        ax.text(
            0.02,
            0.02 + (3 - i) * 0.045,
            f"{mode}: {means.mean():.4f} ± {means.std(ddof=1):.4f} mA (n={len(means)})",
            transform=fig.transFigure,
            color=color,
            fontsize=10,
        )
    ax.set(
        xticks=range(4),
        xticklabels=[
            "A1\nUSB disconnected",
            "B\nHub connected\nport OFF",
            "A2\nUSB disconnected",
            "HIL\nHub connected\nport OFF",
        ],
        ylabel="Mean current [mA]",
        title="DUT1 · repeat means and session mean ± sample SD",
    )
    ax.grid(axis="y", alpha=0.22)
    fig.subplots_adjust(bottom=0.29, left=0.09, right=0.97, top=0.9)
    for extension in ("png", "svg"):
        fig.savefig(ROOT / f"dut1_usb_aba_statistics.{extension}", dpi=180)
    plt.close(fig)


def generate_vsys():
    colors = {"Reference": "#246ba2", "HIL": "#e38122"}
    generate(
        1,
        stem="dut1_vsys",
        colors=colors,
        title="DUT1 · Pico 2 W powered through VSYS · Reference vs HIL",
    )

    with (ROOT / "data/dut1_vsys_repeats.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for i, (mode, color) in enumerate(colors.items()):
        means = np.array([float(r["mean_mA"]) for r in rows if r["mode"] == mode])
        jitter = np.linspace(-0.10, 0.10, len(means))
        ax.scatter(i + jitter, means, color=color, s=22, alpha=0.8)
        ax.errorbar(
            i,
            means.mean(),
            yerr=means.std(ddof=1),
            fmt="o",
            color=color,
            markeredgecolor="black",
            markersize=9,
            capsize=7,
            lw=2,
        )
        ax.text(
            0.02,
            0.04 + (1 - i) * 0.055,
            f"{mode}: {means.mean():.4f} ± {means.std(ddof=1):.4f} mA (n={len(means)})",
            transform=fig.transFigure,
            color=color,
            fontsize=10,
        )
    ax.set(
        xticks=range(2),
        xticklabels=["Reference\nOUT → VSYS", "HIL\nOUT → VSYS"],
        ylabel="Mean current [mA]",
        title="DUT1 · repeat means and session mean ± sample SD",
    )
    ax.grid(axis="y", alpha=0.22)
    fig.subplots_adjust(bottom=0.24, left=0.10, right=0.97, top=0.88)
    for extension in ("png", "svg"):
        fig.savefig(ROOT / f"dut1_vsys_statistics.{extension}", dpi=180)
    plt.close(fig)


def generate_vsys_startup_sampling():
    """Compare the same corrected-VSYS startup at 1 kHz and 10 kHz."""
    traces = {}
    with (ROOT / "data/dut1_vsys_startup_sampling.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            key = (row["mode"], int(row["sampling_hz"]), int(row["repeat"]))
            traces.setdefault(key, []).append((float(row["time_s"]), float(row["current_mA"])))

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
    colors = {1000: "#246ba2", 10000: "#e38122"}
    summaries = {}
    for ax, mode in zip(axes, ("Reference", "HIL")):
        for hz in (1000, 10000):
            runs = [
                values
                for (run_mode, run_hz, _), values in traces.items()
                if run_mode == mode and run_hz == hz
            ]
            if not runs:
                continue
            sample_count = min(map(len, runs))
            times = np.array([point[0] for point in runs[0][:sample_count]])
            matrix = np.array([[point[1] for point in run[:sample_count]] for run in runs])
            mean = matrix.mean(axis=0)
            ax.fill_between(
                times,
                matrix.min(axis=0),
                matrix.max(axis=0),
                color=colors[hz],
                alpha=0.14,
                linewidth=0,
            )
            ax.plot(
                times,
                mean,
                color=colors[hz],
                lw=1.5,
                label=f"{hz // 1000} kHz mean (n={len(runs)})",
            )
            summaries[(mode, hz)] = float(matrix.max())
        ax.set(title=mode, xlabel="Time from acquisition start [s]", xlim=(0, 0.02))
        ax.grid(alpha=0.22)
        ax.legend(frameon=False, loc="upper right")
    axes[0].set_ylabel("Current [mA]")
    fig.suptitle("DUT1 · VSYS startup · 1 kHz vs 10 kHz sampling", fontsize=14)
    fig.text(
        0.5,
        0.015,
        "Shading: min–max across 30 repeats at each sample time. Sampling intervals: 1 ms and 0.1 ms. "
        "Peaks are sampled values, not continuous-time maxima.",
        ha="center",
        fontsize=9,
        color="#526171",
    )
    fig.subplots_adjust(top=0.86, bottom=0.16, left=0.08, right=0.98, wspace=0.12)
    for extension in ("png", "svg"):
        fig.savefig(ROOT / f"dut1_vsys_startup_sampling.{extension}", dpi=180)
    plt.close(fig)
    for mode in ("Reference", "HIL"):
        print(
            f"{mode} sampled max, 1 kHz / 10 kHz: "
            f"{summaries.get((mode, 1000), float('nan')):.1f} / "
            f"{summaries.get((mode, 10000), float('nan')):.1f} mA"
        )


def generate_vsys_sweep():
    with (ROOT / "data/dut1_vsys_voltage_sweep.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    reference = next(row for row in rows if row["mode"] == "Reference_VSYS")
    hil = sorted(
        (row for row in rows if row["mode"].startswith("HIL_")),
        key=lambda row: float(row["voltage_V"]),
    )
    color_ref, color_hil = "#246ba2", "#e38122"
    fig, (current_ax, power_ax) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    for ax, value_key, sd_key, ylabel in (
        (current_ax, "mean_current_mA", "sd_current_mA", "Mean input current [mA]"),
        (
            power_ax,
            "mean_output_power_mW",
            "sd_output_power_mW",
            "STLINK-estimated output power [mW]",
        ),
    ):
        x = [float(row["voltage_V"]) for row in hil]
        y = [float(row[value_key]) for row in hil]
        yerr = [float(row[sd_key]) for row in hil]
        ax.errorbar(
            x,
            y,
            yerr=yerr,
            marker="o",
            color=color_hil,
            capsize=5,
            linewidth=1.8,
            label="HIL setpoint sweep",
        )
        ref_x, ref_y = float(reference["voltage_V"]), float(reference[value_key])
        ref_err = float(reference[sd_key])
        ax.errorbar(
            [ref_x],
            [ref_y],
            yerr=[ref_err],
            marker="D",
            color=color_ref,
            markeredgecolor="black",
            capsize=5,
            linewidth=1.8,
            label="Reference at 3.3 V",
        )
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.22)
    current_ax.set_title("DUT1 · HIL VSYS voltage sweep vs 3.3 V Reference")
    power_ax.set_xlabel("STLINK OUT setpoint [V]")
    power_ax.set_xticks([3.3, 3.4, 3.5])
    current_ax.legend(frameon=False, loc="best")
    fig.text(
        0.5,
        0.015,
        "Error bars: sample SD between 30 repeat means. Reference was measured only at 3.3 V.",
        ha="center",
        fontsize=9,
        color="#526171",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    for extension in ("png", "svg"):
        fig.savefig(ROOT / f"dut1_vsys_voltage_sweep.{extension}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    for dut in (1, 2, 3):
        generate(dut)
    generate(
        1,
        stem="dut1_aba",
        colors={
            "A1: original position": "#246ba2",
            "B: DUT2 position": "#289747",
            "A2: returned": "#a64caa",
        },
        title="DUT1 · direct STLINK connection · A → B → A",
    )
    generate_usb_check()
    generate_vsys()
    generate_vsys_startup_sampling()
    generate_vsys_sweep()
