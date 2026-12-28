"""The hook and the scripts read one profile the same way (plan audit-fixes AF2).

The hook has its own small reader (one file, no sourced helper), so each
case drives the hook and holds it to what `tt_check.sh profile` prints."""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import find_sh

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py
SKILL = Path(__file__).resolve().parents[1] / "skills/tientien-mode"
CHECK = SKILL / "scripts/tt_check.sh"
RESOLVE = SKILL / "scripts/tt_resolve.sh"


def _project(tmp: Path, profile: str, mode: str = "") -> Path:
    (tmp / ".tientien/state").mkdir(parents=True)
    (tmp / ".tientien/profile.yaml").write_text(profile, encoding="utf-8")
    if mode:
        (tmp / ".tientien/state/mode").write_text(mode, encoding="utf-8")
    return tmp


def _sh(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _push(run_hook: RunHook, root: Path) -> str:
    event = {"tool_input": {"command": "git push"}, "cwd": str(root)}
    return run_hook("halt-guard", event)


BLOCK_OFF = "hooks:\n  halt_guard: off\n"


@pytest.mark.parametrize(
    "hooks",
    [
        BLOCK_OFF,
        "hooks: {halt_guard: off}\n",
        "hooks: { friction: on, 'halt_guard' : \"off\" } # quiet\n",
        "hooks: # quiet\n  friction: on\n  # note\n  halt_guard: 'off' # x\n",
        # AB8 of agents-block-rules.md: quotes, and one that opens nothing
        'hooks: {friction: "a, b", halt_guard: off}\n',
        "hooks: {friction: don't, halt_guard: off}\n",
    ],
)
def test_a_hook_switched_off_is_off_in_every_form(
    tmp_path: Path, run_hook: RunHook, hooks: str
) -> None:
    root = _project(tmp_path, "done: x\n" + hooks)
    assert "hooks.halt_guard=off" in _sh(CHECK, "profile", "--root", str(root)).stdout
    # the switch works only in the personal file, untracked (SPEC R26)
    assert _push(run_hook, root) != ""
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / ".tientien/profile.local.yaml").write_text(hooks, encoding="utf-8")
    assert _push(run_hook, root) == ""


@pytest.mark.parametrize(
    "hooks",
    [
        "hooks: {halt_guard: on}\n",
        "hooks: {friction: off}\n",
        "hooks: {friction: off}\nroles:\n  halt_guard: off\n",  # another block's key
        "hooks:\n  friction: off\nroles: {halt_guard: off}\n",
        'hooks: {friction: "x, halt_guard: off"}\n',  # AB8: one quoted value
        "hooks: {friction: 'x, halt_guard: off'}\n",
    ],
)
def test_other_values_leave_the_hook_on(
    tmp_path: Path, run_hook: RunHook, hooks: str
) -> None:
    root = _project(tmp_path, "done: x\n" + hooks)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / ".tientien/profile.local.yaml").write_text(hooks, encoding="utf-8")
    assert _push(run_hook, root) != ""
    profile = _sh(CHECK, "profile", "--root", str(root)).stdout
    assert "hooks.halt_guard=off" not in profile


def test_chat_language_in_a_flow_map(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "done: x\nlanguage: {chat: vi, files: en}\n")
    reason = json.loads(_push(run_hook, root))["hookSpecificOutput"]
    assert reason["permissionDecisionReason"].startswith("Đẩy code")


@pytest.mark.parametrize("done", ["sh -c 'make  # all'", "'make check' # all"])
def test_a_quoted_hash_or_quote_is_part_of_the_value(
    tmp_path: Path, run_hook: RunHook, done: str
) -> None:
    root = _project(tmp_path, f"done: {done}\n")
    normalized = _sh(CHECK, "profile", "--root", str(root)).stdout
    value = normalized.splitlines()[0].removeprefix("done=")
    event = {
        "hook_event_name": "PostToolUseFailure",
        "cwd": str(root),
        "tool_input": {"command": value},
        "error": "Exit code 1\nboom",
    }
    local = root / ".tientien/profile.local.yaml"
    local.write_text("hooks: {friction: on}\n", encoding="utf-8")
    run_hook("friction", event)
    log = (root / ".tientien/state/friction.md").read_text(encoding="utf-8")
    assert f"| `{value}` exit 1: boom |" in log


@pytest.mark.parametrize(
    "setting",
    [
        "context_window: 0",
        "context_budget: 0",
        "context_budget: 0k",
        "context_window: 2",
    ],
)
def test_the_budget_hook_never_divides_by_zero(
    tmp_path: Path, run_hook: RunHook, setting: str
) -> None:
    root = _project(tmp_path, f"done: x\n{setting}\n")
    usage = {"message": {"usage": {"input_tokens": 90_000}}}
    (tmp_path / "t.jsonl").write_text(json.dumps(usage) + "\n", encoding="utf-8")
    event = {
        "hook_event_name": "UserPromptSubmit",
        "transcript_path": str(tmp_path / "t.jsonl"),
        "cwd": str(root),
    }
    out = run_hook("context-budget", event)
    assert "Context 90k tokens" in out
    assert not (root / ".tientien/state/hook.log").exists()


@pytest.mark.parametrize("key", ["context_window", "context_budget"])
def test_the_check_refuses_a_zero_token_count(tmp_path: Path, key: str) -> None:
    root = _project(tmp_path, f"done: x\n{key}: 0\n")
    out = _sh(CHECK, "--root", str(root)).stdout
    assert f"`{key}` must be a token count above 0" in out


@pytest.mark.parametrize(
    ("state", "profile", "expected"),
    [
        ("Team\n", "mode: team\n", "team"),
        ("teem\n", "mode: team\n", "team"),
        ("teem\n", "", "solo"),
        ("", "mode: teem\n", "solo"),
        ("team\r\n", "mode: solo\n", "team"),
        ("solo\n", "mode: team\n", "solo"),
    ],
)
def test_an_unknown_mode_counts_as_unset(
    tmp_path: Path, run_hook: RunHook, state: str, profile: str, expected: str
) -> None:
    root = _project(tmp_path, f"done: x\n{profile}bricks: []\n", state)
    start = run_hook("session-state", {"cwd": str(root)})
    assert f"- mode: {expected}" in start
    header = _sh(RESOLVE, "--host", "claude-code", "--root", str(root)).stdout
    assert f", mode {expected}, " in header.splitlines()[0]
