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
    (tmp_path / ".tientien" / "profile.local.yaml").write_text(FRICTION_ON, "utf-8")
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


FRICTION_ON = "hooks: {friction: on}\n"
FRICTION = """# Friction log

Format: `- YYYY-MM-DD | signal | evidence | suspected rule`
- 2026-12-01 | check failed | old | catalog/bricks.yaml
- 2026-12-02 | check failed | old | catalog/bricks.yaml
- 2026-12-03 | reviewed | lines above | inbox
- 2026-12-04 | check failed | gateguard denied an edit | `catalog/bricks.yaml` ecc notes; R8
- 2026-12-05 | user corrected the agent | "ý tôi là" | SKILL.md first reply
- 2026-12-06 | check failed | `bash scripts/check.sh` exit 1: FAILED x | -
- 2026-12-07 | check failed | half-applied batch | catalog/bricks.yaml, R8
- 2026-12-08 | check failed | another | -
"""


def _friction_project(root: Path, text: str, personal: str = FRICTION_ON) -> None:
    (root / ".tientien" / "state").mkdir(parents=True)
    (root / ".tientien" / "profile.local.yaml").write_text(personal, "utf-8")
    (root / ".tientien" / "profile.yaml").write_text("plans: p\n", "utf-8")
    (root / ".tientien" / "state" / "friction.md").write_text(text, "utf-8")


def test_unreviewed_friction_and_repeated_rules(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """L2: lines after the last `reviewed` line, and each rule seen twice."""
    _friction_project(tmp_path, FRICTION)

    context = _context(run_hook, tmp_path)

    assert "friction.md: 7 entries, 5 unreviewed" in context
    assert "2026-12-07 | check failed | half-applied batch" in context
    assert "2026-12-01" not in context  # reviewed
    assert (
        "repeated suspected rule: catalog/bricks.yaml (2 unreviewed lines)" in context
    )
    assert "repeated suspected rule: R8 (2 unreviewed lines)" in context
    assert "SKILL.md (" not in context  # seen once
    assert "repeated suspected rule: - " not in context  # unknown rule
    assert "playbooks/harness-improvement.md" in context


def test_a_log_that_is_off_is_not_shown(tmp_path: Path, run_hook: RunHook) -> None:
    """R24 (AU29): a file from before, or from a clone, stays out."""
    _friction_project(tmp_path, FRICTION, "hooks: {friction: off}\n")
    assert "friction" not in _context(run_hook, tmp_path)
    (tmp_path / ".tientien/profile.local.yaml").unlink()
    (tmp_path / ".tientien/profile.yaml").write_text(
        "plans: p\n" + FRICTION_ON, "utf-8"
    )
    assert "friction" not in _context(run_hook, tmp_path)


def test_no_repeat_no_suggestion(tmp_path: Path, run_hook: RunHook) -> None:
    _friction_project(
        tmp_path,
        "# Friction log\n- 2026-12-01 | a | b | R1\n- 2026-12-02 | a | b | R2\n",
    )
    context = _context(run_hook, tmp_path)

    assert "friction.md: 2 entries, 2 unreviewed" in context
    assert "repeated" not in context
    assert "harness-improvement" not in context


def test_only_five_latest_unreviewed_lines(tmp_path: Path, run_hook: RunHook) -> None:
    lines = "".join(f"- 2026-12-{d:02d} | s{d} | e | -\n" for d in range(1, 10))
    _friction_project(tmp_path, "# Friction log\n" + lines)
    context = _context(run_hook, tmp_path)

    assert "9 unreviewed" in context
    assert "| s9 |" in context and "| s5 |" in context
    assert "| s4 |" not in context


def test_control_characters_in_a_title_keep_json_valid(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """AU5: a control character in a plan title must not break the JSON."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text("plans: p\n", "utf-8")
    (tmp_path / "p").mkdir()
    (tmp_path / "p" / "x.md").write_text(PLAN.replace("Demo", "De\x01m\x1bo"), "utf-8")

    assert "Execution Plan: Demo (2 open steps" in _context(run_hook, tmp_path)


@pytest.mark.parametrize("name", ["session-state", "context-budget"])
@pytest.mark.parametrize("stdin", ["", "not json", "{}"])
def test_empty_or_bad_input_is_silent(
    tmp_path: Path, run_hook_raw: RunHookRaw, name: str, stdin: str
) -> None:
    """D13: a hook never fails or prints on input it cannot read."""
    result = run_hook_raw(name, stdin, tmp_path)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def _plan_line(run_hook: RunHook, root: Path, body: str) -> str:
    """The session-state line of one plan file holding `body`."""
    (root / ".tientien").mkdir(exist_ok=True)
    (root / ".tientien" / "profile.yaml").write_text("done: x\n", "utf-8")
    active = root / "docs" / "plans" / "active"
    active.mkdir(parents=True, exist_ok=True)
    (active / "p.md").write_text(body, "utf-8")
    lines = _context(run_hook, root).splitlines()
    return next(line for line in lines if "active/p.md" in line)


RESUME = "# Execution Plan: Greet\n\n## Status\n\nActive\n\n## Outcome\n\nX.\n"


@pytest.mark.parametrize(
    ("sections", "phase"),
    [
        ("## Progress\n\n- [ ] Next: implement greet.\n", "specify (no Spec section)"),
        ("## Spec\n\nS.\n\n## Progress\n", "plan (no Plan section)"),
        ("## Spec\n\nS.\n\n## Plan\n\nP.\n\n## Progress\n", "tasks (no Tasks section)"),
        (
            "## Needs your input\n\n- [ ] Q? Blocks: T001.\n",
            "specify (no Spec section)",
        ),
        (
            "## Spec\n\nS.\n\n## Discoveries\n\n- 2026-12-31: x — y — z\n",
            "plan (no Plan section)",
        ),
    ],
)
def test_names_the_next_phase_of_a_template_plan(
    tmp_path: Path, run_hook: RunHook, sections: str, phase: str
) -> None:
    """D18: resuming a plan without its Spec, Plan or Tasks section names
    that phase, so the session does not jump to the code."""
    line = _plan_line(run_hook, tmp_path, RESUME + "\n" + sections)
    assert line.endswith(f"; next phase: {phase}"), line


@pytest.mark.parametrize(
    "body",
    [
        RESUME + "\n## Spec\n\nS.\n\n## Plan\n\nP.\n\n## Tasks\n\n- [ ] T001\n",
        RESUME + "\n## Waves\n\n- [ ] AU1\n\n## Progress\n",  # a tracking plan
        "# Known defects\n\n| ID | Defect |\n|---|---|\n",  # no section at all
    ],
)
def test_no_next_phase_when_done_or_not_a_feature_plan(
    tmp_path: Path, run_hook: RunHook, body: str
) -> None:
    line = _plan_line(run_hook, tmp_path, body)
    assert "next phase" not in line, line


@pytest.mark.parametrize(
    ("progress", "phase"),
    [
        ("- [x] specify: served by a:brainstorm (covers)\n", "plan (no Plan section)"),
        ("- [ ] specify: served by a:brainstorm\n", "specify (no Spec section)"),
        ("- [x] plan: served by a:brainstorm\n", "specify (no Spec section)"),
    ],
)
def test_a_covered_phase_is_skipped(
    tmp_path: Path, run_hook: RunHook, progress: str, phase: str
) -> None:
    """AU9: a phase another candidate covered is not named again; an open
    or unrelated line changes nothing."""
    line = _plan_line(run_hook, tmp_path, RESUME + "\n## Progress\n\n" + progress)
    assert line.endswith(f"; next phase: {phase}"), line


def test_unreviewed_friction_grouped_by_kind(tmp_path: Path, run_hook: RunHook) -> None:
    """HI2 (harness-improvement-v2): unreviewed lines counted per kind,
    largest group first; a signal outside the kind list counts as `other`."""
    _friction_project(tmp_path, FRICTION)

    context = _context(run_hook, tmp_path)

    assert "- friction kinds: check failed 4, user corrected the agent 1" in (
        context.splitlines()
    )


def test_unknown_kind_counts_as_other(tmp_path: Path, run_hook: RunHook) -> None:
    _friction_project(
        tmp_path,
        "# Friction log\n- 2026-12-01 | hook denied | x | -\n"
        "- 2026-12-02 | it broke | y | -\n- 2026-12-03 | hook denied | z | -\n",
    )
    context = _context(run_hook, tmp_path)

    assert "- friction kinds: hook denied 2, other 1" in context.splitlines()


def test_reviewed_line_resets_the_kinds(tmp_path: Path, run_hook: RunHook) -> None:
    _friction_project(
        tmp_path,
        "# Friction log\n- 2026-12-01 | hook denied | x | -\n"
        "- 2026-12-02 | reviewed | lines above | inbox\n",
    )
    assert "friction kinds" not in _context(run_hook, tmp_path)


def test_a_session_in_a_subfolder_sees_the_state(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """D39: it printed nothing there."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien/profile.yaml").write_text("plans: p\n", "utf-8")
    (tmp_path / "p").mkdir()
    (tmp_path / "p/demo.md").write_text(PLAN, encoding="utf-8")
    deep = tmp_path / "src/deep"
    deep.mkdir(parents=True)
    assert "p/demo.md: Execution Plan: Demo" in _context(run_hook, deep)
    (deep / ".git").mkdir()  # a repository of its own is another project
    assert run_hook("session-state", _event(deep)) == ""


def test_the_start_names_who_leads(tmp_path: Path, run_hook: RunHook) -> None:
    subprocess.run(["git", "init", "-q", "-b", "feat/x"], cwd=tmp_path, check=True)
    (tmp_path / ".tientien/state").mkdir(parents=True)
    (tmp_path / ".tientien/profile.yaml").write_text("mode: solo\n", "utf-8")
    event = {**_event(tmp_path), "session_id": "s-2"}

    def lead_line() -> str:
        said = json.loads(run_hook("session-state", event))["hookSpecificOutput"]
        lines = str(said["additionalContext"]).splitlines()
        [line] = [x for x in lines if x.startswith("- lead: ")]
        return line

    assert lead_line() == "- lead: none (this session: s-2)"
    mark = "host: codex\nsession: {}\nbranch: feat/x\nplan: p.md\nsince: 2026-12-31 10:00\n"
    file = tmp_path / ".tientien/state/lead"
    file.write_bytes(mark.format("s-1").encode())
    line = lead_line()
    for part in ("another session leads", "codex", "s-1", "ask the user before"):
        assert part in line
    file.write_bytes(mark.format("s-2").encode())
    assert "this session leads" in lead_line()
    assert "ask the user" not in lead_line()
