"""Run the backend and frontend test suites from the repository root."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    commands = [
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests/backend",
            "-t",
            ".",
            "-v",
        ],
        ["node", "scripts/run_frontend_tests.cjs"],
    ]
    for command in commands:
        try:
            result = subprocess.run(command, cwd=ROOT, check=False)
        except FileNotFoundError as error:
            print(
                f"Required test executable not found: {command[0]} ({error})",
                file=sys.stderr,
            )
            return 2
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
