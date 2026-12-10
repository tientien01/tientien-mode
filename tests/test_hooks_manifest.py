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


def test_no_hook_needs_a_runtime() -> None:
    for command in _commands():
        assert not RUNTIMES.search(command), command
    scripts = (ROOT / "skills/tientien-mode/hooks/scripts").iterdir()
    assert sorted(p.suffix for p in scripts if p.is_file()) == [".sh"]
