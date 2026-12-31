"""gen_roles keeps per-vendor agents in sync with roles/ and maps tools and models."""

import subprocess
import tomllib
from pathlib import Path

from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
GEN = REPO / "skills/tientien-mode/scripts/gen_roles.sh"

ROLE = """---
name: {name}
description: Does {name} things.
tools: {tools}
---

Job: {name}.
"""


def _run(
    root: Path, *extra: str, skill: Path | None = None
) -> subprocess.CompletedProcess[str]:
    args = [find_sh(), str(GEN), "--root", str(root), *extra]
    if skill:
        args += ["--skill", str(skill)]
    return subprocess.run(
        args, check=False, capture_output=True, text=True, encoding="utf-8"
    )


def _fixture(tmp_path: Path, roles: dict[str, str], profile: str) -> Path:
    skill = tmp_path / "skill"
    (skill / "roles").mkdir(parents=True)
    (skill / "worker.md").write_text("rules\n", encoding="utf-8")
    for name, tools in roles.items():
        (skill / "roles" / f"{name}.md").write_text(
            ROLE.format(name=name, tools=tools), encoding="utf-8"
        )
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text(profile, encoding="utf-8")
    return skill


def test_shipped_roles_generate_and_check_clean(tmp_path: Path) -> None:
    """The shipped roles/ with the shipped profile template: write, then --check."""
    profile = (REPO / "skills/tientien-mode/templates/profile.yaml").read_text(
        encoding="utf-8"
    )
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien/profile.yaml").write_text(profile, encoding="utf-8")
    assert _run(tmp_path).returncode == 0
    result = _run(tmp_path, "--check")
    assert result.returncode == 0, result.stdout + result.stderr
    reviewer = (tmp_path / ".claude/agents/tt-reviewer.md").read_text(encoding="utf-8")
    assert "Worker rules:" in reviewer  # skill outside the project: rules copied in
    assert (tmp_path / ".codex/agents/tt-reviewer.toml").is_file()


def test_generates_both_vendors(tmp_path: Path) -> None:
    skill = _fixture(
        tmp_path,
        {"scout": "read-only", "builder": "write-own-scope"},
        "roles:\n  scout: claude-haiku\n  builder: [codex, claude]\n",
    )

    assert _run(tmp_path, skill=skill).returncode == 0

    scout = (tmp_path / ".claude/agents/tt-scout.md").read_text(encoding="utf-8")
    assert "tools: Read, Grep, Glob, Bash, Skill\n" in scout  # git diff, card (R19)
    assert "Run only commands that read" in scout
    assert "model: haiku\n" in scout
    builder = (tmp_path / ".claude/agents/tt-builder.md").read_text(encoding="utf-8")
    assert "Edit, Write, Bash" in builder
    assert "model: inherit\n" in builder
    codex = tomllib.loads(
        (tmp_path / ".codex/agents/tt-builder.toml").read_text(encoding="utf-8")
    )
    assert codex["name"] == "tt-builder"
    assert (
        "Permissions: edit files in the task card's scope"
        in codex["developer_instructions"]
    )
    assert "skill/worker.md" in codex["developer_instructions"]


def test_codex_model_and_effort(tmp_path: Path) -> None:
    skill = _fixture(
        tmp_path,
        {"skeptic": "run-only"},
        "roles:\n  skeptic: [codex:gpt-x@high, claude-sonnet]\n",
    )

    assert _run(tmp_path, skill=skill).returncode == 0

    codex = tomllib.loads(
        (tmp_path / ".codex/agents/tt-skeptic.toml").read_text(encoding="utf-8")
    )
    assert codex["model"] == "gpt-x"
    assert codex["model_reasoning_effort"] == "high"
    claude = (tmp_path / ".claude/agents/tt-skeptic.md").read_text(encoding="utf-8")
    assert "model: sonnet\n" in claude


def test_claude_gets_its_thinking_level_too(tmp_path: Path) -> None:
    """R57: `@<effort>` was read for Claude and then dropped (2027-01-01)."""
    skill = _fixture(
        tmp_path,
        {"skeptic": "run-only", "scout": "read-only", "builder": "write-own-scope"},
        "roles:\n  skeptic: [claude-opus@max, codex@max]\n  scout: claude-haiku\n"
        "  builder: claude@none\n",
    )

    assert _run(tmp_path, skill=skill).returncode == 0

    def head(name: str) -> str:
        path = tmp_path / f".claude/agents/tt-{name}.md"
        return path.read_text(encoding="utf-8").split("---")[1]

    assert "model: opus\neffort: max\n" in head("skeptic")
    assert "effort" not in head("scout")  # none asked for: the host's default
    assert "effort" not in head("builder")  # Claude has no level `none`
    codex = (tmp_path / ".codex/agents/tt-skeptic.toml").read_text(encoding="utf-8")
    assert tomllib.loads(codex)["model_reasoning_effort"] == "max"


def test_rejects_unknown_effort(tmp_path: Path) -> None:
    skill = _fixture(
        tmp_path, {"skeptic": "run-only"}, "roles:\n  skeptic: codex@most\n"
    )

    result = _run(tmp_path, skill=skill)

    assert result.returncode != 0
    assert "effort" in result.stderr


def test_check_reports_stale(tmp_path: Path) -> None:
    skill = _fixture(tmp_path, {"scout": "read-only"}, "roles: {}\n")
    _run(tmp_path, skill=skill)
    (skill / "roles" / "scout.md").write_text(
        ROLE.format(name="scout", tools="run-only"), encoding="utf-8"
    )

    result = _run(tmp_path, "--check", skill=skill)

    assert result.returncode == 1
    assert "stale .claude/agents/tt-scout.md" in result.stdout


def test_rejects_unknown_tools_level(tmp_path: Path) -> None:
    skill = _fixture(tmp_path, {"scout": "everything"}, "roles: {}\n")

    result = _run(tmp_path, skill=skill)

    assert result.returncode != 0
    assert "need name, description, tools" in result.stderr


def test_runtime_subcommand(tmp_path: Path) -> None:
    _fixture(
        tmp_path,
        {"skeptic": "run-only"},
        "roles:\n  skeptic: [claude, codex:gpt-x@high]\n",
    )
    out = _run(tmp_path, "runtime", "skeptic", "codex")
    assert out.returncode == 0, out.stderr
    assert out.stdout == "gpt-x high\n"
    assert _run(tmp_path, "runtime", "skeptic", "claude").stdout == "- -\n"
    assert _run(tmp_path, "runtime", "scout", "codex").stdout == "\n"  # no entry


def test_a_role_left_out_runs_as_lead(tmp_path: Path) -> None:
    """profile-v2 PV5: `roles` may list only the roles that differ from lead."""
    _fixture(tmp_path, {"skeptic": "run-only"}, "roles:\n  lead: claude-opus@high\n")
    assert _run(tmp_path, "runtime", "skeptic", "claude").stdout == "opus high\n"
    assert _run(tmp_path, "runtime", "skeptic", "codex").stdout == "\n"


def test_a_listed_role_keeps_its_own_runtime(tmp_path: Path) -> None:
    """The long form is unchanged: a listed role never borrows lead's entry."""
    _fixture(
        tmp_path,
        {"skeptic": "run-only"},
        "roles:\n  lead: claude-opus\n  skeptic: codex:gpt-x\n",
    )
    assert _run(tmp_path, "runtime", "skeptic", "codex").stdout == "gpt-x -\n"
    assert _run(tmp_path, "runtime", "skeptic", "claude").stdout == "\n"


def test_no_front_matter_is_one_line(tmp_path: Path) -> None:
    skill = _fixture(tmp_path, {"scout": "read-only"}, "roles: {}\n")
    (skill / "roles" / "scout.md").write_text("Just text.\n", encoding="utf-8")
    result = _run(tmp_path, skill=skill)
    assert result.returncode == 2
    assert "no front matter" in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1


def test_a_full_model_name_stays_whole(tmp_path: Path) -> None:
    """D54: `claude-opus-5-6` came out as `opus-5-6`, which is no model."""
    skill = _fixture(
        tmp_path, {"scout": "read-only"}, "roles:\n  scout: claude-opus-5-6@high\n"
    )
    assert _run(tmp_path, skill=skill).returncode == 0
    scout = (tmp_path / ".claude/agents/tt-scout.md").read_text(encoding="utf-8")
    assert "model: claude-opus-5-6\n" in scout
