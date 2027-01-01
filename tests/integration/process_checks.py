"""Check process cleanup in an isolated Linux PID namespace."""

import os
from pathlib import Path


class RemainingProcesses(RuntimeError):
    """The isolated scenario exited with live descendants."""


def require_isolated_processes():
    if os.getpid() != 1 or Path("/proc/self").resolve() != Path("/proc/1"):
        raise RuntimeError(
            "Run this test as PID 1 in an isolated PID namespace with its own /proc."
        )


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
        raise RemainingProcesses(f"{scenario} left running processes: {', '.join(remaining)}")
    print(f"{scenario} left no running processes.", flush=True)
