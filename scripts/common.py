"""Helpers for this repo's Python dev tooling (doctor). Not shipped (R54).

- load_yaml / load_json / load_profile: parse a file or raise ScriptError.
- run_main: turn a ScriptError (or a bad file) into one stderr line, exit 2.
"""

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any


class ScriptError(Exception):
    """A user-facing failure: printed as one line, no traceback."""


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
