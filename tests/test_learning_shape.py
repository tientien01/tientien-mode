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


def test_negative_proof_dropped_field_fails() -> None:
    text = HARNESS.read_text(encoding="utf-8").replace("Removal condition", "")
    assert missing(text, R27) == ["Removal condition"]
