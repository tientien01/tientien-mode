"""Helpers shared by the tientien-mode scripts. Stdlib only at import time.

- find_sh: the POSIX `sh` the hooks run with (SPEC R36).
- default_branch: the repository's default branch, read from git (SPEC R8).
- load_yaml / load_json / load_profile: parse a file or raise ScriptError.
- run_main: turn a ScriptError (or a bad file) into one stderr line, exit 2.
"""

import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

GIT_BASH_HELP = (
    "hooks need POSIX sh; on Windows install Git for Windows (Git Bash), "
    "https://git-scm.com/downloads/win, then restart the agent"
)


class ScriptError(Exception):
    """A user-facing failure: printed as one line, no traceback."""


def _run(*cmd: str, cwd: Path | None = None) -> str | None:
    try:
        out = subprocess.run(
            list(cmd), cwd=cwd, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def find_sh() -> str | None:
    """`sh` on PATH, else Git for Windows' copy (what Claude Code uses there)."""
    found = shutil.which("sh")
    if found:
        return found
    git = shutil.which("git")
    exec_path = (
        _run(git, "--exec-path") if git else None
    )  # <Git>/mingw64/libexec/git-core
    if not exec_path or len(Path(exec_path).parents) < 3:
        return None
    candidate = Path(exec_path).parents[2] / "bin" / "sh.exe"
    return str(candidate) if candidate.is_file() else None


def default_branch(root: Path) -> str | None:
    """`origin/HEAD`'s branch, else the current branch, else None (no git)."""
    remote = _run(
        "git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD", cwd=root
    )
    if remote and "/" in remote:
        return remote.split("/", 1)[1]
    return _run("git", "branch", "--show-current", cwd=root) or None


def one_line(err: BaseException) -> str:
    return " ".join(str(err).split())[:200]


def load_yaml(path: Path) -> Any:
    """Parsed YAML of `path`; ScriptError with one line when unreadable."""
    import yaml  # third-party: only the scripts that read YAML need it

    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        mark = getattr(err, "problem_mark", None)
        where = f" line {mark.line + 1}" if mark is not None else ""
        problem = getattr(err, "problem", None) or "cannot parse"
        raise ScriptError(
            f"{path.as_posix()}: invalid YAML{where}: {problem}"
        ) from None
    except (OSError, UnicodeDecodeError) as err:
        raise ScriptError(f"{path.as_posix()}: {one_line(err)}") from None


def load_json(path: Path) -> Any:
    """Parsed JSON of `path`; ScriptError with one line when unreadable."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ScriptError(
            f"{path.as_posix()}: invalid JSON line {err.lineno}: {err.msg}"
        ) from None
    except (OSError, UnicodeDecodeError) as err:
        raise ScriptError(f"{path.as_posix()}: {one_line(err)}") from None


def load_profile(root: Path) -> dict[str, Any]:
    """`.tientien/profile.yaml` as a mapping ({} when missing or empty)."""
    path = root / ".tientien" / "profile.yaml"
    if not path.is_file():
        return {}
    data = load_yaml(path)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ScriptError(f"{path.as_posix()}: the profile must be a mapping of keys")
    return data


def run_main(tool: str, main: Callable[[], int]) -> int:
    """Run `main`; a ScriptError, bad file or failed git call is one line, exit 2."""
    try:
        return main()
    except ScriptError as err:
        print(f"{tool}: {err}", file=sys.stderr)
    except subprocess.CalledProcessError as err:
        detail = (
            " ".join(str(err.stderr or "").split())[:200] or f"exit {err.returncode}"
        )
        cmd = " ".join(map(str, err.cmd)) if isinstance(err.cmd, list) else str(err.cmd)
        print(f"{tool}: `{cmd}` failed: {detail}", file=sys.stderr)
    except (OSError, ValueError) as err:
        print(f"{tool}: {one_line(err)}", file=sys.stderr)
    return 2
