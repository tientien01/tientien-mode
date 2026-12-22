"""The output filter rewrites a test or build command so the agent reads a cut (E6).

Positive and negative proofs (R28): a long output is cut to its head, the
failure lines in between and its tail, with the full log kept and the exit
status unchanged; a short output, a command that is not a runner, a
background command and a profile that turns the hook off are left alone.
"""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

from conftest import find_sh

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py


def _project(root: Path, profile: str = "done: sh check.sh\n") -> None:
    (root / ".tientien" / "state").mkdir(parents=True)
    (root / ".tientien" / "profile.yaml").write_text(profile, encoding="utf-8")


def _event(root: Path, command: str, **extra: object) -> dict[str, object]:
    return {
        "hook_event_name": "PreToolUse",
        "cwd": str(root),
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "run", **extra},
    }


def _rewrite(run_hook: RunHook, root: Path, command: str, **extra: object) -> str:
    out = run_hook("output-filter", _event(root, command, **extra))
    return out


def _run(root: Path, command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), "-c", command],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _check_sh(root: Path, ok_lines: int, fail_at: int, code: int) -> None:
    lines = [f"echo 'test_{i:04d} ... ok'" for i in range(ok_lines)]
    lines.insert(fail_at, "echo 'FAIL: test_mid (AssertionError: 1 != 2)'")
    lines.append(f"exit {code}")
    (root / "check.sh").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _logs(root: Path) -> list[Path]:
    folder = root / ".tientien" / "state" / "output"
    return sorted(folder.glob("*.log")) if folder.is_dir() else []


def test_long_output_is_cut_and_the_failure_in_the_middle_kept(
    tmp_path: Path, run_hook: RunHook
) -> None:
    _project(tmp_path)
    _check_sh(tmp_path, ok_lines=400, fail_at=200, code=1)
    out = _rewrite(run_hook, tmp_path, "sh check.sh # all", timeout=5000)
    new = json.loads(out)["hookSpecificOutput"]
    assert "permissionDecision" not in new  # the user's rules still apply
    tool_input = new["updatedInput"]
    assert tool_input["description"] == "run"
    assert tool_input["timeout"] == 5000
    done = _run(tmp_path, tool_input["command"])
    assert done.returncode == 1
    shown = done.stdout.splitlines()
    assert shown[0].startswith("[tt output-filter: 401 lines")
    assert any("FAIL: test_mid" in line for line in shown)
    assert "test_0000 ... ok" in shown
    assert "test_0399 ... ok" in shown
    assert "test_0100 ... ok" not in shown
    assert len(shown) < 100
    (log,) = _logs(tmp_path)
    assert str(log.name) in shown[0]
    assert "test_0100 ... ok" in log.read_text(encoding="utf-8")


def test_exit_in_the_command_does_not_skip_the_cut(
    tmp_path: Path, run_hook: RunHook
) -> None:
    _project(tmp_path)
    _check_sh(tmp_path, ok_lines=300, fail_at=150, code=0)
    out = _rewrite(run_hook, tmp_path, "sh check.sh; exit 7")
    done = _run(
        tmp_path, json.loads(out)["hookSpecificOutput"]["updatedInput"]["command"]
    )
    assert done.returncode == 7
    assert "FAIL: test_mid" in done.stdout


def test_short_output_is_shown_whole_and_no_log_kept(
    tmp_path: Path, run_hook: RunHook
) -> None:
    _project(tmp_path)
    (tmp_path / "check.sh").write_text("echo 'Ran 3 tests'\nexit 4\n", encoding="utf-8")
    out = _rewrite(run_hook, tmp_path, "sh check.sh")
    done = _run(
        tmp_path, json.loads(out)["hookSpecificOutput"]["updatedInput"]["command"]
    )
    assert done.returncode == 4
    assert done.stdout == "Ran 3 tests\n"
    assert _logs(tmp_path) == []


def test_a_runner_outside_the_done_command_is_wrapped(
    tmp_path: Path, run_hook: RunHook
) -> None:
    _project(tmp_path)
    assert _rewrite(run_hook, tmp_path, "cd app && python -m pytest -q")


def test_other_commands_are_left_alone(tmp_path: Path, run_hook: RunHook) -> None:
    _project(tmp_path)
    assert _rewrite(run_hook, tmp_path, "git status --short") == ""
    assert _rewrite(run_hook, tmp_path, "ls -la") == ""


def test_background_commands_are_left_alone(tmp_path: Path, run_hook: RunHook) -> None:
    _project(tmp_path)
    assert _rewrite(run_hook, tmp_path, "sh check.sh", run_in_background=True) == ""


def test_off_in_the_profile_and_no_profile(tmp_path: Path, run_hook: RunHook) -> None:
    _project(tmp_path, "done: sh check.sh\nhooks:\n  output_filter: off\n")
    assert _rewrite(run_hook, tmp_path, "sh check.sh") == ""
    bare = tmp_path / "bare"
    bare.mkdir()
    assert _rewrite(run_hook, bare, "sh check.sh") == ""
