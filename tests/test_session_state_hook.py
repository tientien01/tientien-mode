"""The session-state hook summarizes active plans and friction, silent when none."""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py
# the `run_hook_raw` fixture: (hook name, raw stdin, cwd) -> CompletedProcess
RunHookRaw = Callable[[str, str, Path], subprocess.CompletedProcess[str]]

PLAN = """# Execution Plan: Demo

## Progress

- [x] 1. Done.
- [ ] 2. Open.
- [ ] 3. Open.

## Needs your input

- [ ] 2026-12-01 — Which source? Recommend (a).

## Validation
"""


def _event(root: Path) -> dict[str, object]:
    return {"hook_event_name": "SessionStart", "cwd": str(root)}


def _context(run_hook: RunHook, root: Path) -> str:
    out = json.loads(run_hook("session-state", _event(root)))
    return str(out["hookSpecificOutput"]["additionalContext"])


def test_summarizes_plans_and_friction(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien" / "state").mkdir(parents=True)
    (tmp_path / ".tientien" / "profile.yaml").write_text(
        "plans: work/plans # comment\n", encoding="utf-8"
    )
    (tmp_path / ".tientien" / "state" / "friction.md").write_text(
        "# Friction log\n\nFormat: `- YYYY-MM-DD | ...`\n\n"
        "- 2026-12-01 | a | b | c\n- 2026-12-02 | a | b | c\n",
        encoding="utf-8",
    )
    plans = tmp_path / "work" / "plans"
    plans.mkdir(parents=True)
    (plans / "README.md").write_text("# Index\n- [ ] not a plan\n", encoding="utf-8")
    (plans / "demo.md").write_text(PLAN, encoding="utf-8")

    context = _context(run_hook, tmp_path)

    assert "work/plans/demo.md: Execution Plan: Demo (2 open steps, 1 parked)" in (
        context
    )
    assert "README" not in context
    assert "friction.md: 2 entries" in context


def test_quoted_plans_path(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text(
        'plans: "work/plans"\n', encoding="utf-8"
    )
    (tmp_path / "work" / "plans").mkdir(parents=True)
    (tmp_path / "work" / "plans" / "demo.md").write_text(PLAN, encoding="utf-8")

    assert "work/plans/demo.md" in _context(run_hook, tmp_path)


def test_title_with_quotes_unicode_and_crlf(tmp_path: Path, run_hook: RunHook) -> None:
    """Output stays valid JSON; Windows line endings do not leak into counts."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text("plans: p\r\n", "utf-8")
    (tmp_path / "p").mkdir()
    text = PLAN.replace("Demo", 'Sửa "hook" \\ lỗi').replace("\n", "\r\n")
    (tmp_path / "p" / "x.md").write_bytes(text.encode("utf-8"))

    context = _context(run_hook, tmp_path)

    assert 'p/x.md: Execution Plan: Sửa "hook" \\ lỗi (2 open steps, 1 parked)' in (
        context
    )
    assert "\r" not in context


def test_default_plans_folder(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text("done: x\n", "utf-8")
    active = tmp_path / "docs" / "plans" / "active"
    active.mkdir(parents=True)
    (active / "a.md").write_text(PLAN, "utf-8")

    assert "docs/plans/active/a.md" in _context(run_hook, tmp_path)


def test_silent_without_state(tmp_path: Path, run_hook: RunHook) -> None:
    assert run_hook("session-state", _event(tmp_path)) == ""


def test_silent_in_a_project_without_tientien(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """Installed as a plugin, the hook runs everywhere; other projects' plans stay out."""
    (tmp_path / "docs" / "plans" / "active").mkdir(parents=True)
    (tmp_path / "docs" / "plans" / "active" / "x.md").write_text("# X\n", "utf-8")
    assert run_hook("session-state", _event(tmp_path)) == ""


def test_switched_off_in_the_profile(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text(
        "plans: p\nhooks: # on | off\n  context_budget: on\n  session_state: off\n",
        "utf-8",
    )
    assert run_hook("session-state", _event(tmp_path)) == ""


def test_project_dir_env_wins_over_cwd(tmp_path: Path, run_hook: RunHook) -> None:
    project = tmp_path / "project"
    (project / ".tientien").mkdir(parents=True)
    (project / ".tientien" / "profile.yaml").write_text("mode: team\n", "utf-8")
    out = run_hook("session-state", _event(tmp_path), CLAUDE_PROJECT_DIR=str(project))

    assert "- mode: team" in out


def test_mode_defaults_to_solo(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text("plans: p\n", "utf-8")

    assert "- mode: solo" in _context(run_hook, tmp_path)


def test_mode_file_overrides_profile(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien" / "state").mkdir(parents=True)
    (tmp_path / ".tientien" / "profile.yaml").write_text("mode: solo\n", "utf-8")
    (tmp_path / ".tientien" / "state" / "mode").write_text("team\n", "utf-8")

    assert "- mode: team" in _context(run_hook, tmp_path)


def test_unknown_mode_falls_back_to_profile(tmp_path: Path, run_hook: RunHook) -> None:
    (tmp_path / ".tientien" / "state").mkdir(parents=True)
    (tmp_path / ".tientien" / "profile.yaml").write_text(
        "mode: team # default\n", "utf-8"
    )
    (tmp_path / ".tientien" / "state" / "mode").write_text("turbo\n", "utf-8")

    assert "- mode: team" in _context(run_hook, tmp_path)


@pytest.mark.parametrize("name", ["session-state", "context-budget"])
@pytest.mark.parametrize("stdin", ["", "not json", "{}"])
def test_empty_or_bad_input_is_silent(
    tmp_path: Path, run_hook_raw: RunHookRaw, name: str, stdin: str
) -> None:
    """D13: a hook never fails or prints on input it cannot read."""
    result = run_hook_raw(name, stdin, tmp_path)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
