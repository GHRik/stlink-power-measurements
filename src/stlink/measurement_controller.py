"""Run an optional user script alongside one acquisition."""

import os
from pathlib import Path
import select
import subprocess
import sys
import time
import signal

if os.name == "nt":
    from .windows_controller_job import ControllerJob


class MeasurementController:
    def __init__(self, script, directory, seconds):
        self.script = Path(script).resolve()
        self.directory = Path(directory).resolve()
        self.seconds = seconds
        self.stop_file = self.directory / "controller.stop"
        self.process = None
        self.log = None
        self.started = None
        self.outcome = None
        self.job = None
        self.status = None
        self.returncode = None

    def start(self):
        self.stop_file.unlink(missing_ok=True)
        self.outcome = None
        self.returncode = None
        self.started = time.monotonic()
        env = dict(
            os.environ,
            STLINK_RUN_DIR=str(self.directory),
            STLINK_DURATION_S=str(self.seconds),
            STLINK_STOP_FILE=str(self.stop_file),
            STLINK_START_MONOTONIC=str(self.started),
        )
        self.log = (self.directory / "controller.log").open("wb")
        try:
            if os.name == "nt":
                self.job = ControllerJob()
                command = [
                    sys.executable,
                    "-u",
                    str(Path(__file__).with_name("windows_controller_job.py")),
                    self.job.name,
                    str(self.script),
                ]
                self.process = subprocess.Popen(
                    command,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=self.log,
                    stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            else:
                status_read, status_write = os.pipe()
                self.status = os.fdopen(status_read, "rb")
                try:
                    self.process = subprocess.Popen(
                        [
                            sys.executable,
                            "-u",
                            str(Path(__file__).with_name("posix_controller_group.py")),
                            str(status_write),
                            str(self.script),
                        ],
                        env=env,
                        stdin=subprocess.PIPE,
                        stdout=self.log,
                        stderr=subprocess.STDOUT,
                        start_new_session=True,
                        pass_fds=(status_write,),
                    )
                finally:
                    os.close(status_write)
        except BaseException:
            try:
                if self.job is not None:
                    self.job.close()
                    self.job = None
                if self.status is not None:
                    self.status.close()
            finally:
                self.log.close()
            raise

    def check(self):
        try:
            code = self.wait(timeout=0)
        except subprocess.TimeoutExpired:
            return
        if code is not None and code != 0:
            raise RuntimeError(f"Controller exited with code {code}; see controller.log")

    def wait(self, timeout):
        """Wait for the script's result without releasing ownership of its children."""
        if self.status is None:
            return self.process.wait(timeout=timeout)
        if self.returncode is None:
            if not select.select([self.status], [], [], timeout)[0]:
                raise subprocess.TimeoutExpired(self.process.args, timeout)
            result = self.status.readline()
            if not result:
                raise RuntimeError("Controller supervisor exited without reporting a result")
            self.returncode = int(result)
        return self.returncode

    def request_stop(self):
        if self.process is not None:
            self.stop_file.touch()

    def close(self):
        if self.outcome is not None:
            return self.outcome
        if self.process is None:
            return None
        forced = False
        try:
            try:
                self.request_stop()
                try:
                    self.returncode = self.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass
            finally:
                forced = self._terminate_remaining()
                self.process.wait(timeout=10)
            self.outcome = {
                "script": str(self.script),
                "start_monotonic": self.started,
                "returncode": self.returncode
                if self.returncode is not None
                else self.process.returncode,
                "forced_stop": forced,
            }
            return self.outcome
        finally:
            try:
                if self.job is not None:
                    self.job.close()
                    self.job = None
            finally:
                try:
                    if self.status is not None:
                        self.status.close()
                        self.process.stdin.close()
                finally:
                    self.log.close()

    def _terminate_remaining(self):
        if os.name == "nt":
            if self.job is None:
                return False
            if self.job.active():
                self.job.terminate()
                return True
            if self.process.poll() is None:
                self.process.kill()
                return True
            return False
        if self.process.poll() is not None:
            raise RuntimeError("Controller supervisor exited before releasing its process group")
        # The live supervisor reserves this group ID. Never signal a group after
        # its supervisor has already been reaped.
        try:
            remaining = self.returncode is None or self._group_has_workers()
        except BaseException:
            os.killpg(self.process.pid, signal.SIGKILL)
            raise
        if remaining:
            os.killpg(self.process.pid, signal.SIGKILL)
            deadline = time.monotonic() + 5
            while self._group_has_workers():
                if time.monotonic() >= deadline:
                    raise TimeoutError("Controller process group did not become empty")
                time.sleep(0.01)
        else:
            # EOF releases the supervisor only after the group has been checked.
            self.process.stdin.close()
        return remaining

    def _group_has_workers(self):
        table = subprocess.check_output(
            ["ps", "-A", "-o", "pid=", "-o", "pgid=", "-o", "state="],
            text=True,
            timeout=5,
        )
        group = str(self.process.pid)
        return any(
            pid != group and pgid == group and not state.startswith("Z")
            for pid, pgid, state in (line.split() for line in table.splitlines() if line.strip())
        )
