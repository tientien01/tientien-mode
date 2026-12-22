"""SPEC section 6 lives in `docs/spec/` (R51 step 4): the index in `SPEC.md`
names every section once, each named file holds that section's heading,
and no requirement id is lost or defined twice."""

import re

from spec_text import SPEC, SPEC_DIR, authority_text, spec_parts

INDEX_ROW = re.compile(r"^\| (6\.\d+) [^|]+\| [^|]+\| \[`([\w-]+\.md)`\]", re.MULTILINE)
REQ = re.compile(r"^- (R\d+)\.", re.MULTILINE)


def index_rows(spec: str) -> list[tuple[str, str]]:
    return INDEX_ROW.findall(spec)


def requirement_ids(text: str) -> list[str]:
    return REQ.findall(text)


def test_index_names_each_section_in_its_file() -> None:
    rows = index_rows(SPEC.read_text(encoding="utf-8"))
    assert [s for s, _ in rows] == [f"6.{n}" for n in range(1, 15)]
    for section, name in rows:
        text = (SPEC_DIR / name).read_text(encoding="utf-8")
        assert re.search(rf"^## {re.escape(section)} ", text, re.MULTILINE), section


def test_every_part_is_indexed() -> None:
    named = {name for _, name in index_rows(SPEC.read_text(encoding="utf-8"))}
    assert {p.name for p in spec_parts()} == named


def test_requirement_ids_are_complete_and_unique() -> None:
    ids = requirement_ids(authority_text())
    assert sorted(ids, key=lambda r: int(r[1:])) == [f"R{n}" for n in range(1, 56)]


def test_section_6_left_no_requirement_in_spec() -> None:
    assert requirement_ids(SPEC.read_text(encoding="utf-8")) == []


def test_a_lost_or_doubled_id_is_found() -> None:
    text = "- R1. a\n- R2. b\n- R2. c\n"
    assert requirement_ids(text) == ["R1", "R2", "R2"]
    assert sorted(requirement_ids(text)) != ["R1", "R2"]
