"""Select CI jobs from changed paths, keeping skipped jobs visible in Actions."""

import json
import os
from pathlib import Path, PurePosixPath
import subprocess


FRONTEND = ("src/gui/desktop/frontend/", "tests/gui/desktop/frontend/", "tests/gui_demo/frontend/")
BACKEND_TESTS = (
    "tests/cli/",
    "tests/controllers/",
    "tests/gui/desktop/backend/",
    "tests/hardware/",
    "tests/hil/",
    "tests/stlink/",
    "tests/gui_demo/backend/",
)
PACKAGING = {"pyproject.toml", "requirements.txt", "setup.py", "setup.cfg", "MANIFEST.in"}
RUFF_CONFIG = {".ruff.toml", "ruff.toml", ".pre-commit-config.yaml"}
WORKFLOWS = {
    "ci.yml": ("backend", "frontend", "integration", "ruff"),
    "codeql.yml": ("python", "javascript"),
    "offline-runtime.yml": ("offline",),
    "no-hanging-resources.yml": ("cleanup",),
    "no-hidden-process.yml": ("installation",),
    "badges.yml": (),
}
SCENARIOS = {
    "offline_runtime.py": ("offline",),
    "no_hanging_resources.py": ("cleanup",),
    "no_hidden_process.py": ("installation",),
    "process_checks.py": ("cleanup", "installation"),
    "runtime_scenarios.py": ("integration", "offline", "cleanup", "installation"),
}


def select_checks(paths):
    checks = dict.fromkeys(
        (
            "backend",
            "frontend",
            "integration",
            "ruff",
            "python",
            "javascript",
            "offline",
            "cleanup",
            "installation",
        ),
        False,
    )
    if paths is None:
        return dict.fromkeys(checks, True)
    for path in paths:
        file = PurePosixPath(path)
        suffix = file.suffix.lower()
        if (
            path.startswith(("docs/", "results/"))
            and suffix
            not in {
                ".py",
                ".pyi",
                ".ipynb",
                ".js",
                ".cjs",
                ".mjs",
                ".ts",
                ".tsx",
                ".jsx",
                ".html",
            }
        ) or path in {
            "README.md",
            "CONTRIBUTING.md",
            ".github/workflows/README.md",
            ".gitignore",
            "CITATION.cff",
            "LICENSE.txt",
        }:
            continue
        if path in PACKAGING:
            return dict.fromkeys(checks, True)
        if path in RUFF_CONFIG:
            checks["ruff"] = True
            continue
        if path.startswith(".github/workflows/") and file.name in WORKFLOWS:
            checks.update(dict.fromkeys(WORKFLOWS[file.name], True))
            continue

        checks["python"] |= suffix in {".py", ".pyi"}
        checks["ruff"] |= suffix in {".py", ".pyi", ".ipynb"}
        checks["javascript"] |= suffix in {".js", ".cjs", ".mjs", ".ts", ".tsx", ".jsx", ".html"}
        if path.startswith("src/"):
            checks.update(
                dict.fromkeys(
                    ("backend", "integration", "offline", "cleanup", "installation"), True
                )
            )
            checks["frontend"] |= path.startswith(("src/gui/", "src/gui_demo/"))
        elif path.startswith(FRONTEND):
            checks["frontend"] = True
        elif path.startswith(BACKEND_TESTS):
            if not file.name.startswith("test_"):
                return dict.fromkeys(checks, True)
            checks["backend"] = True
            checks["integration"] |= path == "tests/stlink/test_measurement_controller.py"
            checks["cleanup"] |= path.startswith(
                ("tests/gui/desktop/backend/", "tests/hil/", "tests/stlink/")
            )
        elif path.startswith("tests/integration/"):
            if file.name not in SCENARIOS and not file.name.startswith("test_"):
                return dict.fromkeys(checks, True)
            checks.update(dict.fromkeys(SCENARIOS.get(file.name, ("integration",)), True))
        else:
            # Shared fixtures, firmware, new top-level files and unknown workflows
            # are considered potentially relevant to all checks.
            return dict.fromkeys(checks, True)
    return checks


def changed_paths(event, payload):
    if event == "pull_request":
        base = payload["pull_request"]["base"]["sha"]
    elif event == "push":
        if payload["ref"].startswith("refs/tags/"):
            return None  # Release tags always run the full suite.
        base = payload["before"]
    else:
        return None  # Manual runs and scheduled scans exercise the full workflow.
    if not base.strip("0"):
        return None  # A new branch has no earlier revision to compare.

    available = subprocess.run(["git", "cat-file", "-e", f"{base}^{{commit}}"], capture_output=True)
    if available.returncode:
        fetched = subprocess.run(["git", "fetch", "--depth=1", "origin", base], check=False)
        if fetched.returncode:
            print("::warning::Could not fetch the base revision. Running all checks.")
            return None

    # On a pull request HEAD is GitHub's merge commit. Comparing it with its
    # base isolates the change that the jobs will actually test.
    try:
        diff = subprocess.check_output(
            ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"]
        )
    except subprocess.CalledProcessError:
        print("::warning::Could not compare revisions. Running all checks.")
        return None
    return [os.fsdecode(path) for path in diff.split(b"\0") if path]


def main():
    event = os.environ["GITHUB_EVENT_NAME"]
    payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    checks = select_checks(changed_paths(event, payload))
    checks["languages"] = [
        language
        for flag, language in (("python", "python"), ("javascript", "javascript-typescript"))
        if checks[flag]
    ]
    print(json.dumps(checks, indent=2))
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"checks={json.dumps(checks)}", file=output)


if __name__ == "__main__":
    main()
