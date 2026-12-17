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


def test_negative_proof_dropped_field_fails() -> None:
    text = HARNESS.read_text(encoding="utf-8").replace("Removal condition", "")
    assert missing(text, R27) == ["Removal condition"]
