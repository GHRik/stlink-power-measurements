"""Arduino compile and upload command."""

import argparse

from src.hardware.uploader import default_arduino_cli, load_profiles, upload


def main(argv=None):
    profiles = load_profiles()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", choices=profiles, help="Board configuration profile")
    parser.add_argument("port", help="Board upload port, e.g. COM22 (not STLINK)")
    parser.add_argument("sketch", help="Local .ino file or sketch directory")
    parser.add_argument(
        "--cli",
        default=default_arduino_cli(),
        help="Arduino CLI executable; default: ARDUINO_CLI, PATH or Arduino IDE bundle",
    )
    args = parser.parse_args(argv)
    return upload(args.board, args.port, args.sketch, args.cli)


if __name__ == "__main__":
    raise SystemExit(main())
