"""Check isolated wheel installation and the processes started by the installed CLI."""

import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import venv
from zipfile import ZipFile

from process_checks import require_isolated_processes, require_no_processes


EXEC = re.compile(r'^execve\("((?:\\.|[^"\\])*)"')
PROCESS_START = re.compile(r"^(?:clone3?|fork|vfork)\(")
RESULT = re.compile(r"\s+=\s+(\d+)$")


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


def check_trace(trace, cli, helpers):
    executed = {}
    children = set()
    errors = []
    for log in sorted(trace.parent.glob(f"{trace.name}.*")):
        pid = int(log.suffix[1:])
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            result = RESULT.search(line)
            if result is None:
                continue
            value = int(result[1])
            if value and PROCESS_START.match(line) and "CLONE_THREAD" not in line:
                children.add(value)
            if value != 0:
                continue
            if line.startswith("execveat("):
                errors.append(f"PID {pid} used an unexpected execveat")
            elif match := EXEC.match(line):
                executable = Path(match[1]).resolve()
                executed.setdefault(pid, []).append(executable)
                if executable != cli and executable not in helpers:
                    errors.append(f"PID {pid} executed {executable}")
    roots = [pid for pid, executables in executed.items() if cli in executables]
    if len(roots) != 1 or roots[0] in children or executed[roots[0]] != [cli]:
        errors.append("Expected exactly one top-level stlink-measure process")
    for pid in sorted(children - executed.keys()):
        errors.append(f"PID {pid} started without executing an expected helper")
    if errors:
        raise RuntimeError("Unexpected CLI process activity: " + "; ".join(errors))
    print(f"Observed only the CLI and allowed helpers: {len(executed)} process(es).", flush=True)


def trace_cli(cli, directory, *args):
    # Matplotlib can run fontconfig to enumerate system fonts on the first run.
    fontconfig = shutil.which("fc-list")
    helpers = {Path(fontconfig).resolve()} if fontconfig else set()
    trace = directory / f"{args[0]}.trace"
    subprocess.run(
        [
            "strace",
            "-ff",
            "-qq",
            "-e",
            "trace=execve,execveat,clone,clone3,fork,vfork",
            "-o",
            str(trace),
            "--",
            str(cli),
            *args,
        ],
        cwd=directory,
        env=dict(os.environ, MPLCONFIGDIR=str(directory / "matplotlib")),
        check=True,
        timeout=120,
    )
    check_trace(trace, cli.resolve(), helpers)
    require_no_processes(f"Installed CLI {args[0]}")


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
                "--find-links",
                str(Path(wheel).parent),
                f"{wheel}[cli]",
            ],
            check=True,
            timeout=90,
        )
        require_no_processes("Offline dependency installation")

        work = Path(directory)
        cli = environment / "bin" / "stlink-measure"
        demo = work / "demo"
        trace_cli(cli, work, "demo", "--out", str(demo))
        trace_cli(cli, work, "analyze", "--root", str(demo / "DEMO_modem"), "--to-s", "10")


if __name__ == "__main__":
    main(sys.argv[1])
