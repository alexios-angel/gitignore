#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest>=9"]
# ///
"""Ask git itself what each composed file hides and shares."""

import subprocess
import sys
from pathlib import Path

import pytest
from compose import HERE, OUTPUTS, RECIPES, compose

SHARED = [
    ".gitignore", ".gitmodules", ".github/workflows/ci.yml", ".pre-commit-config.yaml",
    ".clang-format", ".mvn/wrapper/maven-wrapper.properties", ".env.example",
    "README.md", "AGENTS.md", "docs/design.md", "LICENSE",
    "uv.lock", "Cargo.lock", "bun.lock", "CMakePresets.json", "pom.xml",
    "src/lib/a.py", "src/build/a.ts", "src/debug/a.rs", "src/app/target/a.rs", "src/logs/a.ts",
    "crates/core/src/debug/mod.rs", "include/lib/a.h", "tests/out/expected.txt",
    "src/user.model.cpp", "src/main/java/app/build/A.java", "src/test/resources/a.zip",
]  # fmt: skip
HIDDEN = [
    ".idea/a.xml", ".some-new-ai/settings.json", "src/.cache/a", ".venv/bin/python",
    "CLAUDE.md", "PLAN.md", ".env", ".env.local", "server.key", "my-credentials.json",
    "build/a", "build-debug/a", "dist/a.js", "a.log", "notes.txt:Zone.Identifier",
    ".DS_Store", "Icon\r", "Thumbs.db", "src/a.py~", "src/__pycache__/a.pyc",
]  # fmt: skip
HIDDEN_IN = {
    "Python": [".ruff_cache/a", "a.egg-info/PKG-INFO", "src/a/b.so"],
    "Rust": ["target/debug/a"],
    "Python-Rust": ["target/debug/a", ".ruff_cache/a", "src/a/b.so", "a.whl"],
    "Web": ["node_modules/a/b.js", "a.tsbuildinfo", "src/a.css.map"],
    "Java": ["target/classes/A.class", "a.jar"],
    "C-C++": ["a.o", "src/a.o", "CMakeUserPresets.json", "compile_commands.json"],
}


@pytest.mark.parametrize("project", RECIPES)
def test_git_hides_what_is_made_and_shares_what_is_written(project: str, tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_bytes(compose(project))
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    hidden = HIDDEN + HIDDEN_IN[project]
    asked = "\0".join(SHARED + hidden)
    # The person's own ignore file must not answer for this one.
    command = ["git", "-c", "core.excludesFile=/dev/null", "check-ignore", "-z", "--stdin"]
    answer = subprocess.run(
        command, cwd=tmp_path, input=asked.encode(), stdout=subprocess.PIPE, check=False
    )
    ignored = set(answer.stdout.decode().split("\0")) - {""}
    assert ignored == set(hidden)


@pytest.mark.parametrize("path", OUTPUTS, ids=lambda path: path.name)
def test_committed_file_is_up_to_date(path: Path) -> None:
    assert path.read_bytes() == compose(OUTPUTS[path])


def test_this_repository_ignores_none_of_its_own_files() -> None:
    command = ["git", "ls-files", "--cached", "--ignored", "--exclude-standard"]
    answer = subprocess.run(command, cwd=HERE.parent, check=True, stdout=subprocess.PIPE)
    assert answer.stdout == b""


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
