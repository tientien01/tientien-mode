"""Shared helpers: run the POSIX sh hook the way a host runs it (JSON on stdin)."""

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import pytest

HOOK = (
    Path(__file__).resolve().parents[1]
    / "skills/tientien-mode/hooks/scripts/tt_hook.sh"
)

RunHook = Callable[..., str]
T = TypeVar("T")


def shard(tests: list[T], part: str) -> list[T]:
    """Part `2/4` of the tests: every fourth one, from the second. In turn, not
    in blocks, because the slow tests sit together in a few files."""
    found = re.fullmatch(r"(\d+)/(\d+)", part)
    index, count = (int(found[1]), int(found[2])) if found else (0, 0)
    if not 1 <= index <= count:
        raise pytest.UsageError(f"TT_SHARD must be like 2/4, not {part!r}")
    return tests[index - 1 :: count]


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """CI runs the suite in parts on Windows; without TT_SHARD all tests run."""
    if (part := os.environ.get("TT_SHARD")) is not None:
        items[:] = shard(items, part)


_BUILT: dict[str, "tempfile.TemporaryDirectory[str]"] = {}


def copy_repo(key: str, root: Path, build: Callable[[Path], None]) -> None:
    """A git repo many tests start from, put into `root`: `build` makes it once
    per worker, each test gets its own copy (six git processes less)."""
    if key not in _BUILT:
        made = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        # git's background upkeep adds and removes files while they are copied
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("GIT_CONFIG_COUNT", "2")
            patch.setenv("GIT_CONFIG_KEY_0", "maintenance.auto")
            patch.setenv("GIT_CONFIG_VALUE_0", "false")
            patch.setenv("GIT_CONFIG_KEY_1", "gc.auto")
            patch.setenv("GIT_CONFIG_VALUE_1", "0")
            build(Path(made.name))
        _BUILT[key] = made
    shutil.copytree(_BUILT[key].name, root, dirs_exist_ok=True)


def run_here(
    main: Callable[[], object], argv: list[str]
) -> "subprocess.CompletedProcess[str]":
    """What `python ARGV` gives, with `main` run in this process: a new Python
    takes a quarter of a second on Windows."""
    streams = [io.TextIOWrapper(io.BytesIO(), encoding="utf-8") for _ in range(2)]
    before = sys.argv
    sys.argv = argv
    code: object
    try:
        with (
            contextlib.redirect_stdout(streams[0]),
            contextlib.redirect_stderr(streams[1]),
        ):
            code = main()
    except SystemExit as stop:
        code = stop.code
    except Exception:  # noqa: BLE001 (as python would: print it, exit 1)
        streams[1].write(traceback.format_exc())
        code = 1
    finally:
        sys.argv = before
    for stream in streams:
        stream.seek(0)
    status = code if isinstance(code, int) else int(code is not None)
    return subprocess.CompletedProcess(argv, status, *(s.read() for s in streams))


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
            [sh, str(HOOK), *name.split()],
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


def loose_mkdir(folder: Path) -> str:
    """A PATH whose `mkdir` tells everyone who asks at the same time that they made the
    folder, as uutils coreutils 0.8.0 does (Ubuntu 26.04, D57)."""
    real = subprocess.run(
        [find_sh(), "-c", "command -v mkdir"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    folder.mkdir()
    (folder / "mkdir").write_text(
        f"""#!/bin/sh
case $1 in -*) exec {real} "$@" ;; esac
[ ! -e "$1" ] || exit 1
sleep 0.3
{real} "$1" 2>/dev/null || [ -d "$1" ]
""",
        encoding="utf-8",
        newline="\n",
    )
    (folder / "mkdir").chmod(0o755)
    return f"{folder}{os.pathsep}{os.environ['PATH']}"
