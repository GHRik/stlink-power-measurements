"""Synthetic backend implementing the desktop GUI API without touching hardware."""

from collections import deque
from datetime import datetime
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from threading import Event, RLock, Thread
from urllib.parse import unquote

from src.gui.desktop.backend.comparison import ComparisonService
from src.gui.desktop.backend.results_gallery import ResultsGallery
from src.stlink.storage import write_csv


class DemoApi:
    def __init__(self, webview):
        self._directory = TemporaryDirectory(prefix="stlink_demo_")
        self._root = Path(self._directory.name)
        self._gallery = ResultsGallery(self._root)
        self._comparisons = ComparisonService(webview, self._root)
        self._lock, self._closed = RLock(), False
        self._job_lock = RLock()
        self._job_thread = None
        self._job_stop = Event()
        self._job_running = False
        self._job_stopping = False
        self._job_returncode = None
        self._job_sequence = 0
        self._job_events = deque(maxlen=4000)
        self._job_lines = deque(maxlen=2000)
        self._hub_states = {}
        self._relay_states = {}
        self._meter_enabled = False

    def _bind_window(self, window):
        self._window = window

    def is_demo(self):
        return True

    def load_gui_preferences(self):
        return {}

    def save_gui_preferences(self, settings):
        return True

    def list_ports(self):
        return [
            {"device": f"COM{number}", "description": "Virtual demo port"}
            for number in (7, 8, 9, 18, 19)
        ]

    def list_board_profiles(self):
        return ["nodemcu", "raspberrypico2W"]

    def edit_board_profiles(self):
        return "src/cli/configuration/board_profiles.json"

    def pick_file(self, kind):
        return None

    def pick_sketches(self):
        return []

    def validate_sketches(self, paths):
        if not paths or any(not str(path).lower().endswith(".ino") for path in paths):
            raise ValueError("Select at least one Arduino .ino sketch.")
        return {"valid": True}

    def list_hubs(self, driver):
        return [{"serial": serial} for serial in self._demo_hub_serials(driver)]

    @staticmethod
    def _demo_hub_serials(driver):
        return ["YK17125", "YK21493", "YK30001"] if driver in {"ykush", "ykush3", "ykushxs"} else []

    def set_hub_port(self, driver, serial, port, enabled):
        self._set_fake_hub(driver, serial, int(port), enabled)
        return {"enabled": bool(enabled), "readback": "simulated"}

    def read_hub_states(self, driver, serial):
        return {
            str(port): state
            for (model, address, port), state in self._hub_states.items()
            if model == driver and address == serial
        }

    def read_relay_states(self, driver, port):
        return {
            str(channel): state
            for (model, address, channel), state in self._relay_states.items()
            if model == driver and address == port
        }

    def set_relay(self, driver, port, channel, enabled):
        self._set_fake_relay(driver, port, int(channel), enabled)
        return {"enabled": bool(enabled), "confirmation": "simulated"}

    def _set_fake_hub(self, driver, serial, port, enabled):
        self._hub_states[(driver, serial, port)] = bool(enabled)
        self._event("hub", serial=serial, port=port, enabled=bool(enabled))

    def _set_fake_relay(self, driver, port, channel, enabled):
        self._relay_states[(driver, port, channel)] = bool(enabled)
        self._event("relay", channel=channel, enabled=bool(enabled))

    def set_meter_power(self, port, voltage, enabled):
        self._meter_enabled = bool(enabled)
        self._event("meter_power", enabled=self._meter_enabled)
        return {"enabled": self._meter_enabled, "voltage": float(voltage)}

    def read_meter_power(self, port):
        return {"enabled": self._meter_enabled}

    def confirm_connection(self, message):
        self._line("Demo: connection prompt accepted automatically.")
        return True

    def measurements_completed(self):
        if hasattr(self, "_window"):
            self._window.create_confirmation_dialog(
                "Demo completed", "Synthetic demo results are available below."
            )
        return True

    def start_capture(self, config):
        return self._start_job("capture", [dict(config)])

    def start_upload(self, board, port, sketch):
        return self._start_job("upload", [{"board": board, "port": port, "sketch": sketch}])

    def start_hil(self, config):
        boards = [dict(board) for board in config.get("boards", [])]
        driver = config.get("relay", {}).get("driver", "numato")
        names = [
            f"{config.get('name', '').strip()}_{board.get('upload_profile', 'board')}-relay"
            f"{int(board.get('relay', 0)) + (1 if driver == 'lcus2' else 0)}"
            for board in boards
        ]
        self._start_job("hil", [dict(config, boards=boards, _demo_names=names)])
        return {"board_names": names}

    def capture_status(self, after=0):
        with self._job_lock:
            return {
                "running": self._job_running,
                "stopping": self._job_stopping,
                "returncode": self._job_returncode,
                "cursor": self._job_sequence,
                "events": [event for sequence, event in self._job_events if sequence > after],
                "lines": [line for sequence, line in self._job_lines if sequence > after],
            }

    def stop_capture(self):
        with self._job_lock:
            if self._job_running:
                self._job_stopping = True
                self._job_stop.set()

    def _start_job(self, kind, configs):
        with self._job_lock:
            if self._closed:
                raise RuntimeError("Demo is closed")
            if self._job_running:
                raise RuntimeError("A capture or upload is already running")
            self._job_stop.clear()
            self._job_events.clear()
            self._job_lines.clear()
            self._job_sequence = 0
            self._job_returncode = None
            self._job_stopping = False
            self._job_running = True
            self._job_thread = Thread(
                target=self._run_job,
                args=(kind, configs),
                daemon=True,
                name="stlink-demo-worker",
            )
            self._job_thread.start()
        return {"command": ["synthetic-demo", kind]}

    def _event(self, kind, **details):
        with self._job_lock:
            self._job_sequence += 1
            self._job_events.append((self._job_sequence, {"type": kind, **details}))

    def _line(self, message):
        with self._job_lock:
            self._job_sequence += 1
            self._job_lines.append((self._job_sequence, message))

    def _run_job(self, kind, configs):
        code = 0
        try:
            if kind == "upload":
                self._line(f"DEMO: compiled and uploaded {Path(configs[0]['sketch']).name}.")
                self._pause(0.9)
            elif kind == "hil":
                config = configs[0]
                for index, board in enumerate(config["boards"]):
                    if self._job_stop.is_set():
                        raise InterruptedError
                    name = config["_demo_names"][index]
                    self._event("upload", name=name, state="started")
                    hub = config.get("hub", {})
                    self._set_fake_hub(
                        hub.get("driver", "ykush3"),
                        hub.get("serial", ""),
                        int(board.get("ykush_usb_port", index + 1)),
                        True,
                    )
                    sketch = Path(board.get("sketch", "demo.ino")).name
                    self._line(f"DEMO: uploading {sketch} to DUT {board.get('dut', index + 1)}.")
                    self._pause(0.65)
                    self._set_fake_hub(
                        hub.get("driver", "ykush3"),
                        hub.get("serial", ""),
                        int(board.get("ykush_usb_port", index + 1)),
                        False,
                    )
                    self._event("upload", name=name, state="completed")
                    self._run_measurement(config, name, board, index)
            else:
                self._run_measurement(configs[0], configs[0].get("name", "demo"), None, 0)
        except InterruptedError:
            code = 130
            self._line("DEMO: operation stopped.")
        except Exception as error:  # Keep fake worker failures visible through the usual log UI.
            code = 1
            self._line(f"DEMO ERROR: {error}")
        finally:
            if self._meter_enabled:
                self._meter_enabled = False
                self._event("meter_power", enabled=False)
            if kind == "hil" and configs:
                relay = configs[0].get("relay", {})
                for board in configs[0].get("boards", []):
                    self._set_fake_relay(
                        relay.get("driver", "numato"),
                        relay.get("port", ""),
                        int(board.get("relay", 0)),
                        False,
                    )
            with self._job_lock:
                self._job_returncode = code
                self._job_running = False
                self._job_stopping = code == 130

    def _run_measurement(self, config, name, board, board_index):
        repeats = max(1, int(config.get("repeats", 1)))
        seconds = max(0.1, float(config.get("seconds", 10)))
        voltage = float(config.get("voltage", 3.3))
        warmup = max(0, float(config.get("warmup_seconds", 0)))
        hz = max(1, int(config.get("hz", 1000)))
        channel = int(board.get("relay", 0)) if board else None
        relay_driver = config.get("relay", {}).get("driver", "numato")
        self._event(
            "capture_plan",
            name=name,
            repeats=repeats,
            seconds=seconds,
            warmup_seconds=warmup,
            off_seconds=float(config.get("off_seconds", 1)),
        )
        self._line(f"DEMO: synthetic capture started for {name}.")
        self._event("warmup", state="started", seconds=warmup, elapsed=0)
        self._pause(0.45)
        if self._job_stop.is_set():
            raise InterruptedError
        self._event("warmup", state="completed", seconds=warmup, elapsed=warmup)
        for repeat in range(1, repeats + 1):
            if self._job_stop.is_set():
                raise InterruptedError
            self._event("calibration", state="started", repeat=repeat)
            self._pause(0.12)
            self._event("calibration", state="completed", repeat=repeat)
            if channel is not None:
                self._set_fake_relay(
                    relay_driver, config.get("relay", {}).get("port", ""), channel, True
                )
            self._event("repeat", state="started", repeat=repeat, elapsed=0, seconds=seconds)
            self._meter_enabled = True
            self._event("meter_power", enabled=True)
            points = self._make_trace(seconds, repeat, board_index)
            for offset in range(0, len(points), 50):
                if self._job_stop.is_set():
                    raise InterruptedError
                batch = points[offset : offset + 50]
                self._event("current_samples", name=name, repeat=repeat, points=batch)
                elapsed = batch[-1][0]
                self._event(
                    "repeat", state="progress", repeat=repeat, elapsed=elapsed, seconds=seconds
                )
                self._pause(0.035)
            self._meter_enabled = False
            self._event("meter_power", enabled=False)
            self._event(
                "repeat", state="completed", repeat=repeat, elapsed=seconds, seconds=seconds
            )
            self._event("analysis", state="started", repeat=repeat)
            self._pause(0.08)
            self._event("analysis", state="completed", repeat=repeat)
            self._event("report", state="started", repeat=repeat, final=repeat == repeats)
            self._event(
                "demo_result_ready",
                name=f"{name}_repeat{repeat:03d}",
                traces=[points],
                seconds=seconds,
                voltage=voltage,
                repeats=1,
                hz=hz,
                board_index=board_index,
            )
            self._event("results_ready", name=name, repeat=repeat)
            self._event("report", state="completed", repeat=repeat, final=repeat == repeats)
            if channel is not None:
                self._set_fake_relay(
                    relay_driver, config.get("relay", {}).get("port", ""), channel, False
                )
            self._pause(0.04)

    @staticmethod
    def _make_trace(seconds, repeat, board):
        points = []
        for index in range(601):
            at = seconds * index / 600
            mean = (0.32 if int(at // 5) % 2 else 19.8) + repeat * 0.035 + board * 0.12
            peak = 145 + board * 8 if index == 0 else mean + 0.18
            points.append([at, mean, max(0, mean - 0.18), peak])
        return points

    def _pause(self, seconds):
        if self._job_stop.wait(seconds):
            raise InterruptedError

    def save_demo_result(self, name, traces, config, plots):
        import numpy as np

        with self._lock:
            if self._closed:
                raise RuntimeError("Demo is closed")
            label = "DEMO_" + re.sub(r"[^A-Za-z0-9_-]", "_", name)[:80]
            folder = self._root / (label + "_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
            folder.mkdir()
            seconds, voltage = float(config["seconds"]), float(config["voltage"])
            for index, trace in enumerate(traces, 1):
                points = np.asarray(trace, dtype=float)
                count = max(2, len(points) - 1)
                hz = count / seconds
                times = np.arange(count) / hz
                current = np.interp(times, points[:, 0], points[:, 1]) * 1000
                repeat = folder / f"repeat_{index:03d}"
                repeat.mkdir()
                write_csv(
                    repeat / "samples.csv",
                    [
                        dict(sample_index=i, time_s=float(t), current_uA=float(c))
                        for i, (t, c) in enumerate(zip(times, current))
                    ],
                )
                (repeat / "metadata.json").write_text(
                    json.dumps(
                        dict(
                            status="valid",
                            synthetic=True,
                            configuration=label,
                            voltage_V=voltage,
                            sampling_Hz=hz,
                            samples=count,
                            requested_duration_s=seconds,
                            board_notes="Synthetic demo data; not a hardware measurement.",
                            identity=dict(demo=True),
                        )
                    ),
                    encoding="utf-8",
                )
            for stem, source in zip(("comparison_eng", "statistics_eng"), plots):
                if not source.startswith("data:image/svg+xml;charset=utf-8,"):
                    raise ValueError("Expected a synthetic SVG preview")
                (folder / f"{stem}.svg").write_text(
                    unquote(source.partition(",")[2]), encoding="utf-8"
                )
            return folder.name

    def list_results(self):
        with self._lock:
            return [] if self._closed else self._gallery.list_results()

    def result_preview(self, path):
        with self._lock:
            return self._gallery.result_preview(path)

    def open_result(self, path):
        with self._lock:
            return self._gallery.open_result(path)

    def compare_results(self, sessions):
        with self._lock:
            if self._closed:
                raise RuntimeError("Demo is closed")
            return self._comparisons.open(sessions)

    def _on_closing(self, confirm=True):
        with self._lock:
            if self._closed:
                return True
            self._closed = True
        self.stop_capture()
        if self._job_thread is not None:
            self._job_thread.join(timeout=5)
        self._comparisons.close()
        self._directory.cleanup()
        return True
