"""Shared helpers: run the POSIX sh hook the way a host runs it (JSON on stdin)."""

import json
import os
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

HOOK = (
    Path(__file__).resolve().parents[1]
    / "skills/tientien-mode/hooks/scripts/tt_hook.sh"
)

RunHook = Callable[..., str]


def find_sh() -> str:
    """`sh` on PATH, else Git for Windows' copy (what Claude Code uses there)."""
    found = shutil.which("sh")
    if found:
        return found
    git = shutil.which("git")
    if git:
        exec_path = subprocess.run(
            [git, "--exec-path"], capture_output=True, text=True, check=True
        ).stdout.strip()  # <Git>/mingw64/libexec/git-core
        candidate = Path(exec_path).parents[2] / "bin" / "sh.exe"
        if candidate.is_file():
            return str(candidate)
    pytest.fail("no sh found: hooks need POSIX sh (Git Bash on Windows)")


@pytest.fixture
def run_hook() -> RunHook:
    sh = find_sh()
    drop = ("CLAUDE_PROJECT_DIR", "CLAUDE_CODE_MAX_CONTEXT_TOKENS")
    base = {k: v for k, v in os.environ.items() if k not in drop}

    def run(name: str, event: dict[str, object], **env: str) -> str:
        return subprocess.run(
            [sh, str(HOOK), name],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**base, **env},
            check=True,
        ).stdout

    return run


RunHookRaw = Callable[[str, str, Path], "subprocess.CompletedProcess[str]"]


@pytest.fixture
def run_hook_raw() -> RunHookRaw:
    """Run a hook with raw stdin in `cwd`, no project dir: the whole result."""
    sh = find_sh()
    base = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}

    def run(name: str, stdin: str, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sh, str(HOOK), name],
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=cwd,
            env=base,
            check=False,
        )

    return run
