#!/usr/bin/env python3
"""STLINK-V3PWR capture, analysis, port discovery, and synthetic demo commands.

Example:
    stlink-measure capture --port COM18 --name pico_empty --repeats 10 --seconds 30

See docs/methodology.md for setup, calibration, and reproducibility guidance.
"""

from contextlib import suppress
from pathlib import Path
import sys

from src.stlink.options import read_options
from src.stlink.storage import save_json
from src.stlink.events import emit
from src.stlink.stlink_protocol import (
    Device,
    validate_settings,
    create_session,
    identify_device,
    configure_device,
    save_session_settings,
    capture_one,
    warm_up,
)


def analyze_run(*args, **kwargs):
    """Load report analysis only when a capture has produced data to analyze."""
    from src.stlink.results import analyze_run as analyze

    return analyze(*args, **kwargs)


def report(*args, **kwargs):
    """Load report generation only when a report is requested."""
    from src.stlink.results import report as generate_report

    return generate_report(*args, **kwargs)


def run_experiment(settings):
    """Prepare the meter, capture repeats, close the device, and summarize results."""
    validate_settings(settings)
    emit(
        "capture_plan",
        name=settings.name,
        repeats=settings.repeats,
        seconds=settings.seconds,
        warmup_seconds=getattr(settings, "warmup_seconds", 180),
        off_seconds=settings.off_seconds,
        trigger_delay_ms=getattr(settings, "trigger_delay_ms", 0),
    )
    # Reserve the output name before touching the meter, especially with --exact-name.
    session = create_session(settings)
    meter = None
    try:
        meter = Device(settings.port)
        identity = identify_device(meter)
    except BaseException:
        # Keep the startup error and never remove a session that already contains files.
        if meter is not None:
            with suppress(OSError):
                meter.close()
        with suppress(OSError):
            session.rmdir()
        raise

    try:
        configure_device(meter, settings)
        save_session_settings(session, meter, settings, identity)
        save_json(session / "warmup.json", warm_up(meter, getattr(settings, "warmup_seconds", 180)))

        analyzed_runs = {}
        for number in range(1, settings.repeats + 1):
            print(f"Repeat {number}/{settings.repeats}: {settings.name}", flush=True)
            run_folder = session / f"repeat_{number:03d}"

            # Power-cycle the target and record all samples for this repeat.
            capture_one(meter, run_folder, settings, identity, number)
            emit(
                "repeat",
                state="completed",
                repeat=number,
                elapsed=settings.seconds,
                seconds=settings.seconds,
            )

            # Analyze and plot this repeat.
            emit("analysis", state="started", repeat=number)
            analyzed_runs[run_folder] = analyze_run(run_folder, begin=0, end=None)
            emit("analysis", state="completed", repeat=number)
            # Publish a cumulative report before starting the next repeat or DUT.
            emit("report", state="started", repeat=number, final=number == settings.repeats)
            report(session, begin=0, end=None, analyzed_runs=analyzed_runs)
            emit("results_ready", name=settings.name, repeat=number, session=str(session.resolve()))
            emit("report", state="completed", repeat=number, final=number == settings.repeats)

    finally:
        # Preserve the log and attempt to disable OUT, including after errors or Ctrl+C.
        try:
            save_json(session / "last_commands.json", meter.events)
        finally:
            meter.close()

    print(f"Saved to: {session.resolve()}")


def analyze_saved_measurements(settings):
    """Reanalyze the selected time window without connecting to the meter."""
    report(Path(settings.root), begin=settings.from_s, end=settings.to_s)


def show_ports():
    """List serial ports so the measurement SMU port can be selected."""
    from serial.tools import list_ports

    for port in list_ports.comports():
        print(f"{port.device}: {port.description} | {port.hwid}")


def main():
    settings = read_options()
    try:
        if settings.action == "capture":
            run_experiment(settings)
        elif settings.action == "analyze":
            analyze_saved_measurements(settings)
        elif settings.action == "ports":
            show_ports()
        elif settings.action == "demo":
            from src.stlink.results import demo

            demo(settings.out)
    except KeyboardInterrupt:
        print("Interrupted. Incomplete measurements are marked invalid.", file=sys.stderr)
        return 130
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
