"""Own a controller's process group until the measurement process releases it."""

import os
import subprocess
import sys


def main(status_fd, script):
    with os.fdopen(int(status_fd), "w", encoding="ascii") as status:
        try:
            process = subprocess.Popen([sys.executable, "-u", script], stdin=subprocess.DEVNULL)
            code = process.wait()
        except Exception as error:
            print(f"Could not run controller: {error}", file=sys.stderr, flush=True)
            code = 1
        print(code, file=status, flush=True)
    # Keep the group ID reserved even after the controller script has exited.
    sys.stdin.buffer.read(1)


if __name__ == "__main__":
    main(*sys.argv[1:])
