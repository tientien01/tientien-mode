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


ON = "hooks: {friction: on}\n"


def _project(
    root: Path,
    profile: str = "done: bash scripts/check.sh\n",
    personal: str | None = ON,
) -> Path:
    """A project whose person turned the log on, unless `personal` differs."""
    (root / ".tientien" / "state").mkdir(parents=True)
    (root / ".tientien" / "profile.yaml").write_text(profile, encoding="utf-8")
    if personal is not None:
        local = root / ".tientien" / "profile.local.yaml"
        local.write_text(personal, encoding="utf-8")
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


def _success(root: Path, command: str, stdout: str) -> dict[str, object]:
    """A pipe or `; echo` hides the exit status: the host sends PostToolUse."""
    return {
        "hook_event_name": "PostToolUse",
        "cwd": str(root),
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "tool_response": {"stdout": stdout, "stderr": "", "interrupted": False},
    }


# Shapes measured in this repo's transcripts (2026-12-21): 5 of 6 failing
# done-command runs were piped or echoed, so the host saw exit 0.
@pytest.mark.parametrize(
    ("command", "stdout", "code"),
    [
        ("bash scripts/check.sh 2>&1 | tail -15", "x\n1 failed, 243 passed in 9s", "?"),
        ("bash scripts/check.sh; echo exit=$?", "test_b FAILED\nexit=3", "3"),
        ("bash scripts/check.sh 2>&1 | grep rror", "Found 2 errors in 1 file", "?"),
        ("bash scripts/check.sh | tail -3", "FAILED tests/t.py::test_b - x", "?"),
        ('bash scripts/check.sh >log; echo "exit code $?"', "exit code 2", "2"),
        ('cd "d:/p" && bash scripts/check.sh 2>&1 | tail', "3 failed", "?"),
        ('cd "d:/p"; bash scripts/check.sh | tail', "ERROR: lint", "?"),
    ],
)
def test_masked_failing_done_command_appends_one_line(
    tmp_path: Path, run_hook: RunHook, command: str, stdout: str, code: str
) -> None:
    friction = _project(tmp_path)
    assert run_hook("friction", _success(tmp_path, command, stdout)) == ""

    lines = _lines(friction)
    assert len(lines) == 1
    _, signal, evidence, rule = (p.strip() for p in lines[0][2:].split(" | "))
    assert signal == "check failed"
    assert evidence.startswith(f"`bash scripts/check.sh` exit {code}: ")
    assert rule == "-"


@pytest.mark.parametrize(
    "stdout",
    [
        "244 passed in 9s",
        "All checks passed!",
        "0 failed, 12 passed",
        "exit=0",
        "tests/test_x.py::test_error_handling PASSED",
        "Success: no issues found in 30 source files",
        "check: claude CLI not found; skipped plugin validation",
        # False hits found by the branch review (2026-12-21):
        "ERROR-free run",
        "error_count=0",
        "error cases covered",
        "Error: something noisy\nexit 0",
    ],
)
def test_masked_passing_done_command_appends_nothing(
    tmp_path: Path, run_hook: RunHook, stdout: str
) -> None:
    friction = _project(tmp_path)
    run_hook("friction", _success(tmp_path, "bash scripts/check.sh | tail", stdout))
    assert _lines(friction) == []


def test_other_command_with_failure_output_appends_nothing(
    tmp_path: Path, run_hook: RunHook
) -> None:
    friction = _project(tmp_path)
    run_hook("friction", _success(tmp_path, "uv run pytest | tail", "1 failed"))
    assert _lines(friction) == []


# A command that only names the done command (a grep, a probe of this
# hook) is not a run of it: a review subagent's probes wrote two false
# lines into this repo's friction file (measured 2026-12-21).
@pytest.mark.parametrize(
    "command",
    [
        'grep -rn "bash scripts/check.sh" docs',
        'printf \'{"command":"bash scripts/check.sh"}\' | sh tt_hook.sh friction',
        "echo run bash scripts/check.sh later; exit 1",
    ],
)
def test_command_that_only_names_the_done_command_appends_nothing(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    friction = _project(tmp_path)
    run_hook("friction", _success(tmp_path, command, "x exit=1\n2 failed"))
    run_hook("friction", _failure(tmp_path, command, FAILED))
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
        # `tr` lower-cases ASCII only: a capital first letter that is not
        # ASCII must still match (branch review, 2026-12-21).
        "Ý tôi là file khác cơ",
        "Ý của tôi là một file duy nhất",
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
        # Host-delivered agent reports and notifications reach the hook as
        # prompts; one quoting "Ý tôi là" fired it (measured 2026-12-21).
        '<agent-message from="a1">\n[Subagent hand-back] prompt `Ý tôi là` …',
        "<task-notification>\n<summary>revert done, sai rồi</summary>",
        "[SYSTEM NOTIFICATION - NOT USER INPUT]\nundo that",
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


@pytest.mark.parametrize(
    "personal",
    [
        None,
        "",
        "hooks:\n",
        *(f"hooks: {{friction: {v}}}\n" for v in ("off", "false", "no", "nope", "On")),
        ON + "a stray line\n",  # a file with a slip turns nothing on
    ],
)
@pytest.mark.parametrize("shared", ["", ON])
def test_off_unless_the_person_turns_it_on(
    tmp_path: Path,
    run_hook: RunHook,
    run_hook_raw: RunHookRaw,
    shared: str,
    personal: str | None,
) -> None:
    """R24 (AU29): nothing is written or said, whatever the shared profile
    says: a cloned repo cannot start recording what someone types."""
    done = "done: bash scripts/check.sh\n"
    friction = _project(tmp_path, done + shared, personal)
    friction.unlink()
    failure = _failure(tmp_path, "bash scripts/check.sh", FAILED)
    assert run_hook("friction", failure) == ""
    masked = _success(tmp_path, "bash scripts/check.sh | tail", "1 failed")
    assert run_hook("friction", masked) == ""
    assert _prompt(run_hook_raw, tmp_path, "sai rồi") == ""
    assert not friction.exists()


@pytest.mark.parametrize("value", ["on", "yes", "true", "'on' # mine"])
def test_the_personal_file_turns_it_on(
    tmp_path: Path, run_hook: RunHook, value: str
) -> None:
    """The positive twin; the shared profile does not overrule it."""
    done = "done: bash scripts/check.sh\n"
    off = done + "hooks: {friction: off}\n"
    friction = _project(tmp_path, off, f"hooks:\n  friction: {value}\n")
    run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))
    assert len(_lines(friction)) == 1


def test_no_text_tells_the_agent_to_write_the_log_when_it_is_off() -> None:
    """R24 (AU29): in what the agent follows, each paragraph or list item that
    names the file says that it counts only when the log is on."""
    skill = Path(__file__).resolve().parents[1] / "skills/tientien-mode"
    files = [skill / "SKILL.md", skill / "worker.md"]
    for folder in ("core", "playbooks", "fallbacks", "roles", "references"):
        files += (skill / folder).rglob("*.md")
    named = [
        (path.name, " ".join(block.split()))
        for path in files
        for block in re.split(
            r"\n\s*\n|\n(?=\s*(?:- |\d+\. |\|))", path.read_text("utf-8")
        )
        if "friction.md" in block
    ]
    assert named, "no text names the log: this test checks nothing"
    assert [x for x in named if "log is on" not in x[1]] == []
    # and each order to write there carries the condition itself
    orders = [
        sentence
        for path in files
        for sentence in re.split(
            r"(?<=[.;:])\s", " ".join(path.read_text("utf-8").split())
        )
        if re.search(r"\b(append|add|write)\b", sentence, re.IGNORECASE)
        and re.search(r"friction|`reviewed`", sentence)
    ]
    assert orders
    condition = re.compile(r"\b(when|while) the (friction )?log is on", re.IGNORECASE)
    assert [x for x in orders if not condition.search(x)] == []


def test_write_error_goes_to_the_hook_log(tmp_path: Path, run_hook: RunHook) -> None:
    """AU5: an error is logged, never printed to the host."""
    friction = _project(tmp_path)
    friction.unlink()
    friction.mkdir()  # appending to a directory fails

    out = run_hook("friction", _failure(tmp_path, "bash scripts/check.sh", FAILED))

    assert out == ""
    log = tmp_path / ".tientien" / "state" / "hook.log"
    assert log.read_text(encoding="utf-8").strip() != ""


def test_kind_list_is_the_same_in_template_and_hook() -> None:
    """HI2: the kinds session start counts are the kinds the template lists,
    and both strings the friction hook writes are kinds."""
    skill = Path(__file__).resolve().parents[1] / "skills/tientien-mode"
    hook = (skill / "hooks/scripts/tt_hook.sh").read_text(encoding="utf-8")
    template = (skill / "templates/friction.md").read_text(encoding="utf-8")
    listed = re.search(r"^FRICTION_KINDS='([^']*)'", hook, re.MULTILINE)
    assert listed, "tt_hook.sh lost FRICTION_KINDS"
    kinds = listed.group(1).split("|")
    in_template = re.findall(r"`([a-z ]+)`", template.split("Anything else")[0])
    assert [k for k in in_template if k != "reviewed"] == kinds
    assert {"check failed", "user corrected the agent"} <= set(kinds)
