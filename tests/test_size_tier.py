"""Size tier v2 (SPEC R30, plan size-tier-v2): one definition of each tier,
by scope only, in SPEC and in the reference the agent reads (Z1, Z4); size
and risk decide which bricks start (Z5)."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest
from spec_text import authority_text

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/tientien-mode"
SPEC = ROOT / "SPEC.md"
AGENTS = SKILL / "references/agents.md"
ROUTER = SKILL / "SKILL.md"

# Each large signal, as a pattern both texts must match.
LARGE_SIGNALS = {
    "files": re.compile(r"≥ 10 files"),
    "breaking": re.compile(r"breaking change to a public\s+interface or schema"),
    "dependency": re.compile(r"new user-facing\s+dependency"),
}
NOT_SIZE = re.compile(r"authority|security", re.IGNORECASE)
SMALL_NONE = re.compile(r"none of the\s+large signals")


def spec_r30(text: str) -> str:
    start = text.index("- R30. ")
    return text[start : text.index("\n- R", start + 1)]


def spec_clause(r30: str, tier: str, until: str) -> str:
    start = r30.index(f"`{tier}`:")
    return r30[start : r30.index(until, start)]


def agents_row(text: str, tier: str) -> str:
    row = re.search(rf"^\| {tier} \|(.*)\|(.*)\|\s*$", text, re.MULTILINE)
    assert row, f"no {tier} row in the Size tiers table"
    return row[1]


def size_problems(spec: str, agents: str) -> list[str]:
    """Where SPEC R30 and the agents reference disagree, or count authority
    or security as a size signal."""
    r30 = spec_r30(spec)
    found = []
    texts = {
        "SPEC large": spec_clause(r30, "large", "`medium`"),
        "agents Large": agents_row(agents, "Large"),
    }
    for where, text in texts.items():
        found += [
            f"{where}: no {name}"
            for name, p in LARGE_SIGNALS.items()
            if not p.search(text)
        ]
        found += [f"{where}: names {m}" for m in NOT_SIZE.findall(text)]
    smalls = {
        "SPEC small": spec_clause(r30, "small", "`large`"),
        "agents Small": agents_row(agents, "Small"),
    }
    found += [
        f"{where}: small is not 'none of the large signals'"
        for where, text in smalls.items()
        if not SMALL_NONE.search(text)
    ]
    return found


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_size_tier_is_one_definition_by_scope() -> None:
    assert size_problems(authority_text(), read(AGENTS)) == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (
            "or a new user-facing dependency",
            "a new user-facing dependency, or an authority file",
        ),
        (
            "`small`: ≤ 3 files and none of the\n  large signals",
            "`small`: ≤ 3 files and no change to a public\n  interface",
        ),
    ],
)
def test_size_problems_catch_a_signal_put_back(old: str, new: str) -> None:
    spec = authority_text()
    assert old in spec, "fixture text moved: update the negative proof"
    assert size_problems(spec.replace(old, new), read(AGENTS))


def test_size_problems_catch_a_drifted_agents_table() -> None:
    agents = read(AGENTS).replace("new user-facing dependency", "new dependency", 1)
    assert size_problems(authority_text(), agents)


def test_bricks_follow_size_and_risk() -> None:
    """Z5: no text says size never limits the bricks or that `runs: all`
    starts every match whatever the size."""
    stale = {
        AGENTS: "Size never skips a resolved candidate",
        ROUTER: "however small the diff",
    }
    assert [p.name for p, s in stale.items() if s in flat(read(p))] == []
    assert re.search(r"low risk[^.]*fallbacks", flat(read(AGENTS)))


def flat(text: str) -> str:
    """Text with line breaks and runs of spaces folded, so wrapping does not
    hide a phrase."""
    return re.sub(r"\s+", " ", text)


TEMPLATE = SKILL / "templates/plan.md"
ALWAYS = ("Status", "Outcome", "Decisions", "Needs your input", "Progress")
OPTIONAL = (
    "Context",
    "Spec",
    "Clarifications",
    "Plan",
    "Tasks",
    "Discoveries",
    "Validation",
    "Result",
)


def template_problems(text: str) -> list[str]:
    """Z3: the plan template holds only the always-present sections as
    headings; optional ones are listed with the phase that adds them."""
    headings = re.findall(r"^## (.+?)\s*$", text, re.MULTILINE)
    found = [f"missing ## {h}" for h in ALWAYS if h not in headings]
    found += [f"optional heading ## {h}" for h in headings if h in OPTIONAL]
    listed = flat(text)
    found += [f"{h} not listed" for h in OPTIONAL if f"- {h}:" not in listed]
    return found


def test_plan_template_is_lean() -> None:
    assert template_problems(read(TEMPLATE)) == []


@pytest.mark.parametrize(
    "mutate",
    [
        lambda t: t.replace("## Progress", "## Log"),
        lambda t: t + "\n## Spec\n\n- US1\n",
        lambda t: t.replace("- Tasks:", "- Steps:"),
    ],
)
def test_template_problems_catch_drift(mutate: Callable[[str], str]) -> None:
    assert template_problems(mutate(read(TEMPLATE)))


FIRST_REPLY = {
    "one line": re.compile(r"Small and low risk: one line"),
    "no header": re.compile(r"one-step answer[^.]*: no header"),
    "plain words": re.compile(r"no header\. Plain words"),
}


def first_reply_problems(router: str) -> list[str]:
    """Z6 (AU15): the router's first-reply rule scales with the work."""
    text = flat(router)
    return [name for name, p in FIRST_REPLY.items() if not p.search(text)]


def test_first_reply_scales_with_the_work() -> None:
    assert first_reply_problems(read(ROUTER)) == []


def test_first_reply_problems_catch_the_old_rule() -> None:
    old = flat(read(ROUTER))
    old = old[: old.index("Small and low risk")]
    assert first_reply_problems(old) == ["one line", "no header", "plain words"]


def test_the_files_agree_on_who_reviews_in_solo() -> None:
    """D41, SPEC R18: Scouts and the read-only candidates that resolve."""
    skill = Path(__file__).resolve().parents[1] / "skills/tientien-mode"

    def text(rel: str) -> str:
        return " ".join((skill / rel).read_text(encoding="utf-8").split())

    assert "Scouts, and the review candidates that resolve" in text("SKILL.md")
    review = text("fallbacks/review/FALLBACK.md")
    assert "Solo: no role of its own runs" in review
    assert "high: all, medium: the first, low: none" in review
    ship = text("playbooks/milestone-ship.md")
    assert "reviewer subagent" not in ship and "`cap:review`" in ship
    # Paths an agent can follow from a user's project.
    assert "`sh <skill folder>/scripts/tt_uninstall.sh" in text("SKILL.md")
    assert "both open Gate 1" in text("playbooks/start.md")
