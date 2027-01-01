"""Verify that CI selection and trace checks fail closed."""

from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
RULES = runpy.run_path(str(ROOT / ".github/scripts/changed_paths.py"))


class SelectionTests(unittest.TestCase):
    def test_documentation_only_skips_jobs(self):
        self.assertFalse(any(RULES["select_checks"](["README.md", "docs/testbench.md"]).values()))

    def test_shared_gui_backend_runs_all_consumers(self):
        selected = RULES["select_checks"](["src/gui_demo/backend/api.py"])
        for job in ("backend", "frontend", "integration", "offline", "cleanup", "installation"):
            self.assertTrue(selected[job], job)

    def test_release_manual_and_unknown_inputs_run_full_suite(self):
        for event, payload in (
            ("push", {"ref": "refs/tags/0.1.4", "before": "1" * 40}),
            ("workflow_dispatch", {}),
        ):
            self.assertTrue(
                all(RULES["select_checks"](RULES["changed_paths"](event, payload)).values())
            )
        for path in ("tests/fakes.py", "firmware/capture.ino", "new-build-tool"):
            self.assertTrue(all(RULES["select_checks"]([path]).values()), path)

    def test_shared_scenario_and_process_helpers_run_their_consumers(self):
        selected = RULES["select_checks"](["tests/integration/runtime_scenarios.py"])
        self.assertTrue(
            all(selected[name] for name in ("integration", "offline", "cleanup", "installation"))
        )
        selected = RULES["select_checks"](["tests/integration/process_checks.py"])
        self.assertTrue(selected["cleanup"] and selected["installation"])


class TraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, "path", [str(Path(__file__).parent), *sys.path]):
            cls.process = runpy.run_path(str(Path(__file__).with_name("no_hidden_process.py")))
            cls.network = runpy.run_path(str(Path(__file__).with_name("offline_runtime.py")))
            cls.cleanup = runpy.run_path(str(Path(__file__).with_name("no_hanging_resources.py")))

    def test_empty_output_is_detected_but_the_stop_marker_is_allowed(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            marker = root / "controller.stop"
            marker.touch()
            check = self.cleanup["require_no_empty_files"]
            check(root, "controller", stop_marker=marker)
            (root / "empty.csv").touch()
            with self.assertRaisesRegex(RuntimeError, r"empty\.csv"):
                check(root, "controller", stop_marker=marker)

    def test_missing_traces_and_unexpected_processes_fail(self):
        with TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace"
            cli = Path(temporary) / "cli"
            with self.assertRaisesRegex(RuntimeError, "No process traces"):
                self.process["check_trace"](trace, cli, set())
            Path(f"{trace}.2").write_text(
                f'execve("{cli.as_posix()}", ["cli"], []) = 0\nfork() = 3\n', encoding="utf-8"
            )
            extra = Path(f"{trace}.3")
            for record in ('execve("/bin/sh", ["sh"], []) = 0\n', "exit_group(0) = ?\n"):
                extra.write_text(record, encoding="utf-8")
                with self.assertRaises(self.process["UnexpectedProcess"]):
                    self.process["check_trace"](trace, cli, set())

    def test_failed_offline_command_reports_the_child_error(self):
        command = ["python", "runtime_scenarios.py"]
        result = subprocess.CompletedProcess(command, 1, "demo started", "GUI demo capture failed")
        with self.assertRaises(RuntimeError) as failure:
            self.network["require_success"](result, command)
        for detail in (
            "runtime_scenarios.py",
            "exited with 1",
            "demo started",
            "GUI demo capture failed",
        ):
            self.assertIn(detail, str(failure.exception))

    def test_failed_ip_connection_is_observed_and_missing_trace_fails(self):
        with TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace"
            with self.assertRaisesRegex(RuntimeError, "No network traces"):
                self.network["network_trace"](trace)
            Path(f"{trace}.2").write_text(
                'execve("/usr/bin/python", [], []) = 0\n'
                'connect(4, {sa_family=AF_UNIX, sun_path="/tmp/local"}, 16) = -1 ENOENT\n'
                'connect(5, {sa_family=AF_INET, sin_addr=inet_addr("192.0.2.1")}, 16) = -1 ENETUNREACH\n',
                encoding="utf-8",
            )
            attempts = self.network["network_trace"](trace)
            self.assertEqual(len(attempts), 1)
            self.assertIn("192.0.2.1", attempts[0])
