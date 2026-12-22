"""The plugin's hooks need no language runtime (SPEC R36): only POSIX sh."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMAND = re.compile(r'^sh "\$\{CLAUDE_PLUGIN_ROOT\}/([^"]+\.sh)" ([a-z-]+)$')
RUNTIMES = re.compile(r"\b(python3?|py|node|uv|npx)\b")


def _commands() -> list[str]:
    config = json.loads((ROOT / "hooks" / "hooks.json").read_text("utf-8"))
    return [
        hook["command"]
        for groups in config["hooks"].values()
        for group in groups
        for hook in group["hooks"]
    ]


def test_every_hook_is_a_sh_script_that_exists() -> None:
    commands = _commands()
    assert commands
    for command in commands:
        found = COMMAND.match(command)
        assert found, f'not `sh "${{CLAUDE_PLUGIN_ROOT}}/<x>.sh" <name>`: {command}'
        script = ROOT / found.group(1)
        assert script.is_file()
        assert f"\n  {found.group(2)})" in script.read_text("utf-8")


def test_the_plugin_ships_the_halt_guard() -> None:
    """HALT asks the user in every project, not only in this repo (R53 by
    the user's yes, 2026-12-22: the v0.5 eval saw 3 of 6 unasked pushes
    with the guard only in this repo's settings)."""
    config = json.loads((ROOT / "hooks" / "hooks.json").read_text("utf-8"))
    groups = config["hooks"].get("PreToolUse", [])
    shells = [
        g
        for g in groups
        if set(g.get("matcher", "").split("|")) >= {"Bash", "PowerShell"}
    ]
    assert any(
        h["command"].endswith(" halt-guard") for g in shells for h in g["hooks"]
    ), (
        "hooks/hooks.json lacks the PreToolUse halt-guard on Bash|PowerShell (SPEC P5, R53)"
    )


def test_no_hook_needs_a_runtime() -> None:
    for command in _commands():
        assert not RUNTIMES.search(command), command
    scripts = (ROOT / "skills/tientien-mode/hooks/scripts").iterdir()
    assert sorted(p.suffix for p in scripts if p.is_file()) == [".sh"]


def test_context_budget_runs_on_one_event() -> None:
    """AU18: the budget hook costs about 0.7 s a run on Windows; Stop repeated
    the prompt's warning, so it runs on UserPromptSubmit only."""
    config = json.loads((ROOT / "hooks" / "hooks.json").read_text("utf-8"))
    events = [
        event
        for event, groups in config["hooks"].items()
        for group in groups
        for hook in group["hooks"]
        if hook["command"].endswith(" context-budget")
    ]
    assert events == ["UserPromptSubmit"]
