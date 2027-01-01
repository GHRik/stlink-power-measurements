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
            executable_suffix = ".exe" if os.name == "nt" else ""
            for extra, expected_entry_points in (
                ("cli", CLI_ENTRY_POINTS),
                ("gui", ENTRY_POINTS),
            ):
                environment = workspace / f"venv-{extra}"
                venv.EnvBuilder(with_pip=True).create(environment)
                scripts = environment / ("Scripts" if os.name == "nt" else "bin")
                python = scripts / ("python.exe" if os.name == "nt" else "python")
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
                    self.check_gui(run, python, environment)

            self.exercise_pipx(wheels[0], workspace, isolated_env, executable_suffix)

    def exercise_pipx(self, wheel, workspace, isolated_env, executable_suffix):
        home = workspace / "pipx-home"
        bin_dir = workspace / "pipx-bin"
        directory = workspace / "pipx-scenario"
        directory.mkdir()
        env = {
            **isolated_env,
            "PIPX_HOME": str(home),
            "PIPX_BIN_DIR": str(bin_dir),
            "PIPX_MAN_DIR": str(workspace / "pipx-man"),
            "PATH": str(bin_dir) + os.pathsep + isolated_env.get("PATH", ""),
        }
        package = "stlink-power-measurements"
        pipx = [sys.executable, "-m", "pipx"]
        environment = home / "venvs" / package

        def run(command, timeout=120):
            result = subprocess.run(
                command,
                cwd=directory,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result

        run([*pipx, "install", "--python", sys.executable, f"{wheel}[gui]"], timeout=600)
        executables = {name: bin_dir / f"{name}{executable_suffix}" for name in ENTRY_POINTS}
        python = environment / ("Scripts" if os.name == "nt" else "bin")
        python /= f"python{executable_suffix}"
        try:
            self.assertTrue(python.is_file(), f"Missing pipx environment: {environment}")
            for name, executable in executables.items():
                with self.subTest(installer="pipx", entry_point=name):
                    self.assertTrue(executable.is_file(), f"pipx did not expose {name}")
                    self.assertIn("usage:", run([executable, "--help"]).stdout.lower())
            exercise_cli(run, executables["stlink-measure"], executables["stlink-hil"], directory)
            self.check_gui(run, python, environment)
        finally:
            run([*pipx, "uninstall", package])
            self.assertFalse(environment.exists(), f"pipx left the environment: {environment}")
            for executable in executables.values():
                self.assertFalse(
                    executable.exists() or executable.is_symlink(),
                    f"pipx left the entry point: {executable}",
                )

    def check_gui(self, run, python, environment):
        installed_module = run(
            [
                str(python),
                "-c",
                "from importlib.resources import files; import src; "
                "assert files('src.gui.desktop.frontend').joinpath('index.html').is_file(); "
                "print(src.__file__)",
            ]
        ).stdout.strip()
        self.assertTrue(Path(installed_module).resolve().is_relative_to(environment.resolve()))
        run([str(python), str(Path(__file__).with_name("runtime_scenarios.py").resolve())])


if __name__ == "__main__":
    unittest.main()
