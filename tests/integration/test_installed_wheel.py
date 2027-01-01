"""Build and exercise the installed wheel's console entry points in isolation."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import venv

from tests.integration.runtime_scenarios import exercise_cli


ROOT = Path(__file__).resolve().parents[2]
CLI_ENTRY_POINTS = ("stlink-measure", "stlink-hil", "arduino-upload")
ENTRY_POINTS = (*CLI_ENTRY_POINTS, "stlink-gui")


class InstalledWheelTests(unittest.TestCase):
    def test_built_wheel_installs_and_entry_points_run(self):
        with tempfile.TemporaryDirectory(prefix="stlink-wheel-test-") as temporary:
            workspace = Path(temporary)
            wheelhouse = workspace / "wheelhouse"
            wheelhouse.mkdir()
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "wheel",
                    "--no-deps",
                    "--wheel-dir",
                    str(wheelhouse),
                    str(ROOT),
                ],
                check=True,
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=600,
            )
            wheels = list(wheelhouse.glob("*.whl"))
            self.assertEqual(len(wheels), 1)

            isolated_env = os.environ.copy()
            isolated_env.pop("PYTHONPATH", None)
            for extra, expected_entry_points in (
                ("cli", CLI_ENTRY_POINTS),
                ("gui", ENTRY_POINTS),
            ):
                environment = workspace / f"venv-{extra}"
                venv.EnvBuilder(with_pip=True).create(environment)
                scripts = environment / ("Scripts" if os.name == "nt" else "bin")
                python = scripts / ("python.exe" if os.name == "nt" else "python")
                executable_suffix = ".exe" if os.name == "nt" else ""
                subprocess.run(
                    [str(python), "-m", "pip", "install", f"{wheels[0]}[{extra}]"],
                    check=True,
                    cwd=workspace,
                    capture_output=True,
                    text=True,
                    timeout=600,
                )

                for entry_point in expected_entry_points:
                    executable = scripts / f"{entry_point}{executable_suffix}"
                    with self.subTest(extra=extra, entry_point=entry_point):
                        result = subprocess.run(
                            [str(executable), "--help"],
                            check=False,
                            cwd=workspace,
                            env=isolated_env,
                            capture_output=True,
                            text=True,
                            timeout=60,
                        )
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertIn("usage:", result.stdout.lower())

                def run(command):
                    result = subprocess.run(
                        command,
                        cwd=workspace,
                        env=isolated_env,
                        capture_output=True,
                        text=True,
                        timeout=120,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    return result

                if extra == "cli":
                    exercise_cli(
                        run,
                        scripts / f"stlink-measure{executable_suffix}",
                        scripts / f"stlink-hil{executable_suffix}",
                        workspace,
                    )
                if extra == "gui":
                    installed_module = subprocess.run(
                        [
                            str(python),
                            "-c",
                            "from importlib.resources import files; import src; "
                            "assert files('src.gui.desktop.frontend').joinpath('index.html').is_file(); "
                            "print(src.__file__)",
                        ],
                        check=True,
                        cwd=workspace,
                        env=isolated_env,
                        capture_output=True,
                        text=True,
                    ).stdout.strip()
                    self.assertIn(str(environment), installed_module)
                    self.assertNotIn(str(ROOT), installed_module)
                    run(
                        [
                            str(python),
                            str(Path(__file__).with_name("runtime_scenarios.py").resolve()),
                        ]
                    )


if __name__ == "__main__":
    unittest.main()
