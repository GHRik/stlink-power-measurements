"""Hardware-free scenarios shared by installed-entry-point coverage."""

import json
from pathlib import Path
import time
from unittest.mock import MagicMock


ROOT = Path(__file__).resolve().parents[2]


def hil_config(directory):
    template = ROOT / "src/cli/configuration/config.example.jsonc"
    config = json.loads(
        "\n".join(
            line
            for line in template.read_text(encoding="utf-8").splitlines()
            if not line.lstrip().startswith("//")
        )
    )
    config["connected_boards"] = config["connected_boards"][:1]
    sketch = directory / "demo.ino"
    sketch.write_text("void setup() {}\nvoid loop() {}\n", encoding="utf-8")
    config["connected_boards"][0]["sketch"] = str(sketch)
    return config


def require_output(path):
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"Expected non-empty output: {path}")


def exercise_cli(run, measure, hil, directory):
    output = directory / "demo"
    run([measure, "demo", "--out", output])
    session = output / "DEMO_modem"
    require_output(session / "run_001/samples.csv")
    reports = [
        session / name for name in ("statistics_eng.png", "runs_summary.csv", "statistics.csv")
    ]
    for report in reports:
        report.unlink(missing_ok=True)
    run([measure, "analyze", "--root", session, "--from-s", "2", "--to-s", "10"])
    for report in reports:
        require_output(report)

    configuration = directory / "hil.json"
    configuration.write_text(json.dumps(hil_config(directory)), encoding="utf-8")
    result = run([hil, "--config", configuration, "--dry-run"])
    if "confirm physical DUT hub disconnection" not in result.stdout:
        raise RuntimeError("HIL dry-run did not reach the simulated disconnect step")


def exercise_gui_demo():
    """Run the real desktop entry point and demo bridge with a headless display adapter."""
    from src.gui.desktop.backend.app import run_desktop

    display = MagicMock()

    def run_window(**_):
        frontend = Path(display.create_window.call_args.kwargs["url"])
        require_output(frontend)
        require_output(frontend.with_name("demo.js"))
        api = display.create_window.call_args.kwargs["js_api"]
        if not api.is_demo():
            raise RuntimeError("Desktop did not select the synthetic demo backend")
        api.start_capture({"name": "offline-demo", "seconds": 0.1, "repeats": 1})
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            status = api.capture_status()
            if not status["running"]:
                if status["returncode"] != 0:
                    raise RuntimeError(f"GUI demo capture failed: {status}")
                sessions = [
                    event["session"].removeprefix("demo:")
                    for event in status["events"]
                    if event["type"] == "results_ready"
                ]
                if len(sessions) != 1:
                    raise RuntimeError(f"Expected one synthetic capture output: {status}")
                require_output(api._root / sessions[0] / "repeat_001/samples.csv")
                return
            time.sleep(0.02)
        raise TimeoutError(f"GUI demo capture did not complete: {api.capture_status()}")

    display.start.side_effect = run_window
    run_desktop(display, demo=True)
    display.start.assert_called_once()


if __name__ == "__main__":
    exercise_gui_demo()
