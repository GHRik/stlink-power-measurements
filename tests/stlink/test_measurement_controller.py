import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from src.stlink.measurement_controller import MeasurementController
from src.stlink import stlink_protocol
from tests.fakes import FakeDevice


class ControllerTests(unittest.TestCase):
    def test_device_close_releases_serial_after_command_failure_or_interruption(self):
        for error in (OSError("serial disconnected"), KeyboardInterrupt()):
            with self.subTest(error=type(error).__name__), patch("serial.Serial") as serial:
                device = stlink_protocol.Device("test")
                with patch.object(device, "command", side_effect=error):
                    if isinstance(error, KeyboardInterrupt):
                        with self.assertRaises(KeyboardInterrupt):
                            device.close()
                    else:
                        device.close()
                serial.return_value.close.assert_called_once_with()

    def test_controller_exit_does_not_leave_its_worker_running(self):
        worker_code = """from pathlib import Path
import time

Path("ready").touch()
deadline = time.monotonic() + 8
while not Path("probe").exists() and time.monotonic() < deadline:
    time.sleep(0.01)
if Path("probe").exists():
    Path("survived").touch()
"""
        for returncode in (0, 7):
            with self.subTest(returncode=returncode), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                script = root / "controller.py"
                script.write_text(
                    "from pathlib import Path\nimport subprocess, sys, time\n"
                    f"subprocess.Popen([sys.executable, '-c', {worker_code!r}], cwd=Path(__file__).parent)\n"
                    "while not Path(__file__).with_name('ready').exists(): time.sleep(0.01)\n"
                    f"raise SystemExit({returncode})\n",
                    encoding="utf-8",
                )
                controller = MeasurementController(script, root, 1)
                controller.start()
                try:
                    self.assertEqual(controller.wait(timeout=5), returncode)
                    self.assertEqual(controller.close()["returncode"], returncode)
                finally:
                    # A leaked worker answers the probe and exits so a failed test can clean up.
                    (root / "probe").touch()
                    deadline = time.monotonic() + 0.7
                    while not (root / "survived").exists() and time.monotonic() < deadline:
                        time.sleep(0.01)
                self.assertFalse((root / "survived").exists(), "controller worker survived close()")

    def test_example_process_records_events_and_stops(self):
        with tempfile.TemporaryDirectory(prefix="controller test ") as folder:
            root = Path(folder)
            controller = MeasurementController(
                Path(__file__).resolve().parents[2] / "src/controllers/example.py",
                root,
                10,
            )
            controller.start()
            try:
                deadline = time.monotonic() + 5
                events = root / "controller_events.csv"
                while not events.exists() or len(events.read_text().splitlines()) < 3:
                    controller.check()
                    if time.monotonic() > deadline:
                        self.fail("Example controller did not produce events")
                    time.sleep(0.02)
            finally:
                outcome = controller.close()
            self.assertEqual(outcome["returncode"], 0)
            self.assertFalse(outcome["forced_stop"])
            with events.open(encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(rows[0]["event"], "started")
            self.assertEqual(rows[-1]["event"], "stopped")
            self.assertIn("tick", [row["event"] for row in rows])

    def test_uncooperative_process_is_killed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = root / "uncooperative.py"
            script.write_text("import time\ntime.sleep(60)\n")
            controller = MeasurementController(script, root, 1)
            unrelated = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"])
            try:
                controller.start()
                outcome = controller.close()
                self.assertTrue(outcome["forced_stop"])
                self.assertIsNotNone(controller.process.poll())
                self.assertIsNone(unrelated.poll())
            finally:
                unrelated.terminate()
                unrelated.wait(timeout=5)

    def test_failed_process_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = root / "failed.py"
            script.write_text("raise RuntimeError('test failure')\n")
            controller = MeasurementController(script, root, 1)
            controller.start()
            controller.wait(timeout=5)
            try:
                with self.assertRaisesRegex(RuntimeError, "Controller exited"):
                    controller.check()
            finally:
                outcome = controller.close()
            self.assertNotEqual(outcome["returncode"], 0)
            self.assertIn("test failure", (root / "controller.log").read_text())

    def test_capture_lifecycle_and_interruption(self):
        for interruption in (False, True):
            with (
                self.subTest(interruption=interruption),
                tempfile.TemporaryDirectory() as folder,
            ):
                device = FakeDevice([b"ack start\r\n"] + [b"1000-05\r\n"] * 10 + [b"end\r\n"])
                args = argparse.Namespace(
                    seconds=0.1,
                    hz=100,
                    name="test",
                    voltage=3.3,
                    off_seconds=1,
                    notes="fake",
                    controller="example.py",
                )
                path = Path(folder) / "repeat"
                with (
                    patch.object(stlink_protocol, "MeasurementController") as factory,
                    patch.object(stlink_protocol.time, "sleep"),
                ):
                    controller = factory.return_value
                    controller.process = None

                    def start():
                        commands = [event["tx"] for event in device.events]
                        self.assertIn("calib", commands)
                        self.assertEqual(commands[-1], "start")
                        controller.process = object()

                    controller.start.side_effect = start
                    controller.close.return_value = {
                        "returncode": 0,
                        "forced_stop": False,
                    }
                    if interruption:
                        controller.check.side_effect = KeyboardInterrupt
                    original_send = device.send

                    def send(command):
                        if command == "stop":
                            controller.request_stop.assert_called()
                        return original_send(command)

                    device.send = send
                    if interruption:
                        with self.assertRaises(KeyboardInterrupt):
                            stlink_protocol.capture_one(device, path, args, {}, 1)
                    else:
                        stlink_protocol.capture_one(device, path, args, {}, 1)
                    controller.start.assert_called_once()
                    controller.close.assert_called_once()
                metadata = json.loads((path / "metadata.json").read_text())
                self.assertEqual(metadata["status"], "invalid" if interruption else "valid")

    def test_calibration_failure_does_not_start_controller(self):
        with tempfile.TemporaryDirectory() as folder:
            device = FakeDevice([])
            original = device.command
            device.command = lambda command, **kw: (
                "error calib" if command == "calib" else original(command, **kw)
            )
            args = argparse.Namespace(
                seconds=0.1,
                hz=100,
                name="test",
                voltage=3.3,
                off_seconds=1,
                notes="fake",
                controller="example.py",
            )
            with (
                patch.object(stlink_protocol, "MeasurementController") as factory,
                patch.object(stlink_protocol.time, "sleep"),
            ):
                factory.return_value.close.return_value = None
                with self.assertRaises(RuntimeError):
                    stlink_protocol.capture_one(device, Path(folder) / "repeat", args, {}, 1)
                factory.return_value.start.assert_not_called()


if __name__ == "__main__":
    unittest.main()
