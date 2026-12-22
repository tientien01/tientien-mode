"""Docs stay linked after moves (SPEC R51): no link to a missing file or section."""

import re
from pathlib import Path

from spec_text import authority_text

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "SPEC.md"
DOCS = [ROOT / "README.md", SPEC, *sorted((ROOT / "docs").rglob("*.md"))]

LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
SECTION = re.compile(r"\bsections? (\d+(?:\.\d+)?)")
HEADING = re.compile(r"^#{2,3} (\d+(?:\.\d+)?)[. ]", re.MULTILINE)


def test_relative_links_resolve() -> None:
    missing = []
    for doc in DOCS:
        for target in LINK.findall(doc.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (doc.parent / target).exists():
                missing.append(f"{doc.relative_to(ROOT)} -> {target}")
    assert missing == []


def test_spec_section_references_exist() -> None:
    text = authority_text()
    headings = set(HEADING.findall(text))
    missing = sorted({s for s in SECTION.findall(text) if s not in headings})
    assert missing == []
