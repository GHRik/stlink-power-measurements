"""Allow a partial release matrix only for confirmed hosted runner allocation failures."""

import json
import os
from pathlib import Path
import subprocess
import time


PREFIX = "Full CI suite / "
REQUIRED = (
    "changes / Classify changes",
    "Backend Test",
    "Frontend Test",
    "Ruff",
    "Ruff format",
    "E2E No Internet Connection",
    "Runtime Cleanup",
    "Wheel and CLI Process Check",
    "CodeQL / Analyze (python)",
    "CodeQL / Analyze (javascript-typescript)",
)
PLATFORMS = {
    "windows-latest": "Windows",
    "ubuntu-latest": "Linux",
    "macos-latest": "macOS",
}
RUNNER_FAILURE = "The job was not acquired by Runner of type hosted even after multiple attempts"


def api(path):
    result = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", path],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def integration_note(jobs, annotations):
    relevant = [job for job in jobs if job["name"].startswith(PREFIX)]
    by_name = {job["name"].removeprefix(PREFIX): job for job in relevant}
    if len(by_name) != len(relevant):
        raise ValueError("Duplicate CI job results")
    matrix_names = {f"Integration Test ({runner})" for runner in PLATFORMS}
    required = set(REQUIRED) | (by_name.keys() - matrix_names - {"Full CI passed"})
    for name in sorted(required):
        if by_name.get(name, {}).get("conclusion") != "success":
            raise ValueError(f"Required check did not pass: {name}")

    passed = []
    for runner, platform in PLATFORMS.items():
        name = f"Integration Test ({runner})"
        job = by_name.get(name, {})
        if job.get("conclusion") == "success":
            passed.append(platform)
        elif not (
            job.get("conclusion") in {"cancelled", "failure"}
            and job.get("steps") == []
            and any(
                item.get("annotation_level") == "failure" and item.get("message") == RUNNER_FAILURE
                for item in annotations(job["id"])
            )
        ):
            raise ValueError(
                f"Integration for {platform} did not pass or report a runner allocation failure"
            )
    if not passed:
        raise ValueError("No OS integration jobs passed")
    not_tested = [platform for platform in PLATFORMS.values() if platform not in passed]
    if not not_tested:
        return ""
    return f"OS integration passed for {', '.join(passed)} - {', '.join(not_tested)} not tested."


def wait_for_jobs(load_jobs, timeout=1800):
    deadline = time.monotonic() + timeout
    names = (*REQUIRED, *(f"Integration Test ({runner})" for runner in PLATFORMS))
    expected = {PREFIX + name for name in names}
    while True:
        jobs = load_jobs()
        completed = {job["name"] for job in jobs if job["status"] == "completed"}
        pending = expected - completed
        if not pending:
            return jobs
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Missing completed CI results: {', '.join(sorted(pending))}")
        time.sleep(20)


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    run_id = os.environ["GITHUB_RUN_ID"]

    def load_jobs():
        pages = api(f"repos/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100")
        return [job for page in pages for job in page["jobs"]]

    def annotations(job_id):
        pages = api(f"repos/{repo}/check-runs/{job_id}/annotations?per_page=100")
        return [item for page in pages for item in page]

    print("Waiting for all required CI jobs and OS integration results.", flush=True)
    note = integration_note(wait_for_jobs(load_jobs), annotations)
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"note={note}", file=output)


if __name__ == "__main__":
    main()
