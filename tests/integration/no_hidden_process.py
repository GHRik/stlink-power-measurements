"""Verify that installing our wheel adds only the project and leaves no running processes."""

import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import venv
from zipfile import ZipFile

from no_hanging_resources import require_isolated_processes, require_no_processes


def distributions(python):
    names = json.loads(
        subprocess.check_output(
            [
                str(python),
                "-I",
                "-c",
                "import importlib.metadata as m, json; "
                "print(json.dumps([d.metadata['Name'] for d in m.distributions()]))",
            ],
            text=True,
            timeout=30,
        )
    )
    return {re.sub(r"[-_.]+", "-", name).lower() for name in names}


def check_wheel(wheel):
    with ZipFile(wheel) as archive:
        hooks = [
            member
            for member in map(PurePosixPath, archive.namelist())
            if member.suffix == ".pth" or member.name in {"sitecustomize.py", "usercustomize.py"}
        ]
    if hooks:
        raise RuntimeError(f"Unexpected Python startup files in the wheel: {hooks}")


def main(wheel):
    require_isolated_processes()
    check_wheel(wheel)
    with TemporaryDirectory(prefix="stlink-install-check-") as directory:
        environment = Path(directory) / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        python = environment / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        before = distributions(python)
        subprocess.run(
            [
                str(python),
                "-I",
                "-m",
                "pip",
                "--isolated",
                "--disable-pip-version-check",
                "install",
                "--no-index",
                "--no-deps",
                wheel,
            ],
            check=True,
            timeout=90,
        )
        after = distributions(python)
        expected = before | {"stlink-power-measurements"}
        if after != expected:
            raise RuntimeError(
                f"Unexpected installed distributions: added {sorted(after - expected)}, "
                f"missing {sorted(expected - after)}"
            )
        require_no_processes("Wheel installation")


if __name__ == "__main__":
    main(sys.argv[1])
