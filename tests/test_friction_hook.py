"""The friction hook records a failing done command and flags corrections (SPEC R24).

Positive and negative proofs for each event (R28): a failing done command
appends one line, a passing or unrelated command appends none; a message
that corrects the agent gets a reminder, an ordinary one gets nothing.
"""

import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py
# the `run_hook_raw` fixture: (hook name, raw stdin, cwd) -> CompletedProcess
RunHookRaw = Callable[[str, str, Path], subprocess.CompletedProcess[str]]

HEADER = "# Friction log\n\nFormat: `- YYYY-MM-DD | signal | evidence | rule`\n"


def _project(root: Path, profile: str = "done: bash scripts/check.sh\n") -> Path:
    (root / ".tientien" / "state").mkdir(parents=True)
    (root / ".tientien" / "profile.yaml").write_text(profile, encoding="utf-8")
    friction = root / ".tientien" / "state" / "friction.md"
    friction.write_text(HEADER, encoding="utf-8")
    return friction


def _failure(
    root: Path, command: str, error: str, tool: str = "Bash"
) -> dict[str, object]:
    return {
        "hook_event_name": "PostToolUseFailure",
        "cwd": str(root),
        "tool_name": tool,
        "tool_input": {"command": command, "description": "run"},
        "error": error,
        "is_interrupt": False,
    }


def _prompt(run_hook_raw: RunHookRaw, root: Path, text: str) -> str:
    """Claude Code sends the prompt as raw UTF-8, not \\u escapes (probe, 2026-12-19)."""
    event = {"hook_event_name": "UserPromptSubmit", "cwd": str(root), "prompt": text}
    result = run_hook_raw("friction", json.dumps(event, ensure_ascii=False), root)
    assert (result.returncode, result.stderr) == (0, "")
    return result.stdout


def _lines(friction: Path) -> list[str]:
    return [
        line
        for line in friction.read_text(encoding="utf-8").splitlines()
        if line.startswith("- ")
    ]


FAILED = (
    "Exit code 1\n"
    "tests/test_x.py::test_a PASSED\n"
    "FAILED tests/test_x.py::test_b - assert 1 == 2\n"
    "1 failed, 243 passed in 50s"
)


def test_failing_done_command_appends_one_line(
    tmp_path: Path, run_hook: RunHook
) -> None:
    friction = _project(tmp_path)
    out = run_hook(
        "friction", _failure(tmp_path, "bash scripts/check.sh 2>&1 | tail", FAILED)
    )

    assert out == ""
    lines = _lines(friction)
    assert len(lines) == 1
    date, signal, evidence, rule = (p.strip() for p in lines[0][2:].split(" | "))
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)
    assert signal == "check failed"
    assert evidence.startswith("`bash scripts/check.sh` exit 1: ")
    assert "FAILED tests/test_x.py::test_b - assert 1 == 2" in evidence
    assert "PASSED" not in evidence
    assert rule == "-"


def test_powershell_failure_counts_too(tmp_path: Path, run_hook: RunHook) -> None:
    friction = _project(tmp_path)
    run_hook(
        "friction", _failure(tmp_path, "bash scripts/check.sh", FAILED, "PowerShell")
    )
    assert len(_lines(friction)) == 1


def test_evidence_keeps_the_field_separator_out(
    tmp_path: Path, run_hook: RunHook
) -> None:
    friction = _project(tmp_path)
    error = "Exit code 2\nerror: a | b\n" + "x" * 500
    run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", error))

    line = _lines(friction)[0]
    assert line.count(" | ") == 3
    assert len(line) < 320


@pytest.mark.parametrize(
    "command",
    ["uv run pytest tests/test_x.py", "git push --dry-run", "echo bash scripts/check"],
)
def test_other_failing_commands_append_nothing(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    friction = _project(tmp_path)
    assert run_hook("friction", _failure(tmp_path, command, FAILED)) == ""
    assert _lines(friction) == []


def test_passing_done_command_appends_nothing(
    tmp_path: Path, run_hook: RunHook
) -> None:
    friction = _project(tmp_path)
    event = {
        "hook_event_name": "PostToolUse",
        "cwd": str(tmp_path),
        "tool_name": "Bash",
        "tool_input": {"command": "bash scripts/check.sh"},
        "tool_response": {"stdout": "244 passed", "stderr": ""},
    }
    assert run_hook("friction", event) == ""
    assert _lines(friction) == []


def test_no_done_command_in_the_profile_appends_nothing(
    tmp_path: Path, run_hook: RunHook
) -> None:
    friction = _project(tmp_path, profile="mode: solo\n")
    run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))
    assert _lines(friction) == []


def test_missing_friction_file_is_created(tmp_path: Path, run_hook: RunHook) -> None:
    friction = _project(tmp_path)
    friction.unlink()
    run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))
    assert len(_lines(friction)) == 1


def _context(out: str) -> str:
    data = json.loads(out)
    assert data["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"
    return str(data["hookSpecificOutput"]["additionalContext"])


@pytest.mark.parametrize(
    "text",
    [
        "ý của tôi là bạn hãy tạo 1 file duy nhất",
        "Sai rồi, file đó không phải cái tôi cần",
        "không phải vậy, làm lại đi",
        "That's not what I asked for",
        "No, I meant the other branch",
        "please revert that change",
    ],
)
def test_correction_gets_a_prefilled_line(
    tmp_path: Path, run_hook_raw: RunHookRaw, text: str
) -> None:
    friction = _project(tmp_path)
    context = _context(_prompt(run_hook_raw, tmp_path, text))

    assert ".tientien/state/friction.md" in context
    assert "| user corrected the agent |" in context
    assert text[:40] in context
    assert _lines(friction) == []  # a correction needs judgment: remind only


@pytest.mark.parametrize(
    "text",
    [
        "okee làm việc 1 và 2 giúp tôi đi",
        "task tiếp theo của tôi là gì",
        "đúng rồi, tiếp tục",
        "Add a test for the parser",
        "what does the wrong-file check do?",
    ],
)
def test_ordinary_message_gets_nothing(
    tmp_path: Path, run_hook_raw: RunHookRaw, text: str
) -> None:
    _project(tmp_path)
    assert _prompt(run_hook_raw, tmp_path, text) == ""


def test_prompt_quote_is_valid_json(tmp_path: Path, run_hook_raw: RunHookRaw) -> None:
    _project(tmp_path)
    text = 'Sai rồi: "a | b" \\ c\tend'
    context = _context(_prompt(run_hook_raw, tmp_path, text))
    assert "a / b" in context


def test_silent_without_tientien(
    tmp_path: Path, run_hook: RunHook, run_hook_raw: RunHookRaw
) -> None:
    assert (
        run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED)) == ""
    )
    assert _prompt(run_hook_raw, tmp_path, "sai rồi") == ""
    assert not (tmp_path / ".tientien").exists()


def test_switched_off_in_the_profile(
    tmp_path: Path, run_hook: RunHook, run_hook_raw: RunHookRaw
) -> None:
    friction = _project(
        tmp_path, profile="done: bash scripts/check.sh\nhooks:\n  friction: off\n"
    )
    run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))
    assert _prompt(run_hook_raw, tmp_path, "sai rồi") == ""
    assert _lines(friction) == []


def test_write_error_goes_to_the_hook_log(tmp_path: Path, run_hook: RunHook) -> None:
    """AU5: an error is logged, never printed to the host."""
    friction = _project(tmp_path)
    friction.unlink()
    friction.mkdir()  # appending to a directory fails

    out = run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))

    assert out == ""
    log = tmp_path / ".tientien" / "state" / "hook.log"
    assert log.read_text(encoding="utf-8").strip() != ""
