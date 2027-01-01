"""Keep the software citation version aligned with the package metadata."""

import argparse
from pathlib import Path
import re
import tomllib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    version = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    citation = Path("CITATION.cff")
    current = citation.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"^version: [^\n]+$", lambda _: f"version: {version}", current, flags=re.M
    )
    if count != 1:
        parser.exit(1, "Expected one top-level version in CITATION.cff.\n")
    if updated != current:
        if args.check:
            parser.exit(
                1, "CITATION.cff is out of sync. Run python .github/scripts/sync_citation.py.\n"
            )
        citation.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
