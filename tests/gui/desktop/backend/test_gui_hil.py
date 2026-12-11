"""GUI configuration round-trip through the real HIL runner, without hardware."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

from src.gui.desktop.backend.api import DesktopApi
from src.gui.desktop.backend.capture import CaptureProcess
from src.gui.desktop.backend.hil_configuration import hil_configuration
from src.hil import runner as run


def gui_configuration():
    sketch = str(run.ROOT / "firmware/nodemcu_led_cycles/00_no_code.ino")
    return dict(
        port="COM18",
        name="energy_test",
        description="NodeMCU test",
        repeats="10",
        seconds="100",
        hz="1000",
        trigger_delay_ms="0",
        voltage="3.3",
        warmup_seconds="180",
        controller="C:/scripts/control.py",
        hub=dict(driver="ykush", serial="TEST123"),
        relay=dict(driver="numato", port="COM19"),
        boards=[
            dict(
                upload_profile="nodemcu",
                sketch=sketch,
                com="COM22",
                ykush_usb_port=3,
                relay=3,
            ),
            dict(
                upload_profile="nodemcu",
                sketch=sketch,
                com="COM23",
                ykush_usb_port=1,
                relay=0,
            ),
        ],
    )


class HilGuiTests(unittest.TestCase):
    @patch("src.gui.desktop.backend.api.disconnect_hub_dialog")
    def test_disconnect_confirmation_uses_attention_dialog(self, dialog):
        api = DesktopApi.__new__(DesktopApi)
        api._picker, api._capture = Mock(), Mock()
        api._capture.status.return_value = dict(
            stopping=False,
            events=[
                dict(
                    type="confirmation",
                    request_id="hub-check",
                    message="Disconnect hub",
                )
            ],
        )
        api._skip_hil_disconnect_warning = False
        for accepted in (True, False):
            dialog.return_value = (accepted, False)
            api._capture.reset_mock()
            api.capture_status(12)
            if accepted:
                api._capture.confirm.assert_called_once_with("hub-check")
                api._capture.stop.assert_not_called()
            else:
                api._capture.stop.assert_called_once()
                api._capture.confirm.assert_not_called()
        dialog.assert_called_with(api._picker._window)

    @patch("src.gui.desktop.backend.api.disconnect_hub_dialog", return_value=(True, True))
    def test_disconnect_warning_can_be_suppressed_for_gui_run(self, dialog):
        api = DesktopApi.__new__(DesktopApi)
        api._picker, api._capture = Mock(), Mock()
        api._skip_hil_disconnect_warning = False
        event = dict(type="confirmation", request_id="hub-check", message="Disconnect hub")
        api._capture.status.return_value = dict(stopping=False, events=[event])
        api.capture_status()
        self.assertTrue(api._skip_hil_disconnect_warning)
        api._capture.confirm.assert_called_once_with("hub-check")

        api._capture.status.return_value = dict(
            stopping=False, events=[dict(event, request_id="hub-check-2")]
        )
        api.capture_status()
        dialog.assert_called_once()
        api._capture.confirm.assert_called_with("hub-check-2")

    @patch("src.gui.desktop.backend.hil_configuration.resolve_command", return_value="ykushcmd")
    def test_empty_name_uses_profile_and_sketch_stem(self, resolve):
        gui = gui_configuration()
        gui["name"] = " "
        gui["boards"][0].update(sketch=r"C:\firmware\Blink.ino", dut=3)
        config = hil_configuration(gui, "ykushcmd")
        self.assertRegex(
            config["connected_boards"][0]["name"],
            r"^HIL_\d{8}_\d{6}_nodemcu_Blink_DUT3$",
        )

    @patch("src.gui.desktop.backend.hil_configuration.resolve_command", return_value="ykushcmd")
    def test_generated_configuration_runs_through_actual_cli_dry_run(self, resolve):
        config = hil_configuration(gui_configuration(), "ykushcmd")
        runner = CaptureProcess()
        runner.start(
            {},
            command=[
                sys.executable,
                "-u",
                "-m",
                "src.gui.desktop.backend.hil_worker",
                json.dumps(config),
                "--dry-run",
            ],
        )
        try:
            runner._thread.join(timeout=20)
            result = runner.status()
            output = "\n".join(result["lines"])
            self.assertFalse(result["running"], output)
            self.assertEqual(result["returncode"], 0, output)
            self.assertRegex(output, r"energy_test_\d{8}_\d{6}_DUT1")
            self.assertRegex(output, r"energy_test_\d{8}_\d{6}_DUT2")
            self.assertIn("'port': 3", output)
            self.assertIn("'controller': 'C:/scripts/control.py'", output)
            self.assertEqual(config["connected_boards"][0]["relay"], 3)
        finally:
            runner.close()

    @patch("src.gui.desktop.backend.hil_configuration.resolve_command", return_value="ykushcmd")
    def test_api_releases_manual_meter_and_starts_hil_worker(self, resolve):
        api = DesktopApi(Mock())
        api._capture = Mock()
        api._capture.start.return_value = {}
        api._capture.status.return_value = {"running": False}
        api._meter_power = Mock()
        api.start_hil(gui_configuration())
        api._meter_power.close.assert_called_once()
        command = api._capture.start.call_args.kwargs["command"]
        self.assertEqual(
            command[:4], [sys.executable, "-u", "-m", "src.gui.desktop.backend.hil_worker"]
        )
        self.assertEqual(json.loads(command[4])["stlink"]["com"], "COM18")

    def test_optional_controller_is_forwarded_by_existing_measurement_command(self):
        config = run.load_config(run.ROOT / "src/cli/configuration/config.example.jsonc")
        config["measurement"]["controller"] = "C:/scripts/control.py"
        hardware = run.Hardware(config, Path("unused"))
        hardware.event = Mock()
        with (
            patch("pathlib.Path.open"),
            patch("src.hil.runner.run_command") as command,
        ):
            hardware.measure(config["connected_boards"][0])
        args = command.call_args.args[0]
        self.assertEqual(args[-2:], ["--controller", "C:/scripts/control.py"])
