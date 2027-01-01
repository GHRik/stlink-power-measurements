"""Verify capture startup failure without connected hardware."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class CaptureStartTests(unittest.TestCase):
    def test_missing_serial_port_does_not_create_session(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "results"
            output.mkdir()
            capture = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.cli.stlink_measure",
                    "capture",
                    "--port",
                    str(root / "missing-serial-port"),
                    "--name",
                    "missing-port",
                    "--repeats",
                    "1",
                    "--seconds",
                    "1",
                    "--out",
                    str(output),
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(capture.returncode, 1, capture.stdout + capture.stderr)
            self.assertIn("could not open port", capture.stderr.lower())
            self.assertEqual(list(output.iterdir()), [])
