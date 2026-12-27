"""tt_uninstall.sh removes only what tientien-mode wrote (SPEC R37, C5): a dry
run first, `--apply` after the yes, user text outside the markers kept, a
second run changes nothing."""

import hashlib
import subprocess
from pathlib import Path

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/tientien-mode"
SCAFFOLD = SKILL / "scripts/tt_scaffold.sh"
UNINSTALL = SKILL / "scripts/tt_uninstall.sh"
GEN_ROLES = SKILL / "scripts/gen_roles.sh"

PROFILE = """\
schema: 1
project: Demo
language: {chat: en, files: en}
authority: [AGENTS.md]
done:
plans: docs/plans/active
decisions: docs/decisions
bricks: []
"""


def _sh(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(script), "--root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _tree(root: Path) -> dict[str, str]:
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def _installed(tmp: Path) -> Path:
    """A project after init: profile, scaffold applied, then user edits."""
    (tmp / ".tientien/state").mkdir(parents=True)
    (tmp / ".tientien/profile.yaml").write_text(PROFILE, encoding="utf-8")
    (tmp / ".tientien/state/mode").write_text("team\n", encoding="utf-8")
    (tmp / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
    result = _sh(SCAFFOLD, tmp, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    agents = tmp / "AGENTS.md"
    agents.write_text(
        "# Mine\n\n" + agents.read_text(encoding="utf-8") + "\nMy rule.\n"
    )
    return tmp


def test_dry_run_lists_and_writes_nothing(tmp_path: Path) -> None:
    root = _installed(tmp_path)
    before = _tree(root)
    result = _sh(UNINSTALL, root)
    assert result.returncode == 0, result.stderr
    assert _tree(root) == before
    out = result.stdout
    assert "remove block  AGENTS.md" in out
    assert "remove file   CLAUDE.md" in out
    assert (
        "remove lines  .gitignore: .tientien/state/* !.tientien/state/friction.md"
        in out
    )
    assert "remove folder .tientien/" in out
    assert "keep          README.md" in out
    assert "dry run; nothing removed" in out


def test_apply_removes_only_managed_text(tmp_path: Path) -> None:
    root = _installed(tmp_path)
    result = _sh(UNINSTALL, root, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "TIENTIEN" not in agents
    assert "# Mine" in agents and "My rule." in agents
    assert not (root / "CLAUDE.md").exists()
    assert not (root / ".tientien").exists()
    gitignore = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert gitignore == [
        "node_modules/",
        ".env",
        ".env.*",
        "!.env.example",
    ], "secrets stay ignored"
    assert (root / "README.md").exists()


def test_second_run_changes_nothing(tmp_path: Path) -> None:
    root = _installed(tmp_path)
    assert _sh(UNINSTALL, root, "--apply").returncode == 0
    before = _tree(root)
    result = _sh(UNINSTALL, root, "--apply")
    assert result.returncode == 0
    assert result.stdout.strip() == "tt-uninstall: nothing to remove"
    assert _tree(root) == before


def test_broken_markers_stop_before_any_change(tmp_path: Path) -> None:
    root = _installed(tmp_path)
    claude = root / "CLAUDE.md"
    claude.write_text(claude.read_text(encoding="utf-8") + "<!-- TIENTIEN:END -->\n")
    before = _tree(root)
    result = _sh(UNINSTALL, root, "--apply")
    assert result.returncode == 2
    assert "CLAUDE.md: needs exactly one TIENTIEN:BEGIN" in result.stderr
    assert _tree(root) == before


def _kept(out: str) -> set[str]:
    return {line.split()[1] for line in out.splitlines() if line.startswith("keep ")}


@pytest.mark.parametrize("stack", ["sh", "node", "python-uv"])
def test_round_trip_leaves_only_listed_files(tmp_path: Path, stack: str) -> None:
    """AF9: 7-8 scaffold files stayed and only README.md was named."""
    (tmp_path / ".tientien/state").mkdir(parents=True)
    profile = PROFILE.replace("docs/plans/active", "work/now").replace(
        "docs/decisions", "work/why"
    )
    (tmp_path / ".tientien/profile.yaml").write_text(profile, encoding="utf-8")
    assert _sh(SCAFFOLD, tmp_path, "--stack", stack, "--apply").returncode == 0
    assert _sh(GEN_ROLES, tmp_path).returncode == 0
    (tmp_path / "mine.txt").write_text("x\n", encoding="utf-8")

    dry = _sh(UNINSTALL, tmp_path)
    applied = _sh(UNINSTALL, tmp_path, "--apply")
    assert applied.returncode == 0, applied.stdout + applied.stderr
    left = set(_tree(tmp_path)) - {"mine.txt"}
    assert left == _kept(dry.stdout) == _kept(applied.stdout)
    assert {"work/now/README.md", "work/why/README.md", "scripts/check.sh"} <= left
    assert {"README.md", ".gitignore", ".gitattributes"} <= left


def test_generated_role_files_are_removed_and_the_users_agents_stay(
    tmp_path: Path,
) -> None:
    root = _installed(tmp_path)
    assert _sh(GEN_ROLES, root).returncode == 0
    mine = {
        ".claude/agents/reviewer.md": "mine\n",
        ".claude/agents/tt-mine.md": "a role I wrote, not generated\n",
    }
    for rel, text in mine.items():
        (root / rel).write_text(text, encoding="utf-8")
    dry = _sh(UNINSTALL, root).stdout
    assert "remove file   .claude/agents/tt-reviewer.md (generated role file)" in dry
    assert "remove file   .codex/agents/tt-reviewer.toml (generated role file)" in dry
    assert "tt-mine" not in dry
    assert (root / ".claude/agents/tt-reviewer.md").exists()  # dry run
    assert _sh(UNINSTALL, root, "--apply").returncode == 0
    left = {p.name for p in (root / ".claude/agents").iterdir()}
    assert left == {"reviewer.md", "tt-mine.md"}
    assert not (root / ".codex").exists()  # nothing else was in it


def test_a_broken_profile_does_not_block_the_uninstall(tmp_path: Path) -> None:
    root = _installed(tmp_path)
    (root / ".tientien/profile.yaml").write_text("schema: 1\nstray\n", "utf-8")
    result = _sh(UNINSTALL, root, "--apply")
    assert result.returncode == 0, result.stderr
    assert "docs/decisions/README.md" in _kept(result.stdout)  # the default folders
    assert not (root / ".tientien").exists()
