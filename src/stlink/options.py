"""Command-line options. Experiment orchestration lives in stlink_measure.py."""

import argparse

RATES = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000)
DEFAULT_OFF_SECONDS = 1

REQUIRED_REASONS = {
    "--name": "Required to identify the tested configuration and name its results directory; date and time are appended automatically.",
}


class MeasurementParser(argparse.ArgumentParser):
    def error(self, message):
        reasons = [reason for option, reason in REQUIRED_REASONS.items() if option in message]
        super().error("\n".join([message, *reasons]))


class MeasurementHelpFormatter(
    argparse.ArgumentDefaultsHelpFormatter, argparse.RawDescriptionHelpFormatter
):
    pass


def nonempty_text(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("must not be empty or whitespace")
    return value.strip()


def read_options():
    help_epilog = """\
Capture procedure
  The meter warms up with OUT enabled, then calibrates before each repeat. Each repeat
  powers the DUT from OUT, starts acquisition after --trigger-delay-ms, saves raw samples,
  and generates per-repeat and cumulative reports. Calibration or stream resynchronization
  during acquisition invalidates that repeat; its raw data are retained.

Measurement notes
  --voltage configures STLINK OUT and is used to estimate energy; voltage is not sampled
  independently. Startup peaks are sampled values, so --hz and --trigger-delay-ms affect
  which transients are recorded. Avoid other power sources unless they are part of the test;
  record DUT, firmware, wiring and USB conditions with --notes.

Documentation in the source checkout: docs/methodology.md, docs/outputs.md,
docs/interpretation.md. For all capture options, run: stlink-measure capture -h

Examples
  stlink-measure ports
  stlink-measure capture --port COM18 --name pico_empty --repeats 10 --seconds 30 --hz 1000
  stlink-measure analyze --root results/pico_empty_20261205_120000_123456 --from-s 2 --to-s 30
"""
    parser = MeasurementParser(
        prog="stlink-measure",
        description=(
            "Capture current from an STLINK-V3PWR-powered device, analyze saved sessions, "
            "or generate synthetic demo data."
        ),
        epilog=help_epilog,
        formatter_class=MeasurementHelpFormatter,
    )
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser(
        "ports",
        help="List serial ports; select STLINK SMU, not the debug UART.",
        description="List serial ports so you can select the STLINK-V3PWR SMU interface.",
    )
    capture = sub.add_parser(
        "capture",
        help="Capture an automated series of measurements.",
        description=(
            "Warm up and calibrate the meter, then capture independent repeats from the "
            "powered DUT. Raw samples and reports are saved under the output directory."
        ),
        formatter_class=MeasurementHelpFormatter,
        epilog=(
            "For procedure, wiring examples and calibration details, see docs/methodology.md.\n"
            "For result files, see docs/outputs.md.\n\n"
            "Examples\n"
            "  stlink-measure capture --port COM18 --name pico_empty --repeats 10 --seconds 30\n"
            "  stlink-measure capture --port COM18 --name pico_startup --hz 10000 "
            "--trigger-delay-ms 0\n"
            "  stlink-measure capture --port COM18 --name pico_test --controller path\\to\\controller.py"
        ),
    )
    capture.add_argument(
        "--port", required=True, help="STLINK-V3PWR SMU serial port (not the DUT debug UART)."
    )
    capture.add_argument(
        "--name", required=True, type=nonempty_text, help=REQUIRED_REASONS["--name"]
    )
    capture.add_argument("--repeats", type=int, default=10, help="Number of independent captures.")
    capture.add_argument(
        "--exact-name",
        action="store_true",
        help="Use --name as the session directory without appending another timestamp (HIL).",
    )
    capture.add_argument(
        "--seconds", type=float, default=100, help="Acquisition duration for each repeat."
    )
    capture.add_argument(
        "--hz",
        type=int,
        choices=RATES,
        default=1000,
        help="Sample rate; short transients may be missed between samples.",
    )
    capture.add_argument(
        "--trigger-delay-ms",
        type=int,
        default=0,
        help="Delay between target power-on and acquisition, in milliseconds.",
    )
    capture.add_argument(
        "--voltage",
        type=float,
        default=3.3,
        help="STLINK OUT voltage; also assumed when estimating energy.",
    )
    capture.add_argument(
        "--off-seconds",
        type=float,
        default=DEFAULT_OFF_SECONDS,
        help="Time with OUT off before each repeat.",
    )
    capture.add_argument(
        "--warmup-seconds",
        type=float,
        default=180,
        help="Warm up with OUT enabled before the series; 0 skips. The target runs during warm-up.",
    )
    capture.add_argument(
        "--out", default="results", help="Parent directory for the session output."
    )
    capture.add_argument(
        "--controller",
        help="Python script to run during each acquisition; stopped automatically when capture ends.",
    )
    capture.add_argument(
        "--notes",
        default="",
        type=str.strip,
        help="Optional board, firmware and measurement notes saved with the results.",
    )
    analysis = sub.add_parser(
        "analyze",
        help="Reanalyze saved CSV data without connecting to the device.",
        description=(
            "Regenerate plots and statistics from a saved session. The start of the selected "
            "time range is included; its end is excluded. Source samples are preserved."
        ),
        formatter_class=MeasurementHelpFormatter,
    )
    analysis.add_argument("--root", default="results", help="Session directory to analyze.")
    analysis.add_argument(
        "--from-s", type=float, default=0, help="Inclusive start time in seconds."
    )
    analysis.add_argument(
        "--to-s", type=float, help="Exclusive end time in seconds; omit for the full capture."
    )
    simulation = sub.add_parser(
        "demo",
        help="Generate clearly labeled synthetic data.",
        description="Create sample reports without connecting to an STLINK or DUT.",
        formatter_class=MeasurementHelpFormatter,
    )
    simulation.add_argument("--out", default="demo_results", help="Output directory for demo data.")
    return parser.parse_args()
