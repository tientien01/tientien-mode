"""Finished work and claims can be questioned (SPEC R61, R62): each rule stands where its work is
done. Whether an agent follows it is what the trials in evals/own-skills/ show, not this file."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
CORE = "tientien-mode/"


def text(rel: str) -> str:
    return " ".join((SKILLS / rel).read_text("utf-8").split())


@pytest.mark.parametrize(
    "name", sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))
)
def test_a_description_says_when_not(name: str) -> None:
    head = (SKILLS / name / "SKILL.md").read_text("utf-8").split("---\n", 2)[1]
    said = str(yaml.safe_load(head)["description"])  # R4
    assert "Not for " in said or "Not to " in said


REPAIRS = {
    "debug": ("fallbacks/debug/FALLBACK.md", "should have caught it"),
    "session": ("fallbacks/session/FALLBACK.md", "tried and failed"),
    "hand over": ("SKILL.md", "hand over"),
    "security": ("fallbacks/security-review/FALLBACK.md", "Private data"),
    "tasks": ("fallbacks/tasks/FALLBACK.md", "needs T003"),
    "tasks template": ("templates/tasks.md", "needs T003"),
    "scope": ("fallbacks/implement/FALLBACK.md", "seen, not done"),
    "release": ("fallbacks/operate/FALLBACK.md", "no-go"),
    "learned": ("fallbacks/finish/FALLBACK.md", "still holds after this plan"),
}


@pytest.mark.parametrize("name", REPAIRS)
def test_repair_stands_where_the_work_is_done(name: str) -> None:
    rel, words = REPAIRS[name]
    assert words in text(CORE + rel)


def test_security_review_has_its_own_fallback() -> None:
    catalog = yaml.safe_load((SKILLS / CORE / "catalog/bricks.yaml").read_text("utf-8"))
    fallback = catalog["capabilities"]["security-review"]["fallback"]
    assert fallback == "fallbacks/security-review/FALLBACK.md"


@pytest.mark.parametrize(
    "words", ["the same rule in two skills", "several jobs in one skill"]
)
def test_improve_skill_looks_at_all_together(words: str) -> None:
    assert words in text("improve-skill/SKILL.md")


def test_explain_can_teach() -> None:
    assert "## When they want to learn it" in text("explain/SKILL.md")


# R62: the rule stands once, and each step that needs it points there.
POINTS = [
    "core/autonomy.md",
    "fallbacks/plan/FALLBACK.md",
    "fallbacks/implement/FALLBACK.md",
    "fallbacks/operate/FALLBACK.md",
    "fallbacks/finish/FALLBACK.md",
    "fallbacks/security-review/FALLBACK.md",
    "playbooks/init.md",
    "roles/reviewer.md",
    "templates/plan.md",
    "references/work-types.md",
]


@pytest.mark.parametrize("rel", POINTS)
def test_the_yardstick_is_reached_from(rel: str) -> None:
    assert "references/yardstick.md" in text(CORE + rel) or rel == "roles/reviewer.md"
    assert "yardstick" in text(CORE + rel)


SAYS = {  # R61: what makes each of the two worth trusting
    "review-work": [
        "accept, fix first, or cannot be judged",
        "Never run what reaches outside",
        "Why they want it is a request too",
        "has its proof",
        "no file of the project changed",
        "references/yardstick.md",
    ],
    "fact-check": [
        "**the source does not say this** · **could not be checked**",
        "Memory is no source",
        "correct neither",
        "the corrected sentence",
        "nothing was changed before the yes",
    ],
}


@pytest.mark.parametrize(("name", "words"), [(n, w) for n in SAYS for w in SAYS[n]])
def test_the_two_skills_keep_their_promises(name: str, words: str) -> None:
    assert words in text(f"{name}/SKILL.md")


def test_a_reviewer_may_not_be_asked_to_run_things() -> None:
    role = text(CORE + "roles/reviewer.md")
    assert "tools: read-only" in role
    assert "The Reviewer role may only read" in text("review-work/SKILL.md")


def test_the_yardstick_spares_small_work() -> None:
    rule = text(CORE + "references/yardstick.md")
    assert "No yardstick" in rule
    assert "official document" in rule
    assert "was tried" in rule
