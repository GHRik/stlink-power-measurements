"""Capture startup and session ownership, without serial or plotting dependencies."""

import argparse
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from src.cli import stlink_measure
from tests.fakes import FakeDevice


class CaptureStartTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.out = Path(temporary.name)
        self.settings = argparse.Namespace(
            port="FAKE",
            name="test",
            out=temporary.name,
            repeats=1,
            seconds=1,
            hz=10,
            voltage=3.3,
            off_seconds=1,
            warmup_seconds=0,
            notes="",
        )

    def test_failed_open_leaves_no_session(self):
        error = OSError("Port unavailable")
        with (
            patch.object(stlink_measure, "Device", side_effect=error),
            self.assertRaises(OSError) as caught,
        ):
            stlink_measure.run_experiment(self.settings)
        self.assertIs(caught.exception, error)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_wrong_meter_is_closed_without_leaving_a_session(self):
        device = FakeDevice([])
        device.close = Mock()
        with (
            patch.object(stlink_measure, "Device", return_value=device),
            self.assertRaisesRegex(RuntimeError, "not an STLINK-V3PWR"),
        ):
            stlink_measure.run_experiment(self.settings)
        device.close.assert_called_once_with()
        self.assertEqual(list(self.out.iterdir()), [])

    def test_existing_session_is_rejected_before_opening_the_port(self):
        self.settings.exact_name = True
        session = self.out / self.settings.name
        session.mkdir()
        with patch.object(stlink_measure, "Device") as device, self.assertRaises(FileExistsError):
            stlink_measure.run_experiment(self.settings)
        device.assert_not_called()
        self.assertTrue(session.is_dir())

    def test_failed_open_keeps_files_and_the_original_error(self):
        self.settings.exact_name = True
        marker = self.out / self.settings.name / "notes.txt"

        def busy(port):
            marker.write_text("Keep this")
            raise OSError("Port busy")

        with (
            patch.object(stlink_measure, "Device", side_effect=busy),
            self.assertRaisesRegex(OSError, "Port busy"),
        ):
            stlink_measure.run_experiment(self.settings)
        self.assertEqual(marker.read_text(), "Keep this")
