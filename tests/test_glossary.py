"""This repo's glossary stays complete (SPEC R55, catalog-v2 CV9): every term `SPEC.md`
sections 2-6 defines in bold and every capability id in the catalog has a
line in `GLOSSARY.md`, and every file a line names exists.

What counts as a defined term (settled in v0.4 Phase A by reading SPEC.md):
bold text in sections 2-6, except principle names (the P-rows of section 3,
covered by the "principle" line), situation titles such as "Teammate joins
(S13)" (covered by "situation"), and requirement titles phrased as a rule or
plain emphasis, listed in NOT_TERMS. A new bold term needs a glossary line
or a NOT_TERMS entry, so the choice is made on purpose."""

import re
from pathlib import Path

import yaml
from spec_text import authority_text

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/tientien-mode/"
SPEC = ROOT / "SPEC.md"
GLOSSARY = ROOT / "GLOSSARY.md"
CATALOG = ROOT / SKILL / "catalog/bricks.yaml"

BOLD = re.compile(r"\*\*([^*]+)\*\*")
ROW = re.compile(
    r"^\| \*\*([^*]+)\*\*(?: \(also: ([^)]*)\))? \|(.*)\|(.*)\|\s*$", re.MULTILINE
)
TICKED = re.compile(r"`([^`]+)`")
PATHLIKE = re.compile(r"/|\.(?:md|py|sh|yaml|json|txt)$")
SITUATION = re.compile(r"\(S\d+\)")

# Bold in SPEC sections 2-6 that is a rule's title or emphasis, not a term.
NOT_TERMS = {
    "developers who combine two or more agent packs or vendors",
    "only one",
    "or",
    "or an ordered chain",
    "not",
    "every",
    "discover installed plugins",
    "recommend plugins per project",
    "every fallback is a file",
    "one traced path",
    "missing capabilities",
    "rules vs checks",
    "write only after yes",
    "hooks need no language runtime",
    "new hooks start in the project",
    "nothing a user runs needs a language runtime",
    "no fixed number of questions",
    "artifacts scale with size",
    "inside spec.md's milestones section",
    "one adapter per host",
    "data consent lives in the profile",
    "profile, uninstall and upgrade",
    "evidence in the report",
    "split this repo's spec",
    "split and read rules for project specs",
}


def normalize(text: str) -> str:
    """Lowercase, no backticks, no trailing period or parenthesis, and only
    the part before a colon ("Roadmap: from ..." is the term "roadmap")."""
    text = text.replace("`", "").split(":")[0]
    text = re.sub(r"\s*\([^)]*\)\s*$", "", text)
    return text.strip().rstrip(".").strip().lower()


def sections_2_to_6(spec: str) -> str:
    start = spec.index("\n## 2. ")
    return spec[start : spec.index("\n## 7. ", start)]


def bold_phrases(spec: str) -> set[str]:
    """Normalized bold text of SPEC sections 2-6, without principle names and
    situation titles."""
    found = set()
    for line in sections_2_to_6(spec).splitlines():
        if re.match(r"^\| P\d+ \|", line):
            continue
        for bold in BOLD.findall(line):
            if not SITUATION.search(bold) and normalize(bold):
                found.add(normalize(bold))
    return found


def spec_terms(spec: str) -> set[str]:
    """Normalized bold terms of SPEC sections 2-6 that need a glossary line."""
    return bold_phrases(spec) - NOT_TERMS


def capability_ids(catalog: str) -> set[str]:
    data = yaml.safe_load(catalog)
    return {str(k).lower() for k in data["capabilities"]}


def glossary_rows(glossary: str) -> list[tuple[set[str], str]]:
    """(term and its aliases, normalized; the Defined-in cell) per line."""
    rows = []
    for term, aliases, _meaning, defined in ROW.findall(glossary):
        names = {normalize(term)} | {
            normalize(a) for a in aliases.split(",") if a.strip()
        }
        rows.append((names, defined))
    return rows


def unglossed(spec: str, catalog: str, glossary: str) -> list[str]:
    known = set().union(*(names for names, _ in glossary_rows(glossary)))
    return sorted((spec_terms(spec) | capability_ids(catalog)) - known)


def missing_files(glossary: str, root: Path = ROOT) -> list[str]:
    missing = []
    for _names, defined in glossary_rows(glossary):
        for token in TICKED.findall(defined):
            if not PATHLIKE.search(token):
                continue
            path = SKILL + token[2:] if token.startswith("S/") else token
            if not (root / path).exists():
                missing.append(token)
    return missing


def test_every_defined_term_has_a_glossary_line() -> None:
    text = (authority_text(), CATALOG.read_text(encoding="utf-8"))
    assert unglossed(*text, GLOSSARY.read_text(encoding="utf-8")) == []


def test_every_file_a_glossary_line_names_exists() -> None:
    assert missing_files(GLOSSARY.read_text(encoding="utf-8")) == []


def test_not_terms_are_still_in_spec() -> None:
    stale = NOT_TERMS - bold_phrases(authority_text())
    assert stale == set(), "drop NOT_TERMS entries SPEC.md no longer has"


def test_glossary_parses_one_row_per_term() -> None:
    rows = glossary_rows(GLOSSARY.read_text(encoding="utf-8"))
    names = [n for row, _ in rows for n in row]
    assert len(rows) > 50
    assert len(names) == len(set(names)), "a name is defined twice"


# Negative proofs (R28): the past mistake fails.

SPEC_FIXTURE = """# Spec
## 2. Users
**Developers who combine two or more agent packs or vendors** use it.
| P1 | **Easy first.** One command. | Router |
## 6. Requirements
- R30. **Size tier.** small, medium, large.
- R38. **Teammate joins (S13)**: an intro.
- R99. **Drift budget.** a new term.
## 7. Milestones
**Not in range.**
"""
CATALOG_FIXTURE = "capabilities:\n  clarify: {}\n  ship-it: {}\n"
GLOSSARY_FIXTURE = """| Term | Meaning | Defined in |
|---|---|---|
| **size tier** (also: small, medium, large) | How big. | `SPEC.md` R30 |
| **clarify** | Interview. | `S/fallbacks/clarify/FALLBACK.md` |
| **ghost** | Gone. | `S/fallbacks/ghost/FALLBACK.md`, `docs/nowhere.md` |
"""


def test_negative_proof_new_spec_term_and_capability_fail() -> None:
    got = unglossed(SPEC_FIXTURE, CATALOG_FIXTURE, GLOSSARY_FIXTURE)
    assert got == ["drift budget", "ship-it"], (
        "SPEC R55: a defined term or capability id with no GLOSSARY.md line"
    )


def test_negative_proof_missing_file_fails() -> None:
    assert missing_files(GLOSSARY_FIXTURE) == [
        "S/fallbacks/ghost/FALLBACK.md",
        "docs/nowhere.md",
    ]
