"""The skills beside the router (SPEC R56 to R60): each short, with a check at its end, and the
ones that change settings or read private sessions started by the person alone (FR-005)."""

import json
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
NAMES = sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))
BESIDE = [n for n in NAMES if n != "tientien-mode"]
PERSON_ONLY = {
    "choose-model",
    "write-agents-md",
    "make-verifier",
    "improve-skill",
    "review-workflow",
    "evaluate-skill",
}


def _parts(name: str) -> tuple[str, str]:
    text = (SKILLS / name / "SKILL.md").read_text("utf-8")
    _, head, body = text.split("---\n", 2)
    return head, body


@pytest.mark.parametrize("name", BESIDE)
def test_shape(name: str) -> None:
    head, body = _parts(name)
    assert f"name: {name}\n" in head
    assert len((head + body).splitlines()) < 100
    assert "## Done check" in body
    # install.sh knows a skill of ours by this word
    assert "tientien-mode" in body


def closed_on_both_hosts(name: str) -> tuple[bool, bool]:
    codex = SKILLS / name / "agents/openai.yaml"
    return (
        "disable-model-invocation: true\n" in _parts(name)[0],
        codex.is_file()
        and "allow_implicit_invocation: false" in codex.read_text("utf-8"),
    )


@pytest.mark.parametrize("name", BESIDE)
def test_who_may_start_it(name: str) -> None:
    closed = name in PERSON_ONLY
    assert closed_on_both_hosts(name) == (closed, closed)
    if not closed:  # the agent picks it by its description: when, and when not
        head = _parts(name)[0]
        assert "Use " in head
        assert len(head) < 700


RULES = {  # R59: each where the work is done
    "fallbacks/implement/FALLBACK.md": "can fail for a fault someone would notice",
    "fallbacks/measure/FALLBACK.md": "how hard and how real the case",
    "fallbacks/document/FALLBACK.md": "Reader and purpose",
    "fallbacks/verify/FALLBACK.md": "`references/judging.md`",
}


@pytest.mark.parametrize("rel", RULES)
def test_tests_numbers_and_documents_earn_their_place(rel: str) -> None:
    text = (SKILLS / "tientien-mode" / rel).read_text("utf-8")
    assert RULES[rel] in " ".join(text.split())


@pytest.mark.parametrize("name", ["improve-skill", "review-workflow"])
def test_past_sessions_stay_private(name: str) -> None:
    text = " ".join(_parts(name)[1].split())  # R58
    assert "nothing from a session goes into a web search or to another vendor" in (
        text.lower()
    )
    assert "personal matter" in text.lower()


def test_codex_lists_each() -> None:
    manifest = json.loads((SKILLS / ".codex-plugin/plugin.json").read_text("utf-8"))
    assert sorted(s.removeprefix("./") for s in manifest["skills"]) == NAMES
