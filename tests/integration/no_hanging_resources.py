"""Check that the installed CLI and a measurement controller leave no live processes."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from process_checks import RemainingProcesses, require_isolated_processes, require_no_processes
from runtime_scenarios import hil_config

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


def exercise_workers(directory):
    temporary = directory / "worker-tmp"
    temporary.mkdir()
    env = dict(os.environ, TMPDIR=str(temporary))
    subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "tests.gui.desktop.backend.test_gui_capture.CaptureProcessTests.test_stop_runs_worker_cleanup_without_hardware",
            "tests.gui.desktop.backend.test_gui_capture.CaptureProcessTests.test_worker_exception_removes_event_directory",
            "tests.gui.desktop.backend.test_gui_capture.CaptureProcessTests.test_window_close_stops_capture_and_its_controller",
            "tests.hil.test_runner.AutomationTests.test_gui_stop_waits_for_measurement_cleanup",
            "tests.hil.test_runner.AutomationTests.test_subprocess_failure_stops_sequence",
            "tests.hil.test_runner.AutomationTests.test_subprocess_timeout_terminates_process",
            "tests.stlink.test_measurement_controller.ControllerTests.test_controller_exit_does_not_leave_its_worker_running",
            "tests.stlink.test_measurement_controller.ControllerTests.test_device_close_releases_serial_after_command_failure_or_interruption",
        ],
        env=env,
        check=True,
        timeout=120,
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "src.gui.desktop.backend.hil_worker",
            json.dumps(hil_config(directory)),
            "--dry-run",
        ],
        env=env,
        check=True,
        timeout=30,
    )
    invalid = subprocess.run(
        [sys.executable, "-m", "src.gui.desktop.backend.hil_worker", "{}", "--dry-run"],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if invalid.returncode != 1 or "ERROR:" not in invalid.stderr:
        raise RuntimeError(f"Expected HIL config validation to fail: {invalid.stderr}")
    require_no_processes("GUI capture and HIL workers")
    leftovers = list(temporary.iterdir())
    if leftovers:
        raise RuntimeError(f"Workers left temporary files: {leftovers}")


def main(cli):
    require_isolated_processes()
    probe = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"])
    try:
        try:
            require_no_processes("Leftover subprocess negative control")
        except RemainingProcesses as error:
            if f"{probe.pid} (" not in str(error):
                raise
        else:
            raise RuntimeError("The live negative-control subprocess was not detected")
    finally:
        probe.terminate()
        probe.wait(timeout=5)
    require_no_processes("Negative-control cleanup")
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

        failed = directory / "failed-capture"
        failed.mkdir()
        result = subprocess.run(
            [
                cli,
                "capture",
                "--port",
                "/dev/stlink-no-such-port",
                "--name",
                "missing",
                "--repeats",
                "1",
                "--seconds",
                "1",
                "--out",
                str(failed),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 1 or "could not open port" not in result.stderr.lower():
            raise RuntimeError(
                f"Expected serial-open failure, got {result.returncode}: {result.stderr}"
            )
        if list(failed.iterdir()):
            raise RuntimeError("Failed capture left a session directory")
        require_no_processes("Failed serial open")

        exercise_workers(directory)
        for forced, scenario in ((False, "Cooperative stop"), (True, "Forced stop")):
            run = directory / scenario
            exercise_controller(run, forced=forced)
            require_no_processes(scenario)
            # The controller protocol uses the existence of this marker as the stop signal.
            require_no_empty_files(run, scenario, stop_marker=run / "controller.stop")


if __name__ == "__main__":
    main(sys.argv[1])
