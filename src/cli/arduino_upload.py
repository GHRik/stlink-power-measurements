"""Arduino compile and upload command."""

import argparse

from src.hardware.uploader import default_arduino_cli, load_profiles, upload


class UploadHelpFormatter(
    argparse.ArgumentDefaultsHelpFormatter, argparse.RawDescriptionHelpFormatter
):
    pass


def main(argv=None):
    profiles = load_profiles()
    profile_descriptions = "\n".join(f"  {name}: {fqbn}" for name, fqbn in profiles.items())
    parser = argparse.ArgumentParser(
        prog="arduino-upload",
        description=(
            "Compile a local Arduino sketch with a named board profile, then upload it to "
            "the DUT. Uses Arduino CLI and streams its build/upload output."
        ),
        formatter_class=UploadHelpFormatter,
        epilog=f"""\
Available profiles
{profile_descriptions}

Profiles and cores
  Board profiles map a short name to an Arduino FQBN and are stored in
  src/cli/configuration/board_profiles.json. Install the matching Arduino core before use.
  This command does not install cores or board packages.
  Find installed cores with: arduino-cli core list
  Find board FQBNs with: arduino-cli board listall

Sketch files
  Pass either a sketch directory or one .ino file. For a selected .ino file, the uploader
  creates a temporary Arduino CLI-compatible sketch directory, copies companion non-.ino
  files, and uses the selected file as the sketch's main .ino. The original source is unchanged.

Arduino CLI lookup
  Uses ARDUINO_CLI when set, then arduino-cli on PATH, then the Arduino IDE bundle on Windows.
  Override the executable with --cli.
  Arduino CLI output is streamed to the terminal; its failure status is returned to the caller.

Examples
  arduino-upload nodemcu COM22 firmware/nodemcu_led_cycles/00_no_code.ino
  arduino-upload raspberrypico2W COM30 path/to/sketch.ino
  arduino-upload nodemcu COM22 path/to/sketch.ino --cli C:\\tools\\arduino-cli.exe

See src/cli/README.md and src/cli/configuration/README.md in the repository checkout.
""",
    )
    parser.add_argument(
        "board",
        choices=profiles,
        metavar="BOARD_PROFILE",
        help="Profile key from board_profiles.json; choices: " + ", ".join(profiles),
    )
    parser.add_argument(
        "port",
        metavar="PORT",
        help="DUT bootloader/serial upload port, e.g. COM22; do not use the STLINK SMU port.",
    )
    parser.add_argument(
        "sketch",
        metavar="SKETCH",
        help="Local .ino file or Arduino sketch directory containing its main .ino file.",
    )
    parser.add_argument(
        "--cli",
        default=default_arduino_cli(),
        metavar="PATH",
        help="Arduino CLI executable; default lookup uses ARDUINO_CLI, PATH, then Arduino IDE.",
    )
    args = parser.parse_args(argv)
    return upload(args.board, args.port, args.sketch, args.cli)


if __name__ == "__main__":
    raise SystemExit(main())
