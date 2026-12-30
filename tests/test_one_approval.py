"""Where medium work waits for the user (SPEC R29, R30; D34).

Codex asked three times and Claude Code never, because the fallbacks and
core/autonomy.md disagreed. They must all name the one approval, Gate 1.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "tientien-mode"


def text(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def fallback(name: str) -> str:
    return text(SKILL / "fallbacks" / name / "FALLBACK.md")


def test_clarify_and_specify_leave_medium_work_to_gate_1() -> None:
    for name in ("clarify", "specify"):
        assert "Medium: do not wait here; Gate 1 covers it" in fallback(name), name
    assert "medium or large waits" not in fallback("specify")


def test_plan_and_autonomy_open_gate_1_for_medium_work() -> None:
    assert "Gate 1 when the size tier is medium or large" in fallback("plan")
    gate = text(SKILL / "core" / "autonomy.md").split("**Gate 1", 1)[1]
    gate = gate.split("**Gate 2", 1)[0]
    assert "`medium` or `large`" in gate
    assert "Medium work asks once" in gate
    # Two of three Claude Code runs took this exemption for medium work.
    assert "Only small work skips it for that reason" in gate


def test_implement_looks_for_the_yes_before_the_first_edit() -> None:
    assert "Medium or large: `## Decisions` holds the user's yes" in fallback(
        "implement"
    )


def test_other_work_keeps_its_own_approvals() -> None:
    assert 'Large: wait for the user\'s "ok"' in fallback("specify")
    # Large, and small with high risk (R29): only medium is let through.
    assert 'Wait for "ok" (P17)' in fallback("clarify")
