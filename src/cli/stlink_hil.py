"""Run an automated hardware-in-the-loop measurement sequence."""

import argparse
import sys

from src.hil.runner import run


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument(
        "--dry-run", action="store_true", help="Print sequence without hardware access or uploads"
    )
    parser.add_argument("--out", default=None, help="Results directory (default: ./results)")
    args = parser.parse_args(argv)
    return run(args.config, dry_run=args.dry_run, out=args.out)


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
