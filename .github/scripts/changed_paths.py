"""Select CI jobs from changed paths, keeping skipped jobs visible in Actions."""

import json
import os
from pathlib import Path, PurePosixPath
import subprocess


FRONTEND = (
    "src/gui/desktop/frontend/",
    "tests/gui/desktop/frontend/",
    "tests/gui_demo/frontend/",
)
PACKAGING = {"pyproject.toml", "requirements.txt", "setup.py", "setup.cfg", "MANIFEST.in"}
CLI_RUNTIME = ("src/cli/", "src/stlink/", "src/hardware/", "src/hil/", "src/controllers/")
RUFF_CONFIG = {".ruff.toml", "ruff.toml", ".pre-commit-config.yaml"}


def select_checks(paths):
    checks = dict(
        backend=False,
        frontend=False,
        integration=False,
        ruff=False,
        python=False,
        javascript=False,
        offline=False,
        cleanup=False,
        installation=False,
    )
    if paths is None:
        return dict.fromkeys(checks, True)

    for path in paths:
        if path in {".github/workflows/changed-paths.yml", ".github/scripts/changed_paths.py"}:
            return dict.fromkeys(checks, True)
        suffix = PurePosixPath(path).suffix.lower()
        if suffix in {".md", ".rst"}:
            continue
        python = suffix in {".py", ".pyi"}
        source = path.startswith("src/")
        backend_source = source and (not path.startswith(FRONTEND) or python)
        backend_test = path.startswith("tests/") and not path.startswith(
            ("tests/integration/", *FRONTEND)
        )
        packaging = path in PACKAGING
        ci = path == ".github/workflows/ci.yml"
        codeql = path == ".github/workflows/codeql.yml"
        runtime = packaging or path.startswith(CLI_RUNTIME) or path == "src/__init__.py"

        checks["backend"] |= ci or packaging or backend_source or backend_test
        checks["frontend"] |= (
            ci or path.startswith(FRONTEND) or path == "src/gui_demo/backend/api.py"
        )
        integration_test = path.startswith("tests/integration/") and path not in {
            "tests/integration/no_hanging_resources.py",
            "tests/integration/no_hidden_process.py",
            "tests/integration/process_checks.py",
        }
        checks["integration"] |= ci or packaging or source or integration_test
        checks["ruff"] |= ci or packaging or python or suffix == ".ipynb" or path in RUFF_CONFIG
        checks["python"] |= codeql or packaging or python
        checks["javascript"] |= codeql or suffix in {
            ".js",
            ".cjs",
            ".mjs",
            ".ts",
            ".tsx",
            ".jsx",
            ".html",
        }
        checks["offline"] |= runtime or path == ".github/workflows/offline-runtime.yml"
        checks["cleanup"] |= runtime or path in {
            ".github/workflows/no-hanging-resources.yml",
            "tests/integration/no_hanging_resources.py",
            "tests/integration/process_checks.py",
        }
        checks["installation"] |= (
            source
            or packaging
            or path
            in {
                ".github/workflows/no-hidden-process.yml",
                "tests/integration/no_hidden_process.py",
                "tests/integration/process_checks.py",
            }
        )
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
    diff = subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"]
    )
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
