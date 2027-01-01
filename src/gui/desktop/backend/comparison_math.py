"""Statistics and display scaling for measurement comparisons."""

import numpy as np


def select_repeats(result, excluded):
    """Reaggregate cached full-resolution repeat statistics, never preview bins."""
    rows = []
    for source in result["rows"]:
        indices = [
            i
            for i, name in enumerate(source["repeat_names"])
            if (source["id"], name) not in excluded
        ]
        values = [source["values"][i] for i in indices]
        energies = [source["repeat_energies_J"][i] for i in indices]
        rows.append(
            {
                **source,
                "repeats": len(indices),
                "values": values,
                "repeat_names": [source["repeat_names"][i] for i in indices],
                "repeat_energies_J": energies,
                "omitted_repeats": [
                    name for name in source["repeat_names"] if (source["id"], name) in excluded
                ],
                "mean_mA": float(np.mean(values)) if values else None,
                "sd_mA": float(np.std(values, ddof=1)) if len(values) > 1 else None,
                "energy_J": float(np.mean(energies)) if energies else None,
            }
        )
    return dict(
        rows=rows,
        preview={
            **result["preview"],
            "series": [
                series
                for series in result["preview"]["series"]
                if (series["id"], series["repeat"]) not in excluded
            ],
        },
    )


def scale_trace(samples, mode, baseline=None):
    """Scale preview bin means and envelopes for the selected Y axis."""
    points = np.asarray(samples, dtype=float).copy()
    if not points.size:
        return points
    if mode == 1:
        points[:, 1:] = np.where(points[:, 1:] > 0, points[:, 1:], np.nan)
    elif mode == 2:
        reference = np.interp(
            points[:, 0], baseline[:, 0], baseline[:, 1], left=np.nan, right=np.nan
        )
        reference[np.abs(reference) <= 1e-6] = np.nan
        reference = reference[:, None]
        points[:, 1:] = 100 * (points[:, 1:] - reference) / np.abs(reference)
    return points


def trace_y_limits(traces, time_range, mode):
    """Fit the Y axis to finite points and envelopes in the visible time range."""
    low, high = time_range
    extremes = []
    for points in traces:
        # Keep the neighboring bin centers to include crossing line segments.
        first = max(0, np.searchsorted(points[:, 0], low) - 1)
        last = min(len(points), np.searchsorted(points[:, 0], high) + 1)
        visible = points[first:last, 1:]
        extremes.extend(visible[np.isfinite(visible)])
    if not extremes:
        return None

    minimum, maximum = min(extremes), max(extremes)
    if mode == 1:
        margin = max((np.log(maximum) - np.log(minimum)) * 0.08, 0.01)
        return minimum * np.exp(-margin), maximum * np.exp(margin)
    pad = max((maximum - minimum) * 0.08, abs(maximum) * 0.001, 1e-6)
    return minimum - pad, maximum + pad
