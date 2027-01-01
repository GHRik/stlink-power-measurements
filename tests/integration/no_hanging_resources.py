"""Check that the installed CLI and a measurement controller leave no live processes."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from src.stlink.measurement_controller import MeasurementController


def require_no_processes(scenario):
    # As PID 1, this script can see every process the command left behind,
    # including descendants that detached from their original parent.
    remaining = []
    for process in Path("/proc").iterdir():
        if not process.name.isdecimal() or process.name == "1":
            continue
        try:
            status = dict(
                line.split(":\t", 1)
                for line in (process / "status").read_text().splitlines()
                if ":\t" in line
            )
        except (FileNotFoundError, ProcessLookupError):
            continue
        if status["State"][0] not in ("Z", "X"):
            remaining.append(f"{process.name} ({status['Name']})")
    if remaining:
        raise RuntimeError(f"{scenario} left running processes: {', '.join(remaining)}")
    print(f"{scenario} left no running processes.", flush=True)


def run_cli(cli, *args):
    subprocess.run([cli, *args], check=True, timeout=120)
    require_no_processes(f"CLI {args[0]}")


def exercise_controller(directory, *, forced):
    """Run a controller and its worker through cooperative or forced cleanup."""
    directory.mkdir()
    if forced:
        (directory / "ignore-stop").write_text("forced stop\n", encoding="utf-8")
    script = directory / "controller.py"
    script.write_text(
        '''import os
from pathlib import Path
import subprocess
import sys

worker = subprocess.Popen([sys.executable, "-c", """
import os
from pathlib import Path
import time

directory = Path(os.environ["STLINK_RUN_DIR"])
ignore_stop = (directory / "ignore-stop").exists()
stop = Path(os.environ["STLINK_STOP_FILE"])
(directory / "controller.ready").write_text("ready", encoding="utf-8")
print("Controller worker started.", flush=True)
while ignore_stop or not stop.exists():
    time.sleep(0.05)
"""])
raise SystemExit(worker.wait(timeout=15))
''',
        encoding="utf-8",
    )
    ready = directory / "controller.ready"
    controller = MeasurementController(script, directory, seconds=1)
    controller.start()
    try:
        deadline = time.monotonic() + 10
        while not ready.exists():
            controller.check()
            if time.monotonic() >= deadline:
                details = (directory / "controller.log").read_text(
                    encoding="utf-8", errors="replace"
                )
                raise RuntimeError(f"Controller did not start: {details}")
            time.sleep(0.05)
    finally:
        outcome = controller.close()
    if outcome["forced_stop"] != forced or (not forced and outcome["returncode"] != 0):
        raise RuntimeError(f"Controller produced an unexpected stop outcome: {outcome}")


def require_output(path):
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"Expected a non-empty output: {path.name}")


def require_no_empty_files(directory, scenario, *, stop_marker=None):
    empty_files = sorted(
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path != stop_marker and path.is_file() and path.stat().st_size == 0
    )
    if empty_files:
        raise RuntimeError(f"{scenario} left empty files: {', '.join(empty_files)}")
    print(f"{scenario} left no unexpected empty files.", flush=True)


def require_isolated_processes():
    if os.getpid() != 1 or Path("/proc/self").resolve() != Path("/proc/1"):
        raise RuntimeError(
            "Run this test as PID 1 in an isolated PID namespace with its own /proc."
        )


def main(cli):
    require_isolated_processes()
    with TemporaryDirectory(prefix="stlink-cleanup-") as temporary:
        directory = Path(temporary)
        demo = directory / "demo"
        session = demo / "DEMO_modem"
        run_cli(cli, "demo", "--out", str(demo))
        require_output(session / "run_001" / "samples.csv")
        require_no_empty_files(demo, "CLI demo")

        plot = session / "statistics_eng.png"
        plot.unlink(missing_ok=True)
        run_cli(cli, "analyze", "--root", str(session), "--from-s", "2", "--to-s", "10")
        require_output(plot)
        require_no_empty_files(demo, "CLI analyze")

        for forced, scenario in ((False, "Cooperative stop"), (True, "Forced stop")):
            run = directory / scenario
            exercise_controller(run, forced=forced)
            require_no_processes(scenario)
            # The controller protocol uses the existence of this marker as the stop signal.
            require_no_empty_files(run, scenario, stop_marker=run / "controller.stop")


if __name__ == "__main__":
    main(sys.argv[1])
