"""The context-budget hook warns past 40 % of the context window (SPEC R36)."""

import json
from collections.abc import Callable
from pathlib import Path

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py

COMPACT = (",", ":")  # Claude Code writes transcripts without spaces


def _project(tmp: Path, profile: str = "done: x\n") -> Path:
    (tmp / ".tientien").mkdir(exist_ok=True)
    (tmp / ".tientien" / "profile.yaml").write_text(profile, "utf-8")
    return tmp


def _transcript(tmp: Path, cache_read: int, compact: bool = False) -> str:
    path = tmp / "t.jsonl"
    rows = [
        {"type": "user", "message": {"content": "hi"}},
        {"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 1}}},
        {
            "type": "assistant",
            "message": {
                "usage": {
                    "input_tokens": 10,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": cache_read,
                    "output_tokens": 999_999,
                }
            },
        },
        # a later line that only quotes the word inside text: not a usage record
        {"type": "user", "message": {"content": 'x "usage": {"input_tokens": 9}'}},
    ]
    dump = (lambda r: json.dumps(r, separators=COMPACT)) if compact else json.dumps
    path.write_text("\n".join(map(dump, rows)) + "\n", encoding="utf-8")
    return str(path)


def _stop(run_hook: RunHook, root: Path, transcript: str, **env: str) -> str:
    event = {"transcript_path": transcript, "hook_event_name": "Stop", "cwd": str(root)}
    return run_hook("context-budget", event, **env)


def test_silent_outside_a_tientien_project(tmp_path: Path, run_hook: RunHook) -> None:
    t = _transcript(tmp_path, 450_000)  # over budget, but no profile in cwd
    assert _stop(run_hook, tmp_path, t) == ""


def test_default_is_40_percent_of_a_200k_window(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _project(tmp_path)
    assert _stop(run_hook, root, _transcript(tmp_path, 70_000)) == ""

    out = json.loads(_stop(run_hook, root, _transcript(tmp_path, 90_000)))
    assert out["systemMessage"].startswith("Context 90k tokens > 80k")


def test_compact_transcript_and_quoted_usage_text(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _project(tmp_path)
    out = _stop(run_hook, root, _transcript(tmp_path, 90_000, compact=True))
    assert json.loads(out)["systemMessage"].startswith("Context 90k tokens")


def test_window_from_the_profile(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "done: x\ncontext_window: 1000000 # 1M model\n")
    assert _stop(run_hook, root, _transcript(tmp_path, 350_000)) == ""

    out = json.loads(_stop(run_hook, root, _transcript(tmp_path, 450_000)))
    assert out["systemMessage"].startswith("Context 450k tokens > 400k")


def test_leading_zeros_are_decimal(tmp_path: Path, run_hook: RunHook) -> None:
    """AU5: `0800k` is 800k, not an octal error that falls back to 200k."""
    root = _project(tmp_path, "done: x\ncontext_window: 0800k\n")
    assert _stop(run_hook, root, _transcript(tmp_path, 300_000)) == ""

    out = json.loads(_stop(run_hook, root, _transcript(tmp_path, 330_000)))
    assert out["systemMessage"].startswith("Context 330k tokens > 320k")


def test_window_from_the_host_env(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    t = _transcript(tmp_path, 350_000)
    assert _stop(run_hook, root, t, CLAUDE_CODE_MAX_CONTEXT_TOKENS="1000000") == ""


def test_absolute_budget_wins(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(
        tmp_path, "done: x\ncontext_window: 1000000\ncontext_budget: 50000\n"
    )
    out = json.loads(_stop(run_hook, root, _transcript(tmp_path, 60_000)))
    assert out["systemMessage"].startswith("Context 60k tokens > 50k")


def test_tells_the_agent_on_prompt_submit(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    event = {
        "transcript_path": _transcript(tmp_path, 90_000),
        "hook_event_name": "UserPromptSubmit",
        "cwd": str(root),
    }
    out = json.loads(run_hook("context-budget", event))["hookSpecificOutput"]
    assert out["hookEventName"] == "UserPromptSubmit"
    assert "90k" in out["additionalContext"]


def test_switched_off_in_the_profile(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "hooks:\n  context_budget: off\n")
    assert _stop(run_hook, root, _transcript(tmp_path, 450_000)) == ""


def test_silent_without_transcript(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    assert (
        run_hook("context-budget", {"hook_event_name": "Stop", "cwd": str(root)}) == ""
    )
    assert _stop(run_hook, root, str(tmp_path / "missing.jsonl")) == ""


def _prompt(run_hook: RunHook, root: Path, transcript: str, session: str = "s1") -> str:
    event = {
        "transcript_path": transcript,
        "hook_event_name": "UserPromptSubmit",
        "session_id": session,
        "cwd": str(root),
    }
    return run_hook("context-budget", event)


def test_warns_once_per_threshold_crossing(tmp_path: Path, run_hook: RunHook) -> None:
    """AU18: the same band in the same session warns once; the next band warns."""
    root = _project(tmp_path)  # 80k limit
    first = json.loads(_prompt(run_hook, root, _transcript(tmp_path, 90_000)))
    assert "90k" in first["hookSpecificOutput"]["additionalContext"]
    assert first["systemMessage"].startswith("Context 90k tokens > 80k")

    assert _prompt(run_hook, root, _transcript(tmp_path, 120_000)) == ""

    second = json.loads(_prompt(run_hook, root, _transcript(tmp_path, 170_000)))
    assert "170k" in second["hookSpecificOutput"]["additionalContext"]
    assert _prompt(run_hook, root, _transcript(tmp_path, 175_000)) == ""


def test_warns_again_after_the_context_shrinks(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """After /compact drops the context under the limit, a new crossing warns."""
    root = _project(tmp_path)
    assert _prompt(run_hook, root, _transcript(tmp_path, 90_000)) != ""
    assert _prompt(run_hook, root, _transcript(tmp_path, 30_000)) == ""
    assert _prompt(run_hook, root, _transcript(tmp_path, 90_000)) != ""


def test_each_session_warns_on_its_own(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    assert _prompt(run_hook, root, _transcript(tmp_path, 90_000), "s1") != ""
    assert _prompt(run_hook, root, _transcript(tmp_path, 90_000), "s2") != ""
    assert _prompt(run_hook, root, _transcript(tmp_path, 90_000), "s1") != ""
