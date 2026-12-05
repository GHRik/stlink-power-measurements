"""Compile and upload a local Arduino sketch using a named board profile."""

import json
import os
from pathlib import Path
import subprocess
import sys
import shutil
import re
from tempfile import TemporaryDirectory


def default_arduino_cli():
    if os.environ.get("ARDUINO_CLI"):
        return os.environ["ARDUINO_CLI"]
    executable = shutil.which("arduino-cli")
    if executable:
        return executable
    # Arduino IDE bundles the CLI without adding it to PATH on Windows.
    for variable, directory in (
        ("LOCALAPPDATA", "Programs/Arduino IDE"),
        ("ProgramFiles", "Arduino IDE"),
        ("ProgramFiles(x86)", "Arduino IDE"),
    ):
        if os.environ.get(variable):
            path = (
                Path(os.environ[variable])
                / directory
                / "resources/app/lib/backend/resources/arduino-cli.exe"
            )
            if path.is_file():
                return str(path)
    return "arduino-cli"


def load_profiles():
    path = Path(__file__).resolve().parents[1] / "cli" / "configuration" / "board_profiles.json"
    return {
        name: fqbn
        for name, fqbn in json.loads(path.read_text(encoding="utf-8-sig")).items()
        if not name.startswith("_")
    }


def run_cli(command):
    """Stream CLI diagnostics and reject fatal uploader errors even on exit code zero."""
    fatal = False
    with subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as process:
        for line in process.stdout:
            print(line, end="", flush=True)
            if re.search(r"\bfatal(?:\s+[\w.-]+)?\s+error\b|\bfailed uploading\b", line, re.I):
                fatal = True
        code = process.wait()
    if fatal and code == 0:
        print(
            "ERROR: Arduino CLI reported a fatal error despite exit code 0. Upload rejected.",
            file=sys.stderr,
            flush=True,
        )
        return 1
    return code


def prepare_sketch(sketch, workspace):
    """Stage a selected .ino file using Arduino CLI's folder/main-file convention."""
    path = Path(sketch).expanduser().resolve()
    if path.suffix.lower() != ".ino" or not path.is_file():
        return str(path)

    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    staged = workspace / path.stem

    def ignore(directory, names):
        ignored = []
        for name in names:
            item = Path(directory) / name
            if item.suffix.lower() == ".ino" or name in {
                ".git",
                ".venv",
                "__pycache__",
                "build",
                "dist",
            }:
                ignored.append(name)
        return ignored

    shutil.copytree(path.parent, staged, ignore=ignore)
    shutil.copy2(path, staged / f"{path.stem}.ino")
    return str(staged)


def upload(board, port, sketch, cli=None):
    profiles = load_profiles()
    if board not in profiles:
        raise ValueError(f"Unknown board profile: {board!r}")
    cli = cli or default_arduino_cli()
    # Keep the selected source unchanged and stage a CLI-compatible sketch directory.
    with TemporaryDirectory(prefix="arduino_upload_") as workspace:
        workspace = Path(workspace)
        build = workspace / "build"
        build.mkdir()
        sketch = prepare_sketch(sketch, workspace / "sketches")
        code = run_cli(
            [
                cli,
                "compile",
                "--verbose",
                "--fqbn",
                profiles[board],
                "--build-path",
                str(build),
                sketch,
            ]
        )
        if code:
            return code
        return run_cli(
            [
                cli,
                "upload",
                "--verbose",
                "--fqbn",
                profiles[board],
                "--port",
                port,
                "--input-dir",
                str(build),
                sketch,
            ]
        )
