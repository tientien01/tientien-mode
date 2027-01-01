"""The same repository is a plugin for Codex (SPEC R26, R34, R36).

Codex drops an `ask` from a hook and runs the command, so its guard line must
say `refuse`; and on Windows it starts hooks from PowerShell, where `sh` is
not on PATH, so that line goes through the `sh` that git brings."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
PLUGIN = ROOT / "skills"  # what Codex copies: nothing but what ships
MANIFEST = PLUGIN / ".codex-plugin" / "plugin.json"
HOOKS = PLUGIN / ".codex-plugin" / "hooks.json"
SCRIPT = "tientien-mode/hooks/scripts/tt_hook.sh"


def _load(path: Path) -> dict[str, object]:
    return dict(json.loads(path.read_text("utf-8")))


def _lines() -> list[tuple[str, dict[str, str]]]:
    config = json.loads(HOOKS.read_text("utf-8"))["hooks"]
    return [(e, h) for e, groups in config.items() for g in groups for h in g["hooks"]]


def test_the_manifests_agree() -> None:
    claude = _load(ROOT / ".claude-plugin" / "plugin.json")
    codex = _load(MANIFEST)
    for key in ("name", "version", "description", "license", "repository"):
        assert codex[key] == claude[key], key


def test_the_manifest_names_files_that_exist() -> None:
    codex = _load(MANIFEST)
    assert (PLUGIN / str(codex["hooks"])).resolve() == HOOKS
    # "./" is accepted and loads no skill; a list loads each (Codex 0.180.0, 2026-12-31).
    skills = codex["skills"]
    assert isinstance(skills, list)
    shipped = {p.parent.name for p in PLUGIN.glob("*/SKILL.md")}
    assert {(PLUGIN / s).name for s in skills} == shipped
    assert len(skills) == len(shipped)


def test_codex_installs_only_what_ships() -> None:
    """Codex trusts a hook for the exact bytes of the installed folder, `.git`
    included. With the repository as that folder any commit or fetch switched the
    guard off, and a push ran (D47, 2026-12-31; openai/codex 56793)."""
    (entry,) = json.loads(MARKETPLACE.read_text("utf-8"))["plugins"]
    assert entry["name"] == _load(MANIFEST)["name"]
    assert (ROOT / entry["source"]["path"]).resolve() == PLUGIN
    assert {p.name for p in PLUGIN.iterdir()} == {
        ".codex-plugin",
        "tientien-mode",
        "work-report",
        "make-skill",
        "explain",
        "rephrase",
        "research-decision",
        "help",
        "choose-model",
        "write-agents-md",
        "make-verifier",
        "improve-skill",
        "review-workflow",
        "review-work",
        "fact-check",
        "challenge-plan",
        "red-team",
        "recover-task",
        "postmortem",
        "capture-knowledge",
        "evaluate-skill",
    }
    assert not (ROOT / ".codex-plugin").exists()


def test_both_command_lines_run_the_same_hook() -> None:
    assert (PLUGIN / SCRIPT).is_file()
    for event, hook in _lines():
        posix = re.fullmatch(
            rf'sh "\$\{{PLUGIN_ROOT\}}/{re.escape(SCRIPT)}" (.+)', hook["command"]
        )
        windows = re.search(rf"{re.escape(SCRIPT)} (.+)' tt$", hook["commandWindows"])
        assert posix, event
        assert windows, event
        assert posix[1] == windows[1], event


def test_the_guard_refuses_on_codex() -> None:
    groups = json.loads(HOOKS.read_text("utf-8"))["hooks"]["PreToolUse"]
    shell = [h for g in groups if g["matcher"] == "Bash" for h in g["hooks"]]
    assert [h["command"].split('" ')[1] for h in shell] == ["halt-guard refuse"]


def test_the_session_state_is_shown_on_codex() -> None:
    state = [h["command"] for e, h in _lines() if e == "SessionStart"]
    assert [s.split('" ')[1] for s in state] == ["session-state"]


def _event(root: Path, command: str) -> str:
    return json.dumps(
        {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "cwd": str(root),
        }
    )


@pytest.mark.skipif(os.name != "nt", reason="PowerShell starts it only on Windows")
@pytest.mark.parametrize("where", ["repo", "worktree", "plain"])
def test_the_windows_line_works_without_sh_on_path(tmp_path: Path, where: str) -> None:
    """From a folder with a space, in a repo, a linked worktree and no repo."""
    plugin = tmp_path / "plug in"
    shutil.copytree(
        ROOT / "skills/tientien-mode/hooks", plugin / Path(SCRIPT).parents[1]
    )
    repo = tmp_path / "repo"
    git = shutil.which("git")
    assert git
    who = ("-c", "user.name=t", "-c", "user.email=t@example.com")
    for args in (
        ("init", "-q", str(repo)),
        ("-C", str(repo), *who, "commit", "-q", "--allow-empty", "-m", "a"),
        ("-C", str(repo), "worktree", "add", "-q", str(tmp_path / "worktree")),
    ):
        subprocess.run([git, *args], check=True, capture_output=True)
    (tmp_path / "plain").mkdir()
    cwd = tmp_path / where
    line = next(h["commandWindows"] for e, h in _lines() if e == "PreToolUse")
    windows = os.environ["SystemRoot"]
    only_git = (
        str(Path(git).parent) if Path(git).parent.name == "cmd" else _git_cmd(git)
    )
    env = {
        **os.environ,
        "PLUGIN_ROOT": str(plugin),
        "PATH": f"{only_git};{windows}\\System32;{windows}\\System32\\WindowsPowerShell\\v1.0",
    }

    def run(command: str) -> str:
        return subprocess.run(
            ["powershell", "-NoProfile", "-Command", line],
            input=_event(cwd, command),
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=cwd,
            env=env,
            check=True,
        ).stdout

    answer = json.loads(run("git push"))["hookSpecificOutput"]
    assert answer["permissionDecision"] == "deny"
    assert answer["permissionDecisionReason"]
    assert run("git status").strip() == ""


def _git_cmd(git: str) -> str:
    """The `cmd` folder of Git for Windows, which holds git but no sh."""
    for parent in Path(git).parents:
        if (parent / "cmd" / "git.exe").is_file():
            return str(parent / "cmd")
    pytest.skip("no Git for Windows `cmd` folder")


def test_a_session_without_the_state_line_reports_the_guard_on_every_route() -> None:
    # A live "what next?" with untrusted hooks said nothing: only the host's
    # adapter asked for the line and that route never opened it (2026-12-30).
    skill = ROOT / "skills" / "tientien-mode"
    start = (skill / "SKILL.md").read_text("utf-8").split("## Start")[1]
    start = " ".join(start.split("## Mode")[0].split())
    state = "tientien-mode state at session start"
    assert f"No line that starts with `{state}`" in start
    assert "on every route" in start
    assert "`adapters/hosts/`" in start
    assert state in (PLUGIN / SCRIPT).read_text("utf-8")
