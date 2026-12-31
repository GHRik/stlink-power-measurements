"""Run an automated hardware-in-the-loop measurement sequence."""

import argparse
import sys

from src.hil.runner import run


class HilHelpFormatter(argparse.RawDescriptionHelpFormatter):
    pass


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="stlink-hil",
        description=(
            "Upload and measure one or more DUTs using the configured USB hub, relay controller "
            "and STLINK-V3PWR."
        ),
        formatter_class=HilHelpFormatter,
        epilog="""\
Configuration
  Start with src/cli/configuration/config.example.jsonc. Copy it to
  src/cli/configuration/config.local.jsonc, edit the COM ports, hub serial, board profiles
  and per-board sketch paths. Sketch paths are relative to the config file. Run the commands
  below from the repository root.
  The JSONC file documents each field; detailed guidance is in src/hil/README.md.

Examples
  Copy-Item src/cli/configuration/config.example.jsonc src/cli/configuration/config.local.jsonc
  stlink-hil --config src/cli/configuration/config.local.jsonc --dry-run
  stlink-hil --config src/cli/configuration/config.local.jsonc
  stlink-hil --config src/cli/configuration/config.local.jsonc --out results/my_batch
""",
    )
    parser.add_argument(
        "--config",
        required=True,
        metavar="PATH",
        help="Path to the HIL JSON/JSONC configuration file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate the config and print the sequence without hardware access or uploads.",
    )
    parser.add_argument(
        "--out",
        default=None,
        metavar="DIR",
        help="Parent directory for automation logs and measurements (default: repository results/).",
    )
    parser.add_argument(
        "-gi",
        "--galvanic-isolation",
        action="store_true",
        help="Confirm that the DUT USB connection is galvanically isolated and skip the prompt.",
    )
    args = parser.parse_args(argv)
    return run(
        args.config, dry_run=args.dry_run, out=args.out, galvanic_isolation=args.galvanic_isolation
    )


def cli():
    try:
        return main()
    except KeyboardInterrupt:
        print("Interrupted; cleanup attempted.", file=sys.stderr)
        return 130
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(cli())
