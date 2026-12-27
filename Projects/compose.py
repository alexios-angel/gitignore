#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Build each project's .gitignore from GitHub's templates and House.gitignore."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYSTEMS = ["Global/Linux", "Global/macOS", "Global/Windows"]
RECIPES = {
    "Python": ["Python"],
    "Rust": ["Rust"],
    "Python-Rust": ["Python", "Rust"],
    "Web": ["Node", "Sass"],
    "Java": ["Java", "Maven", "Gradle"],
    "C-C++": ["C", "C++", "CMake"],
}
OUTPUTS = {HERE / f"{project}.gitignore": project for project in RECIPES}
OUTPUTS[HERE.parent / ".gitignore"] = "Python"  # what this repository itself ignores


def compose(project: str) -> bytes:
    """Join the parts of one project as bytes: the macOS template holds a real carriage return."""
    parts = [b"# Built by Projects/compose.py of https://github.com/alexios-angel/gitignore\n"]
    for name in [*RECIPES[project], *SYSTEMS, "Projects/House"]:
        text = (HERE.parent / f"{name}.gitignore").read_bytes()
        parts.append(f"\n##### {name}.gitignore\n\n".encode() + text.rstrip(b"\n") + b"\n")
    return b"".join(parts)


def main() -> int:
    """Write the files, or say which ones are out of date."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="write nothing; fail if a file is old")
    check = parser.parse_args().check
    stale = 0
    for path, project in OUTPUTS.items():
        text = compose(project)
        if path.exists() and path.read_bytes() == text:
            continue
        stale += 1
        print(
            f"{path.relative_to(HERE.parent)}: {'out of date, run Projects/compose.py' if check else 'written'}"
        )
        if not check:
            path.write_bytes(text)
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
