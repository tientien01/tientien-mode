"""check.sh takes its shortcut only when nothing but notes changed (Q2 of
docs/plans/completed/improvement-roadmap.md). In any doubt it runs everything."""

import shutil
import subprocess
from pathlib import Path

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
NOTE = "docs/plans/active/a.md"


def _git(root: Path, *args: str) -> None:
    who = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false")
    subprocess.run(["git", *who, *args], cwd=root, check=True, capture_output=True)


def _write(root: Path, rel: str, text: str = "changed\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _scope(root: Path) -> str:
    return subprocess.run(
        [find_sh(), "scripts/check.sh", "--scope"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for rel in (NOTE, "docs/spec/a.md", "skills/a.md", "docs/decisions/log.md"):
        _write(tmp_path, rel, f"{rel}\nsome text\nmore text\n")
    shutil.copy(REPO / "scripts/check.sh", tmp_path / "scripts-check.sh")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts-check.sh").rename(tmp_path / "scripts/check.sh")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "start")
    return tmp_path


def test_only_notes(repo: Path) -> None:
    _write(repo, NOTE)
    _write(repo, "docs/research/new note.md")  # untracked, and git quotes it
    _write(repo, "docs/decisions/log.md")
    _git(repo, "add", "docs/decisions/log.md")
    assert _scope(repo) == "docs-only"


@pytest.mark.parametrize(
    "other",
    ["docs/spec/a.md", "skills/a.md", "docs/research/tool.py", "docs/README.md"],
)
@pytest.mark.parametrize("staged", [True, False])
def test_anything_else_runs_everything(repo: Path, other: str, staged: bool) -> None:
    _write(repo, NOTE)
    _write(repo, other)
    if staged:
        _git(repo, "add", "-A")
    assert _scope(repo) == "full"


def test_a_file_moved_into_the_notes_runs_everything(repo: Path) -> None:
    _git(repo, "mv", "skills/a.md", "docs/plans/moved.md")
    assert _scope(repo) == "full"


def test_a_staged_change_undone_on_disk_runs_everything(repo: Path) -> None:
    """A commit would hold it, though the files look unchanged."""
    before = (repo / "skills/a.md").read_text(encoding="utf-8")
    _write(repo, "skills/a.md")
    _git(repo, "add", "-A")
    _write(repo, "skills/a.md", before)
    _write(repo, NOTE)
    assert _scope(repo) == "full"


def test_no_change_or_no_git_runs_everything(repo: Path) -> None:
    assert _scope(repo) == "full"  # nothing to judge by: work already committed
    _write(repo, NOTE)
    (repo / ".git").rename(repo / "git-gone")
    assert _scope(repo) == "full"
