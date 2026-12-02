"""The context-budget hook warns past 400k tokens and stays silent below."""

import json
import subprocess
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "skills/tientien-mode/hooks"
HOOK = HOOKS / "scripts" / "context_budget.py"


def _run(event: dict[str, str]) -> str:
    """Run in a tientien project: `cwd` holds a profile unless the event sets one."""
    if "cwd" not in event:
        project = Path(event["transcript_path"]).parent  # always a tmp_path
        (project / ".tientien").mkdir(exist_ok=True)
        (project / ".tientien" / "profile.yaml").write_text("done: x\n")
        event = {**event, "cwd": str(project)}
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(HOOK)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout


def _transcript(tmp: Path, cache_read: int) -> str:
    path = tmp / "t.jsonl"
    rows = [
        {"type": "user", "message": {"content": "hi"}},
        {"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 1}}},
        {
            "message": {
                "usage": {"input_tokens": 10, "cache_read_input_tokens": cache_read}
            }
        },
        {"type": "user", "message": {"content": []}},
    ]
    path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    return str(path)


def test_silent_outside_a_tientien_project(tmp_path: Path) -> None:
    t = _transcript(tmp_path, 450_000)  # over budget, but no profile in cwd
    event = {"transcript_path": t, "hook_event_name": "Stop", "cwd": str(tmp_path)}
    assert _run(event) == ""


def test_warns_user_and_agent_past_budget(tmp_path: Path) -> None:
    # one measured session peaked at 504k
    t = _transcript(tmp_path, 450_000)
    stop = json.loads(_run({"transcript_path": t, "hook_event_name": "Stop"}))
    assert stop["systemMessage"].startswith("Context 450k tokens > 400k")
    prompt = json.loads(
        _run({"transcript_path": t, "hook_event_name": "UserPromptSubmit"})
    )
    assert "450k" in prompt["hookSpecificOutput"]["additionalContext"]


def test_silent_below_budget_or_without_transcript(tmp_path: Path) -> None:
    t = _transcript(tmp_path, 40_000)
    assert _run({"transcript_path": t, "hook_event_name": "Stop"}) == ""
    assert _run({"hook_event_name": "Stop", "cwd": str(tmp_path)}) == ""
