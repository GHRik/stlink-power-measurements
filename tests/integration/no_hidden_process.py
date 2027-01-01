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
from runtime_scenarios import hil_config, require_output


EXEC = re.compile(r'^execve\("((?:\\.|[^"\\])*)"')
PROCESS_START = re.compile(r"^(?:clone3?|fork|vfork)\(")
RESULT = re.compile(r"\s+=\s+(\d+)$")


class UnexpectedProcess(RuntimeError):
    pass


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
    cli = cli.resolve()
    executed = {}
    children = set()
    errors = []
    logs = sorted(trace.parent.glob(f"{trace.name}.*"))
    if not logs:
        raise RuntimeError(f"No process traces were produced for {trace.name}")
    for log in logs:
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
        raise RuntimeError("Expected exactly one trace of the top-level executable")
    for pid in sorted(children - executed.keys()):
        errors.append(f"PID {pid} started without executing an expected helper")
    if errors:
        raise UnexpectedProcess("Unexpected process activity: " + "; ".join(errors))
    print(f"Observed only the CLI and allowed helpers: {len(executed)} process(es).", flush=True)


def trace_cli(cli, directory, label, *args, allow_fontconfig=False, unexpected=None):
    # Matplotlib can run fontconfig to enumerate system fonts on the first run.
    fontconfig = shutil.which("fc-list")
    helpers = {Path(fontconfig).resolve()} if allow_fontconfig and fontconfig else set()
    trace = directory / f"{label}.trace"
    result = subprocess.run(
        [
            "strace",
            "-ff",
            "-qq",
            "--seccomp-bpf",
            "-e",
            "trace=execve,execveat,clone,clone3,fork,vfork",
            "-o",
            str(trace),
            "--",
            str(cli),
            *args,
        ],
        cwd=directory,
        env=dict(
            os.environ,
            MPLCONFIGDIR=str(directory / "matplotlib"),
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="1",
        ),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode:
        raise RuntimeError(f"{label} exited with {result.returncode}: {result.stderr}")
    try:
        check_trace(trace, cli, helpers)
    except UnexpectedProcess as error:
        if unexpected is None or unexpected not in str(error):
            raise
        print(f"Negative control detected: {error}", flush=True)
    else:
        if unexpected is not None:
            raise RuntimeError(f"Negative control was not detected: {unexpected}")
    require_no_processes(label)
    return result.stdout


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
        unexpected_tool = str(Path("/usr/bin/true").resolve(strict=True))
        trace_cli(
            python,
            work,
            "unexpected-executable",
            "-c",
            "import subprocess, sys; subprocess.run([sys.argv[1]], check=True)",
            unexpected_tool,
            unexpected=unexpected_tool,
        )
        trace_cli(
            python,
            work,
            "unexpected-fork",
            "-c",
            "import os; pid=os.fork(); os._exit(0) if pid == 0 else os.waitpid(pid, 0)",
            unexpected="started without executing",
        )
        cli = environment / "bin" / "stlink-measure"
        demo = work / "demo"
        trace_cli(cli, work, "demo", "demo", "--out", str(demo), allow_fontconfig=True)
        session = demo / "DEMO_modem"
        require_output(session / "run_001/samples.csv")
        plot = session / "statistics_eng.png"
        plot.unlink(missing_ok=True)
        trace_cli(
            cli,
            work,
            "analyze",
            "analyze",
            "--root",
            str(session),
            "--to-s",
            "10",
            allow_fontconfig=True,
        )
        require_output(plot)
        config = work / "hil.json"
        config.write_text(json.dumps(hil_config(work)), encoding="utf-8")
        dry_run = trace_cli(
            environment / "bin" / "stlink-hil",
            work,
            "hil-dry-run",
            "--config",
            str(config),
            "--dry-run",
        )
        if "confirm physical DUT hub disconnection" not in dry_run:
            raise RuntimeError("HIL dry-run did not reach the simulated disconnect step")


if __name__ == "__main__":
    main(sys.argv[1])
