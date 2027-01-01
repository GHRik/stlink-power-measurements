"""Verify offline scenarios and reject observed IP connection/send attempts."""

import os
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

from runtime_scenarios import exercise_cli


IP_ATTEMPT = re.compile(
    r"^(?:connect|sendto|sendmsg|sendmmsg)\(.*\bsa_family=AF_INET6?\b.*$",
    re.MULTILINE,
)


def network_trace(trace):
    logs = sorted(trace.parent.glob(f"{trace.name}.*"))
    if not logs:
        raise RuntimeError(f"No network traces were produced for {trace.name}")
    combined = "\n".join(log.read_text(encoding="utf-8", errors="replace") for log in logs)
    if not re.search(r"^execve\(.*\)\s+= 0$", combined, re.MULTILINE):
        raise RuntimeError(f"No successful executable startup in trace {trace.name}")
    return [match[0] for match in IP_ATTEMPT.finditer(combined)]


def require_success(result, command):
    if result.returncode:
        raise RuntimeError(
            f"Offline command {list(map(str, command))!r} exited with {result.returncode}\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )


def main(measure, hil):
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("Expected an isolated network namespace with only loopback")
    with TemporaryDirectory(prefix="stlink-offline-") as temporary:
        directory = Path(temporary)
        sequence = 0

        def traced(command):
            nonlocal sequence
            sequence += 1
            trace = directory / f"network-{sequence}"
            result = subprocess.run(
                [
                    "strace",
                    "-ff",
                    "-qq",
                    "--seccomp-bpf",
                    "-e",
                    "trace=%network,execve",
                    "-o",
                    str(trace),
                    "--",
                    *map(str, command),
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
            require_success(result, command)
            return result, network_trace(trace)

        # Reserved documentation IP, in a namespace with no external interface.
        _, attempts = traced(
            [
                sys.executable,
                "-c",
                "import socket; s=socket.socket(); assert s.connect_ex(('192.0.2.1', 9)) != 0; s.close()",
            ]
        )
        if not attempts or "192.0.2.1" not in attempts[0]:
            raise RuntimeError("Negative-control IP connection was missing from the trace")

        def run(command):
            result, attempts = traced(command)
            if attempts:
                raise RuntimeError(f"Unexpected IP connection/send attempts: {attempts}")
            print(f"{Path(command[0]).name} {command[1]}: offline, no IP attempts", flush=True)
            return result

        exercise_cli(run, measure, hil, directory)
        run([sys.executable, Path(__file__).with_name("runtime_scenarios.py").resolve()])


if __name__ == "__main__":
    main(*sys.argv[1:])
