"""Check that the installed CLI and a measurement controller leave no live processes."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from process_checks import require_isolated_processes, require_no_processes

from src.stlink.measurement_controller import MeasurementController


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
