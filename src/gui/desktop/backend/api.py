"""Public Python methods exposed to the trusted desktop frontend."""

from .file_picker import FilePicker
from .serial_ports import available_ports
from src.hardware.hub_discovery import available_hubs
from .hub_control import HubControl
from .capture import CaptureProcess
from .meter_power import MeterPower
from .relay_control import RelayControl
from threading import Lock, Thread
import sys
import json
import subprocess
import os
from pathlib import Path
from .hil_configuration import hil_configuration
from .results_gallery import ResultsGallery
from .comparison import ComparisonService
from src.hardware.uploader import load_profiles
from .dialogs import disconnect_hub_dialog, measurements_completed_dialog
from .preferences import load_preferences, save_preferences


class DesktopApi:
    def __init__(self, webview, settings=None):
        self._picker = FilePicker(webview)
        self._hub_control = HubControl()
        self._relay_control = RelayControl()
        self._capture = CaptureProcess()
        self._meter_power = MeterPower()
        self._meter_lock = Lock()
        self._meter_status_lock = Lock()
        self._meter_status = {}
        self._meter_reads_pending = set()
        self._skip_hil_disconnect_warning = False
        self._results_gallery = ResultsGallery()
        self._comparisons = ComparisonService(webview, self._capture._directory / "results")
        self._hub_command = (settings or {}).get("hub", {}).get("cmd", "ykushcmd")

    def _bind_window(self, window):
        self._picker._window = window

    def load_gui_preferences(self):
        return load_preferences()

    def save_gui_preferences(self, settings):
        return save_preferences(settings)

    def pick_file(self, kind):
        return self._picker.pick_file(kind)

    def edit_board_profiles(self):
        path = Path(__file__).resolve().parents[3] / "cli/configuration/board_profiles.json"
        if os.name == "nt":
            subprocess.Popen(["notepad.exe", str(path)])
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)])
        return str(path)

    def list_board_profiles(self):
        return list(load_profiles())

    def pick_sketches(self):
        return self._picker.pick_sketches()

    def validate_sketches(self, paths):
        return self._picker.validate_sketches(paths)

    def list_ports(self):
        return available_ports()

    def list_results(self):
        return self._results_gallery.list_results()

    def get_result(self, session_path):
        return self._results_gallery.get_result(session_path)

    def open_result(self, relative_path):
        return self._results_gallery.open_result(relative_path)

    def result_preview(self, relative_path):
        return self._results_gallery.result_preview(relative_path)

    def result_preview_url(self, relative_path):
        return self._results_gallery.result_preview_url(relative_path)

    def compare_results(self, sessions):
        return self._comparisons.open(sessions)

    def import_comparison(self):
        return self._comparisons.open_saved(self._picker._window)

    def list_hubs(self, driver):
        return available_hubs(driver, self._hub_command)

    def set_hub_port(self, driver, serial, port, enabled):
        return self._hub_control.set_port(driver, self._hub_command, serial, port, enabled)

    def read_hub_states(self, driver, serial):
        return self._hub_control.read_states(driver, self._hub_command, serial)

    def read_relay_states(self, driver, port):
        return self._relay_control.read_states(driver, port)

    def set_relay(self, driver, port, channel, enabled):
        return self._relay_control.set_channel(driver, port, channel, enabled)

    def start_capture(self, config):
        with self._meter_lock:
            if self._capture.status()["running"]:
                raise RuntimeError("A capture is already running")
            self._meter_power.close()
            with self._meter_status_lock:
                self._meter_status.clear()
            return self._capture.start(config)

    def set_meter_power(self, port, voltage, enabled):
        with self._meter_lock:
            if self._capture.status()["running"]:
                raise RuntimeError("Manual OUT control is unavailable during capture")
            result = self._meter_power.set(port, voltage, enabled)
        with self._meter_status_lock:
            self._meter_status[port] = result
        return result

    def read_meter_power(self, port):
        if self._capture.status()["running"]:
            return None  # Capture owns the port and publishes meter_power events.
        with self._meter_status_lock:
            cached = self._meter_status.get(port)
            if port not in self._meter_reads_pending:
                self._meter_reads_pending.add(port)
                Thread(
                    target=self._refresh_meter_power,
                    args=(port,),
                    daemon=True,
                    name=f"stlink-power-status-{port}",
                ).start()
            return dict(cached) if cached is not None else None

    def _refresh_meter_power(self, port):
        result = None
        try:
            with self._meter_lock:
                if not self._capture.status()["running"]:
                    result = self._meter_power.get(port, timeout=2)
        except Exception as error:
            result = {"port": port, "enabled": None, "error": str(error)}
        finally:
            with self._meter_status_lock:
                if result is not None:
                    self._meter_status[port] = result
                self._meter_reads_pending.discard(port)

    def start_upload(self, board, port, sketch):
        with self._meter_lock:
            if self._capture.status()["running"]:
                raise RuntimeError("A capture or upload is already running")
            self._meter_power.close()
            with self._meter_status_lock:
                self._meter_status.clear()
            return self._capture.start(
                {},
                command=[
                    sys.executable,
                    "-u",
                    "-m",
                    "src.cli.arduino_upload",
                    board,
                    port,
                    sketch,
                ],
            )

    def start_hil(self, config):
        with self._meter_lock:
            if self._capture.status()["running"]:
                raise RuntimeError("A capture or upload is already running")
            configuration = hil_configuration(config, self._hub_command)
            self._meter_power.close()
            with self._meter_status_lock:
                self._meter_status.clear()
            result = self._capture.start(
                {},
                command=[
                    sys.executable,
                    "-u",
                    "-m",
                    "src.gui.desktop.backend.hil_worker",
                    json.dumps(configuration),
                    *(["--out", config["out"]] if config.get("out") else []),
                ],
            )
            return dict(
                result, board_names=[board["name"] for board in configuration["connected_boards"]]
            )

    def confirm_connection(self, message):
        return self._picker._window.create_confirmation_dialog("One hub setup", message)

    def measurements_completed(self):
        return measurements_completed_dialog(self._picker._window)

    def capture_status(self, after=0):
        result = self._capture.status(after)
        for event in result["events"]:
            if event["type"] == "confirmation" and not result["stopping"]:
                if self._skip_hil_disconnect_warning:
                    self._capture.confirm(event["request_id"])
                else:
                    accepted, dont_remind = disconnect_hub_dialog(self._picker._window)
                    if accepted:
                        if dont_remind:
                            self._skip_hil_disconnect_warning = True
                        self._capture.confirm(event["request_id"])
                    else:
                        self._capture.stop()
        return result

    def stop_capture(self):
        self._capture.stop()

    def _on_closing(self, confirm=True):
        if confirm and self._capture.status()["running"]:
            if not self._picker._window.create_confirmation_dialog(
                "Exit application?",
                "A measurement is still running. Are you sure you want to exit? "
                "The measurement will be stopped before the application closes.",
            ):
                return False
        stopped = self._capture.close()
        self._comparisons.close()
        with self._meter_lock:
            self._meter_power.close()
        return stopped
