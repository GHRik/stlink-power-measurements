"""Matplotlib rendering and figure export for measurement comparisons."""

from datetime import datetime
import json
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from .comparison_math import scale_trace, trace_y_limits


def legend_label(row):
    name = " ".join(row.get("display_name", row["name"]).split())
    sd = "N/A (n<2)" if row["sd_mA"] is None else f"{row['sd_mA']:.4f} mA"
    return (
        f"{row['id']} · {name} | Repeats: {row['repeats']} | Duration: {row['seconds']:g} s"
        f" | Voltage: {row['voltage']:g} V | Mean: {row['mean_mA']:.4f} mA"
        f" | SD: {sd} | Mean energy: {row['energy_J']:.6f} J"
    )


TRACE_MODES = ("Current [mA]", "Log current [mA]", "Deviation from reference [%]")


class ComparisonFigure:
    """Matplotlib artists shared by the desktop view and explicit exports."""

    def __init__(self, figure, result, hidden=(), font_size=8, *, mode=0, reference=None):
        self.figure, self.result, self.hidden = figure, result, set(hidden)
        self.font_size = font_size
        self.mode = mode
        self.reference = reference
        self.axes = figure.subplots(1, 2)
        self.targets = []
        self.draw()

    def draw(self, limits=None):
        for legend in list(self.figure.legends):
            legend.remove()
        self.targets.clear()
        left, right = self.axes
        for ax in self.axes:
            ax.clear()
            ax.grid(alpha=0.25)
            ax.tick_params(labelsize=self.font_size)
            ax.ticklabel_format(axis="y", style="plain", useOffset=False)
        if self.mode == 1:
            left.set_yscale("log", nonpositive="mask")
        series_list = self.result["preview"]["series"]
        reference = next(
            (s for s in series_list if s["points"] and (s["id"], s["repeat"]) == self.reference),
            None,
        )
        self.draw_traces(left, reference)
        self.draw_statistics(right)
        left.set(xlabel="Time [s]", ylabel=TRACE_MODES[self.mode], title="Current traces")
        if self.mode == 2:
            if reference is None:
                left.set_title("Select a reference trace")
            else:
                left.set_title(f"Reference: {reference['id']} · {reference['repeat']}")
                left.axhline(0, color="gray", linestyle="--", linewidth=0.8)
        left.set_xlim(*self.result["preview"]["bounds"])
        right.set(xlabel="Session", ylabel="Mean current [mA]", title="Mean current ± sample SD")
        right.set_xticks(
            range(len(self.result["rows"])), [row["id"] for row in self.result["rows"]]
        )
        right.set_xlim(-0.5, max(0.5, len(self.result["rows"]) - 0.5))
        for ax in self.axes:
            ax.xaxis.label.set_size(self.font_size)
            ax.yaxis.label.set_size(self.font_size)
            ax.title.set_size(self.font_size + 2)
        if limits:
            for ax, (xlim, ylim) in zip(self.axes, limits):
                ax.set_xlim(*xlim)
                ax.set_ylim(*ylim)
        else:
            self.fit_trace_y()
        from matplotlib.lines import Line2D

        handles = [
            Line2D([], [], color=row["color"], label=legend_label(row))
            for row in self.result["rows"]
            if row["id"] not in self.hidden and row["repeats"]
        ]
        if handles:
            self.figure.legend(
                handles=handles, loc="outside lower center", fontsize=self.font_size, frameon=False
            )

    def draw_traces(self, left, reference):
        self.trace_points = []
        baseline = np.asarray(reference["points"]) if reference is not None else None
        if self.mode == 2 and baseline is None:
            return
        for series in self.result["preview"]["series"]:
            if series["id"] in self.hidden:
                continue
            points = scale_trace(series["points"], self.mode, baseline)
            if not points.size:
                continue
            self.trace_points.append(points)
            (line,) = left.plot(
                points[:, 0], points[:, 1], color=series["color"], alpha=0.7, linewidth=0.8
            )
            left.fill_between(
                points[:, 0], points[:, 2], points[:, 3], color=series["color"], alpha=0.12
            )
            self.targets.append(
                (
                    line,
                    f"{series.get('display_name', series['name'])}\n{series['id']} · {series['repeat']}",
                    "trace",
                )
            )

    def draw_statistics(self, right):
        for index, row in enumerate(self.result["rows"]):
            if row["id"] in self.hidden or not row["repeats"]:
                continue
            offsets = np.linspace(-0.15, 0.15, row["repeats"]) if row["repeats"] > 1 else [0]
            # Separate artists make each repeat available to Matplotlib's hit testing.
            for offset, value, repeat in zip(offsets, row["values"], row["repeat_names"]):
                (dot,) = right.plot(index + offset, value, "o", color=row["color"], markersize=4)
                self.targets.append(
                    (
                        dot,
                        f"{row.get('display_name', row['name'])}\n{row['id']} · {repeat}",
                        "repeat",
                    )
                )
            bars = right.errorbar(
                index,
                row["mean_mA"],
                yerr=row["sd_mA"],
                fmt="o",
                color=row["color"],
                markeredgecolor="black",
                markersize=8,
                capsize=6,
            )
            sd = "N/A (n=1)" if row["sd_mA"] is None else f"{row['sd_mA']:.4f} mA"
            self.targets.append(
                (
                    bars.lines[0],
                    f"{row.get('display_name', row['name'])}\n{row['id']} · Session mean\nSD: {sd}",
                    "mean",
                )
            )

    def fit_trace_y(self):
        bounds = trace_y_limits(self.trace_points, self.axes[0].get_xlim(), self.mode)
        if bounds is not None:
            self.axes[0].set_ylim(*bounds)

    def attach_cursor(self):
        import mplcursors

        labels = {line: (label, kind) for line, label, kind in self.targets}
        cursor = mplcursors.cursor(list(labels), highlight=True)

        @cursor.connect("add")
        def describe(selection):
            label, kind = labels[selection.artist]
            x, y = selection.target
            value = (
                f"X: {x:.6f} s\nY: {y:.4f} {'%' if self.mode == 2 else 'mA'} (bin mean)"
                if kind == "trace"
                else f"Mean: {y:.4f} mA"
            )
            selection.annotation.set_text(f"{label}\n{value}")

        return cursor

    def save(self, destination, sides=(0, 1)):
        folder = Path(destination) / ("comparison_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        folder.mkdir()
        limits = [(ax.get_xlim(), ax.get_ylim()) for ax in self.axes]
        # Reuse the same artists and exact view limits without hover decorations.
        for index, base in enumerate(("comparison_traces", "comparison_statistics")):
            if index not in sides:
                continue
            export = Figure(figsize=(14, 6), layout="constrained")
            plots = ComparisonFigure(
                export,
                self.result,
                self.hidden,
                self.font_size,
                mode=self.mode,
                reference=self.reference,
            )
            plots.draw(limits)
            export.delaxes(plots.axes[1 - index])
            plots.axes[index].set_subplotspec(export.add_gridspec(1, 1)[0])
            for extension in ("png", "svg"):
                export.savefig(folder / f"{base}.{extension}", bbox_inches="tight", dpi=180)
        rows = [
            {**row, "visible": row["id"] not in self.hidden and bool(row["repeats"])}
            for row in self.result["rows"]
        ]
        (folder / "summary.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        (folder / "view.json").write_text(
            json.dumps(
                dict(
                    limits=limits,
                    analysis_range=self.result["preview"]["analysis_range"],
                    trace_mode=self.mode,
                    reference=self.reference,
                )
            ),
            encoding="utf-8",
        )
        return folder
