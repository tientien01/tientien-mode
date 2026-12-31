"""Replies a person can follow (SPEC R23, P10): one rule on every route, no level that
weakens it, and the skill `explain`. The user, 2026-12-31: with `explain_level: senior` the
replies were too short to follow, whatever the person's skill."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SKILL = SKILLS / "tientien-mode"
EXPLAIN = SKILLS / "explain" / "SKILL.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text("utf-8").split())


# What the rule asks of a reply, each by the words that carry it.
PARTS = {
    "the reader": "did not follow the work",
    "meaning first": "First what it means for them",
    "the reason": "Then the reason",
    "what may come earlier": "guard, first-reply header, parked questions",
    "terms": "in plain words where it first appears",
    "IDs": "An ID never carries the meaning",
    "a choice": "what each option gives, what it costs, and your pick with its reason",
    "a problem": "what they need to do",
    "a short answer": "asks for a short answer gets one",
    "unasked": "without being asked (`../explain/SKILL.md`)",
    "labels": "`measured`",
}


def missing_parts(principles: str) -> list[str]:
    reply = " ".join(principles.split("## Reply", 1)[1].split())
    return [name for name, words in PARTS.items() if words not in reply]


def test_the_core_asks_for_each_part_of_a_clear_reply() -> None:
    assert missing_parts((SKILL / "core/principles.md").read_text("utf-8")) == []


@pytest.mark.parametrize("part", PARTS)
def test_a_part_that_is_cut_is_noticed(part: str) -> None:
    text = "## Reply\n" + " ".join(w for name, w in PARTS.items() if name != part)
    assert missing_parts(text) == [part]


def test_the_core_stays_short() -> None:
    """Read on every route: 11362 characters before this rule, 1200 more at most."""
    core = [SKILL / "core/principles.md", SKILL / "core/autonomy.md"]
    assert sum(len(p.read_text("utf-8")) for p in core) <= 11362 + 1200


def readers_of_the_level(read: Callable[[Path], str]) -> list[str]:
    """`tt_check.sh` alone knows the old key, to say that it can go."""
    return sorted(
        p.relative_to(SKILLS).as_posix()
        for p in SKILLS.rglob("*")
        if p.is_file()
        and p.name != "tt_check.sh"
        and re.search(r"explain[_ ]level", read(p))
    )


def test_nothing_reads_the_explain_level() -> None:
    assert readers_of_the_level(lambda p: p.read_text("utf-8", "replace")) == []
    assert "explain_level" not in (ROOT / ".tientien/profile.yaml").read_text("utf-8")


def test_explain_is_a_skill_of_its_own() -> None:
    text = EXPLAIN.read_text("utf-8")
    head = text.split("---")[1]
    assert "name: explain\n" in head
    assert "Use when" in head
    assert len(text.splitlines()) < 100
    assert "## Done check" in text
    for need in (
        "example",
        "rejected",
        "go wrong",
        "must do or decide",
        "not recorded",
    ):
        assert need in flat(EXPLAIN), need


def test_the_explain_phase_points_to_the_skill() -> None:
    """R33 keeps a file per phase; the text exists once."""
    fallback = SKILL / "fallbacks/explain/FALLBACK.md"
    assert "`../explain/SKILL.md`" in flat(fallback)
    assert "## Done check" in fallback.read_text("utf-8")


def test_a_plan_is_written_for_a_reader_who_knows_nothing_and_explained() -> None:
    outcome = (SKILL / "templates/plan.md").read_text("utf-8").split("## Outcome", 1)[1]
    outcome = outcome.split("\n## ", 1)[0]
    for need in ("knows nothing", "problem", "different", "how to see it"):
        assert need in outcome, need
    for rel in ("fallbacks/plan/FALLBACK.md", "core/autonomy.md"):
        assert "`../explain/SKILL.md`" in flat(SKILL / rel), rel
