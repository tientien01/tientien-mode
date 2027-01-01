"""One approval for a milestone (SPEC R7, R22, R30, R50; roadmap step C).

Every file that says where the user is asked must agree on what a milestone
contract covers, what ends its cover, and what checks each plan.
"""

import subprocess
from pathlib import Path

from conftest import find_sh

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "tientien-mode"
SPEC_FLOW = ROOT / "docs" / "spec" / "spec-flow.md"
AUTONOMY = SKILL / "core" / "autonomy.md"
SHIP = SKILL / "playbooks" / "milestone-ship.md"
REPORT = SKILL / "templates" / "work-report.md"

# What opens Gate 1 again inside a contract. The agent reads autonomy.md, the
# user approved the SPEC: neither may drop one.
STOPS = [
    "leaves the contract",
    "interface or stored data",
    "adds a dependency",
    "authority file",
    "security-sensitive area",
]


def text(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def lacks(where: str, wanted: list[str]) -> list[str]:
    return [w for w in wanted if w not in where]


def requirement(name: str) -> str:
    body = SPEC_FLOW.read_text(encoding="utf-8").split(f"\n- {name}. ", 1)[1]
    return " ".join(body.split("\n- R", 1)[0].split())


def contract_rule() -> str:
    return text(AUTONOMY).split("**Milestone contract", 1)[1].split("- **", 1)[0]


def test_spec_and_autonomy_name_the_same_stops() -> None:
    assert lacks(requirement("R30"), STOPS) == []
    assert lacks(contract_rule(), STOPS) == []


def test_a_missing_stop_is_seen() -> None:
    cut = contract_rule().replace("adds a dependency", "")
    assert lacks(cut, STOPS) == ["adds a dependency"]


def test_contract_covers_no_outward_action() -> None:
    assert "Push, PR, merge and tags stay HALT" in requirement("R50")
    assert "never covers push, PR, merge or a tag" in contract_rule()


def test_each_plan_is_checked_by_a_script_and_a_large_one_reviewed() -> None:
    for where in (requirement("R30"), contract_rule()):
        assert lacks(where, ["compare", "independent review", "next plan"]) == []


def test_the_command_in_the_rule_compares_folders(tmp_path: Path) -> None:
    """The rule tells the agent how to write a folder; `src` alone would
    refuse every file in it, `src/*` lets them pass and nothing else."""
    rule = contract_rule()
    assert "`tt_guard.sh check builder <snapshot>`" in rule
    assert "`'<folder>/*'`" in rule
    repo, before = tmp_path / "repo", tmp_path / "before.txt"
    (repo / "src" / "in").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    script = str(SKILL / "scripts" / "tt_guard.sh")

    def guard(*args: str) -> subprocess.CompletedProcess[str]:
        command = [find_sh(), script, "--cwd", str(repo), *args]
        return subprocess.run(command, capture_output=True, text=True, check=False)

    before.write_text(guard("snapshot").stdout, "utf-8")
    (repo / "src" / "in" / "a.py").write_text("x\n", "utf-8")
    allow = ("check", "builder", str(before), "--allow", "src/*")
    assert guard(*allow).returncode == 0
    (repo / "other.py").write_text("x\n", "utf-8")
    assert guard(*allow).returncode == 1


def test_implement_and_plan_accept_the_contract_as_the_yes() -> None:
    for name in ("plan", "implement"):
        body = text(SKILL / "fallbacks" / name / "FALLBACK.md")
        assert "milestone contract" in body, name


def test_ship_writes_the_report_and_handles_no_remote() -> None:
    ship = text(SHIP)
    assert "templates/work-report.md" in ship
    assert "No remote" in ship
    assert "Only the user" in ship


def test_report_template_has_every_part() -> None:
    parts = [
        line for line in REPORT.read_text("utf-8").splitlines() if line[:3] == "## "
    ]
    assert parts[0] == "## Summary"
    for part in (
        "Background",
        "What was done",
        "Decisions",
        "Limits to know",
        "Check yourself",
        "To read more",
    ):
        assert any(part in p for p in parts), part
    steps = ["What it is, and one case", "The code that does it", "Check it yourself"]
    assert lacks(text(REPORT), steps) == []
    assert "not accepted yet" in text(REPORT)


def test_auto_decision_without_a_plan_goes_in_the_commit() -> None:
    assert "commit message" in text(AUTONOMY).split("**PROCEED**", 1)[1][:500]
    finish = text(SKILL / "fallbacks" / "finish" / "FALLBACK.md")
    assert "hardest to undo" in finish


def test_every_finished_piece_of_code_work_leaves_a_report() -> None:
    """R22: two merged steps had nothing to read about them."""
    spec = text(ROOT / "docs" / "spec" / "onboarding.md").split("- R22. ", 1)[1]
    rule = spec.split("- R23. ", 1)[0]
    finish = text(SKILL / "fallbacks" / "finish" / "FALLBACK.md")
    assert lacks(rule, ["`work-report` skill", "tt_report.sh"]) == []
    assert lacks(finish, ["../work-report/SKILL.md", "tt_report.sh"]) == []
    assert (SKILL / "../work-report/SKILL.md").is_file()
    for where in (rule, finish):
        wanted = ["medium or large", "wave", "docs/reports/<NNN>-<name>.md"]
        assert lacks(where, [*wanted, "every part, shorter", "Small work"]) == []
    # read on every route, so a pack that serves the phase cannot skip it
    assert "fallbacks/finish/FALLBACK.md" in text(AUTONOMY)
    evidence = text(SKILL / "references" / "work-types.md")
    assert "path of its report" in evidence


def test_a_project_with_the_old_folder_keeps_it() -> None:
    """R22: reports stay together; no file of a user is moved."""
    keeps = "has only `docs/milestones/` keeps that folder"
    spec = text(ROOT / "docs" / "spec" / "onboarding.md")
    assert keeps in spec
    for rel in ("fallbacks/finish/FALLBACK.md", "../work-report/SKILL.md"):
        assert keeps in text(SKILL / rel), rel
    following = text(SKILL / "playbooks/next.md")
    assert "`docs/reports/`" in following
    assert "`docs/milestones/`" in following


def test_a_discovery_is_written_before_the_next_edit() -> None:
    """R41: what only the conversation knows dies with it."""
    rule = ["`Discoveries`", "evidence", "before the next edit", "commit message"]
    assert lacks(text(ROOT / "docs/spec/spec-flow.md"), rule) == []
    assert lacks(text(AUTONOMY), rule) == []
    implement = text(SKILL / "fallbacks/implement/FALLBACK.md")
    assert "`Discoveries`" in implement
