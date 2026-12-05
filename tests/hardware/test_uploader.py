import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.hardware import uploader as upload
import io


class UploadTests(unittest.TestCase):
    def test_fatal_esptool_output_rejects_zero_exit_status(self):
        with patch.object(upload.subprocess, "Popen") as factory:
            process = factory.return_value.__enter__.return_value
            process.stdout = io.StringIO(
                "Connecting...\nA fatal esptool.py error occurred: Write timeout\nNew upload port: COM31 (serial)\n"
            )
            process.wait.return_value = 0
            self.assertEqual(upload.run_cli(["arduino-cli", "upload"]), 1)

    def test_normal_output_and_nonzero_status_are_preserved(self):
        for code in (0, 2):
            with (
                self.subTest(code=code),
                patch.object(upload.subprocess, "Popen") as factory,
            ):
                process = factory.return_value.__enter__.return_value
                process.stdout = io.StringIO("Upload finished\n")
                process.wait.return_value = code
                self.assertEqual(upload.run_cli(["arduino-cli", "upload"]), code)

    def test_finds_arduino_ide_bundle_when_cli_is_not_on_path(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = (
                Path(directory)
                / "Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe"
            )
            executable.parent.mkdir(parents=True)
            executable.touch()
            with (
                patch.dict(upload.os.environ, {"LOCALAPPDATA": directory}, clear=True),
                patch.object(upload.shutil, "which", return_value=None),
            ):
                self.assertEqual(upload.default_arduino_cli(), str(executable))

    def test_environment_override_has_priority(self):
        with patch.dict(upload.os.environ, {"ARDUINO_CLI": "C:/custom/arduino-cli.exe"}):
            self.assertEqual(upload.default_arduino_cli(), "C:/custom/arduino-cli.exe")

    def test_compilation_failure_skips_upload_and_preserves_exit_code(self):
        with tempfile.TemporaryDirectory() as temporary:
            sketch = Path(temporary) / "example sketch.ino"
            sketch.write_text("void setup() {}\nvoid loop() {}\n")

            def fail_compile(arguments):
                staged = Path(arguments[-1])
                self.assertEqual(staged.name, "example sketch")
                self.assertEqual(
                    (staged / "example sketch.ino").read_text(),
                    "void setup() {}\nvoid loop() {}\n",
                )
                return 7

            with patch.object(upload, "run_cli", side_effect=fail_compile) as command:
                result = upload.upload("nodemcu", "COM22", sketch, "arduino-cli.exe")
            self.assertEqual(result, 7)
            self.assertEqual(command.call_count, 1)
            self.assertEqual(
                command.call_args.args[0][:5],
                [
                    "arduino-cli.exe",
                    "compile",
                    "--verbose",
                    "--fqbn",
                    "esp8266:esp8266:nodemcuv2:xtal=80,wipe=all,baud=115200",
                ],
            )

    def test_upload_failure_is_not_masked_by_successful_compilation(self):
        with tempfile.TemporaryDirectory() as temporary:
            sketch = Path(temporary) / "sketch.ino"
            sketch.write_text("void setup() {}\nvoid loop() {}\n")
            with patch.object(upload, "run_cli", side_effect=[0, 2]) as command:
                result = upload.upload("nodemcu", "COM17", sketch, "arduino-cli.exe")
            self.assertEqual(result, 2)
            compile_args = command.call_args_list[0].args[0]
            upload_args = command.call_args_list[1].args[0]
            self.assertEqual(upload_args[1], "upload")
            self.assertEqual(upload_args[upload_args.index("--port") + 1], "COM17")
            self.assertEqual(upload_args[-1], compile_args[-1])
            self.assertEqual(
                upload_args[upload_args.index("--input-dir") + 1],
                compile_args[compile_args.index("--build-path") + 1],
            )

    def test_selected_ino_is_staged_without_other_example_ino_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            selected = folder / "00_no_code.ino"
            selected.write_text("void setup() {}\nvoid loop() {}\n")
            (folder / "01_blink.ino").write_text("void setup() { pinMode(LED_BUILTIN, OUTPUT); }\n")
            (folder / "settings.h").write_text("#define TEST_VALUE 1\n")

            def compile_and_upload(command):
                if command[1] == "compile":
                    staged = Path(command[-1])
                    self.assertTrue((staged / "00_no_code.ino").is_file())
                    self.assertFalse((staged / "01_blink.ino").exists())
                    self.assertTrue((staged / "settings.h").is_file())
                return 0

            with patch.object(upload, "run_cli", side_effect=compile_and_upload):
                self.assertEqual(upload.upload("nodemcu", "COM22", selected, "arduino-cli.exe"), 0)
            self.assertTrue(selected.is_file())
            self.assertTrue((folder / "01_blink.ino").is_file())


if __name__ == "__main__":
    unittest.main()
