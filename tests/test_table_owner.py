"""One owner per table (AU20, SPEC R47): the work-type and situation tables
live in `references/work-types.md`; `SPEC.md` keeps each id with a link and
never a second copy, so the two cannot drift."""

import re
from pathlib import Path

from spec_text import authority_text

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "SPEC.md"
OWNER = ROOT / "skills" / "tientien-mode" / "references" / "work-types.md"
ROW = re.compile(r"^\| (W[1-8]|S\d{1,2})\b", re.MULTILINE)


def copied_rows(text: str) -> list[str]:
    """Ids of work-type or situation rows written as table rows in `text`."""
    return ROW.findall(text)


def test_spec_holds_no_copy_of_the_owned_tables() -> None:
    assert copied_rows(authority_text()) == []


def test_owner_holds_every_row() -> None:
    rows = set(copied_rows(OWNER.read_text(encoding="utf-8")))
    expected = {f"W{n}" for n in range(1, 9)} | {f"S{n}" for n in range(1, 22)}
    assert rows == expected


def test_spec_links_the_owner() -> None:
    assert "skills/tientien-mode/references/work-types.md" in SPEC.read_text(
        encoding="utf-8"
    )


def test_a_copied_row_is_found() -> None:
    text = "| Type | Gate |\n|---|---|\n| W1 Change | Gate 2 |\n| S3 | W4 |\n"
    assert copied_rows(text) == ["W1", "S3"]


def test_prose_naming_an_id_is_not_a_copy() -> None:
    text = "W1 and S3 are defined in work-types.md.\n| A Project setup | W3 → W1 |\n"
    assert copied_rows(text) == []
