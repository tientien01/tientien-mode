"""The router pre-approves two read-only scripts and nothing else (plan
audit-fixes AF10; the user's yes of 2026-12-27, SPEC P12)."""

from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/tientien-mode"
APPROVED = ("tt_resolve.sh", "tt_check.sh")


def _allowed() -> str:
    front = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)[0]
    lines = [ln for ln in front.splitlines() if ln.startswith("allowed-tools:")]
    assert len(lines) == 1, lines
    return lines[0].removeprefix("allowed-tools:").strip()


def test_only_the_resolver_and_the_check_run_without_a_prompt() -> None:
    """The host matches the command text, quotes included (measured on Claude
    Code 2.1.355), so each script has a quoted and a plain rule. The full
    path comes first: a `*` before it would let any command through."""
    rules = []
    for script in APPROVED:
        assert (SKILL / "scripts" / script).is_file()
        path = f"${{CLAUDE_SKILL_DIR}}/scripts/{script}"
        rules += [f'Bash(sh "{path}" *)', f"Bash(sh {path} *)"]
    assert _allowed() == " ".join(rules)


def test_the_router_gives_the_path_in_the_rules_own_form() -> None:
    """The host fills the variable alike in the rule and the body. Told only
    "this folder", an agent on Windows copied `D:\\...` from the host's
    message; the rule has `D:/...`, so the user was asked (2026-12-28)."""
    body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)[1]
    text = " ".join(body.split())
    assert '`sh "${CLAUDE_SKILL_DIR}/scripts/tt_resolve.sh" --host' in text
    # the playbooks write `<skill folder>/scripts/tt_check.sh`
    assert "`<skill folder>` in any file here is `${CLAUDE_SKILL_DIR}`" in text
    assert "<this folder>" not in text
