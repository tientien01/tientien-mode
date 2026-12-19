"""SPEC section 3 stays true (R40, P16): every "Enforced by" cell names files
that exist, a "Not yet" cell names an open defect, and P14's label set is
the one `core/principles.md` uses."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/tientien-mode"
SPEC = ROOT / "SPEC.md"
PLANS = ROOT / "docs/plans/active"

ROW = re.compile(r"^\| (P\d+) \|(.*)\|(.*)\|\s*$", re.MULTILINE)
TICKED = re.compile(r"`([^`]+)`")
PATHLIKE = re.compile(r"/|\.(?:md|py|sh|yaml|json)$")
DEFECT = re.compile(r"\bD\d+\b")
CHECK = re.compile(r"\.(?:py|sh)$")  # a script or test that runs
LABELS = ("measured", "inferred", "guess")


def principles() -> dict[str, tuple[str, str]]:
    """P-id -> (principle text, Enforced-by cell) from SPEC section 3."""
    return {m[0]: (m[1], m[2]) for m in ROW.findall(SPEC.read_text(encoding="utf-8"))}


def exists(token: str) -> bool:
    """A file or folder named in a cell: from the repo root, the skill, or
    (bare names) anywhere in the skill."""
    if (ROOT / token).exists() or (SKILL / token).exists():
        return True
    return "/" not in token.rstrip("/") and any(SKILL.rglob(token))


def missing(cell: str) -> list[str]:
    return [t for t in TICKED.findall(cell) if PATHLIKE.search(t) and not exists(t)]


def open_defects() -> set[str]:
    return {
        d
        for plan in PLANS.glob("*.md")
        for d in DEFECT.findall(plan.read_text(encoding="utf-8"))
    }


def test_all_twenty_principles_are_read() -> None:
    ids = sorted(principles(), key=lambda p: int(p[1:]))
    assert ids == [f"P{n}" for n in range(1, 21)]


def test_enforced_by_cells_name_real_files() -> None:
    bad = {
        pid: missing(cell) for pid, (_, cell) in principles().items() if missing(cell)
    }
    assert bad == {}


def prose_only(cell: str) -> bool:
    """A cell that names no script or test and does not admit "text only":
    it claims enforcement that nothing runs (audit AU3)."""
    return "text only" not in cell and not any(
        CHECK.search(t) for t in TICKED.findall(cell)
    )


def test_enforced_by_cells_name_a_check_or_say_text_only() -> None:
    bad = [pid for pid, (_, cell) in principles().items() if prose_only(cell)]
    assert bad == [], f"name the script or test, or add 'text only': {bad}"


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("`SKILL.md`, `core/autonomy.md`", True),  # docs only
        ("R29, R6", True),  # requirement ids only
        ("Triggers table (section 6.5)", True),
        ("`core/autonomy.md` (text only)", False),
        ("`scripts/doctor.py` fails on leaks (R40)", False),
        ("`roles/`, `gen_roles.sh`", False),
    ],
)
def test_prose_only_finds_unbacked_cells(cell: str, expected: bool) -> None:
    """Positive and negative proof of the check itself (R28)."""
    assert prose_only(cell) is expected


def test_not_yet_cells_name_an_open_defect() -> None:
    defects = open_defects()
    bad = [
        pid
        for pid, (_, cell) in principles().items()
        if cell.strip().startswith("Not yet")
        and not set(DEFECT.findall(cell)) & defects
    ]
    assert bad == []


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("`core/autonomy.md` (text only)", []),
        ("`tt_guard.sh` checks role scope", []),  # bare name: found in the skill
        ("`scripts/nope.py` fails on leaks", ["scripts/nope.py"]),
        ("`fallbacks/gone/`", ["fallbacks/gone/"]),
    ],
)
def test_missing_finds_dead_references(cell: str, expected: list[str]) -> None:
    """Positive and negative proof of the check itself (R28)."""
    assert missing(cell) == expected


def test_p14_label_set_matches_core() -> None:
    text, _ = principles()["P14"]
    reply = (SKILL / "core/principles.md").read_text(encoding="utf-8")
    for label in LABELS:
        assert f"`{label}`" in text, f"SPEC P14 lacks `{label}`"
        assert f"`{label}`" in reply, f"core/principles.md lacks `{label}`"
