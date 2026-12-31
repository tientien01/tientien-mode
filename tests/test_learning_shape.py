"""The learning playbooks keep the shape SPEC asks for (v0.4 Phase G):
R27 proposal fields and R28 proofs in harness-improvement.md, R17 triggers
and declines in core/triggers.md. A missing field fails with the rule."""

from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills/tientien-mode"
HARNESS = SKILL / "playbooks/harness-improvement.md"
TRIGGERS = SKILL / "core/triggers.md"

R27 = [
    "Baseline",
    *("Context", "Capability", "Domain owner", "Authority", "Proof", "Environment"),
    "If <change> at <owner>, then <observable effect>, because",
    "Removal condition",
    "pending fresh rerun",
    *("`keep`", "`revise`", "`remove`"),
]
R28 = ["positive", "negative", "names the rule and its source"]
R17 = [
    "A choice that will hold for months",
    "Work that will not finish in this session",
    "past one screen",
    "The same mistake a second time",
    "The same multi-step procedure a second time",
    "A number the user cares about",
    "A second person committing",
    "One concept named two ways",
    "at most 3",
    "declined.md",
    "not repeated",
]


def missing(text: str, required: list[str]) -> list[str]:
    return [r for r in required if r not in text]


@pytest.mark.parametrize(
    ("path", "required", "rule"),
    [
        (HARNESS, R27, "SPEC R27"),
        (HARNESS, R28, "SPEC R28"),
        (TRIGGERS, R17, "SPEC R17"),
    ],
)
def test_playbook_keeps_its_shape(path: Path, required: list[str], rule: str) -> None:
    gaps = missing(path.read_text(encoding="utf-8"), required)
    assert gaps == [], f"{rule}: {path.name} lacks {gaps}"


def second_person_row(text: str) -> str:
    return next(r for r in text.splitlines() if "A second person committing" in r)


def test_second_person_is_not_a_mode() -> None:
    """modes-v2 M3: a new person joins the project; the agents mode stays."""
    row = second_person_row(TRIGGERS.read_text(encoding="utf-8"))
    assert "playbooks/join.md" in row and "Team mode" not in row, row


def test_negative_proof_second_person_as_mode_fails() -> None:
    old = "| A second person committing to the repo | Team mode and `playbooks/join.md` for them |"
    row = second_person_row(old)
    assert "Team mode" in row


SOLO_ROWS = {
    "Solo, high risk": "second-model review the user starts",
    "Solo, medium risk": "`no independent review (solo)`",
}


def solo_rows_missing(text: str) -> list[str]:
    rows = [r for r in text.splitlines() if r.startswith("| Solo, ")]
    return [
        k
        for k, says in SOLO_ROWS.items()
        if not any(k in r and says in r for r in rows)
    ]


def test_solo_review_lines_live_in_triggers() -> None:
    """D19: 0 of 2 dogfood runs opened agents.md, 2 of 2 read triggers.md."""
    assert solo_rows_missing(TRIGGERS.read_text(encoding="utf-8")) == []


def test_negative_proof_solo_rows_absent_fails() -> None:
    text = "| A second person committing to the repo | `playbooks/join.md` |"
    assert solo_rows_missing(text) == list(SOLO_ROWS)


def router_solo_missing(text: str) -> list[str]:
    solo = text.split("- `solo`:", 1)[-1].split("\n- `team`:", 1)[0]
    says = ["second-model review", "the user starts", "`no independent review (solo)`"]
    return [s for s in says if s not in " ".join(solo.split())]


def test_router_solo_says_what_checked_the_work() -> None:
    """D19 Q5: the router is in context whenever the skill starts."""
    assert router_solo_missing((SKILL / "SKILL.md").read_text(encoding="utf-8")) == []


def test_negative_proof_router_without_solo_report_fails() -> None:
    text = "- `solo`: you play every role.\n- `team`: roles."
    assert len(router_solo_missing(text)) == 3


def test_negative_proof_dropped_field_fails() -> None:
    text = HARNESS.read_text(encoding="utf-8").replace("Removal condition", "")
    assert missing(text, R27) == ["Removal condition"]


HI1 = [
    "failed calls by tool",
    "hook denials",
    "re-reads of an",
    "repeated identical failures",
    "by kind",
    "red step",
    "at\n   least two sessions",
]


def test_triage_counts_metrics_and_groups_by_kind() -> None:
    """harness-improvement-v2 HI1, HI2: step 1 counts the metrics and groups
    by kind; a red test-first step is not a lesson."""
    assert missing(HARNESS.read_text(encoding="utf-8"), HI1) == []


def test_negative_proof_triage_without_kinds_fails() -> None:
    text = HARNESS.read_text(encoding="utf-8").replace("by kind", "by date")
    assert missing(text, HI1) == ["by kind"]


HI3_HI4 = [
    "k ≥ 3",
    "old harness",
    "same scenario and model",
    "mean and spread",
    "stays `pending",
    "revert",
]
HARNESS_SPEC = Path(__file__).resolve().parents[1] / "docs/spec/harness.md"


@pytest.mark.parametrize("path", [HARNESS, HARNESS_SPEC])
def test_keep_needs_repeated_runs_and_a_green_regression(path: Path) -> None:
    """harness-improvement-v2 HI3, HI4 (SPEC R27): `keep` needs k ≥ 3 runs
    per arm against the old harness; a red regression is reverted."""
    gaps = missing(path.read_text(encoding="utf-8"), HI3_HI4)
    assert gaps == [], f"SPEC R27: {path.name} lacks {gaps}"


MAKE = SKILL.parent / "make-skill/SKILL.md"
OFFER = [
    "same procedure or the same correction",
    "took several tries",
    "a script or skill for it exists",
    "Not for ordinary work that went well, a wish for one case",
    "`.tientien/state/repeats.md`",
    "`user corrected the agent` lines",
    "and offer nothing",
    "only while the friction log is on",
    "`../make-skill/SKILL.md`",
    "At most one of the three offers a skill",
]
# What a skill needs before it is written, and before it stays (own-skills, B3).
MAKE_GATES = [
    "Look first",
    "never install",
    "wait for the yes",
    "once with it and once without it",
    "in doubt",
    "a way that never worked",
    "never edit a skill inside an installed plugin",
    "No secrets",
    "outside every folder the host reads skills from",
    "Show the user the whole draft",
    "at the commit before that case was solved, with its remotes removed",
    "neither may see this conversation",
    "not better: say so and leave everything as it was",
    "the skill itself stays as it is",
    "so that it is not offered again",
    "Elsewhere ask before you commit",
]


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def test_a_repeat_offers_a_skill_and_writes_none() -> None:
    """R17: the evidence, the way to it, and the limit on noise."""
    assert missing(flat(TRIGGERS), OFFER) == []
    assert "create nothing until the user says yes" in flat(TRIGGERS)
    spec = flat(SKILL.parents[1] / "docs/spec/onboarding.md")
    rule = spec.split("- R17. ", 1)[1].split("- R21. ", 1)[0]
    assert (
        missing(rule, ["`make-skill`", "only after the yes", "than one without"]) == []
    )


def test_make_skill_keeps_its_gates() -> None:
    text = flat(MAKE).lower()
    assert missing(text, [g.lower() for g in MAKE_GATES]) == []


def test_each_host_says_where_a_made_skill_goes() -> None:
    for host, folder in (
        ("claude-code", ".claude/skills"),
        ("codex", ".agents/skills"),
    ):
        text = flat(SKILL / f"adapters/hosts/{host}.md")
        assert f"A skill made here goes to `{folder}/" in text, host
