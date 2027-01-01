"""`skills/recover-task/keep.sh` (SPEC R61): work that is not committed is on a branch, or the script says
what is not. A rescue that reports success and holds nothing loses the work at the next undo."""

import shutil
import subprocess
from pathlib import Path

import pytest

KEEP = Path(__file__).resolve().parents[1] / "skills/recover-task/keep.sh"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.autocrlf=false", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    top = tmp_path / "my shop"
    top.mkdir()
    git(top, "init", "-q", "-b", "work")
    git(top, "config", "user.name", "t")
    git(top, "config", "user.email", "t@example.com")
    git(top, "config", "core.autocrlf", "false")
    for name in ("old.txt", "gone.txt", "both.txt", "sub/in.txt"):
        write(top / name, "1\n")
    git(top, "add", ".")
    git(top, "commit", "-qm", "a")
    return top


def keep(where: Path, *args: str) -> subprocess.CompletedProcess[str]:
    sh = shutil.which("sh")
    assert sh
    return subprocess.run(
        [sh, KEEP.as_posix(), *args],
        cwd=where,
        capture_output=True,
        text=True,
        check=False,
    )


def branches(repo: Path) -> list[str]:
    return git(
        repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/rescue*"
    ).split()


def state(repo: Path) -> str:
    return (
        git(repo, "status", "--porcelain=v1", "-uall")
        + git(repo, "ls-files", "-s")
        + git(repo, "rev-parse", "HEAD")
        + git(repo, "branch", "--show-current")
    )


@pytest.mark.parametrize("where", [".", "sub"])
def test_everything_is_kept_and_nothing_moves(repo: Path, where: str) -> None:
    write(repo / "old.txt", "2\n")
    (repo / "gone.txt").unlink()
    write(repo / "both.txt", "staged\n")
    git(repo, "add", "both.txt")
    write(repo / "both.txt", "later\n")
    write(repo / "sub/new name.txt", "n\n")
    before = state(repo)
    done = keep(repo / where)
    assert done.returncode == 0, done.stderr
    assert state(repo) == before
    (kept,) = branches(repo)
    names = git(repo, "diff", "--name-status", "work", kept).splitlines()
    assert names == ["M\tboth.txt", "D\tgone.txt", "M\told.txt", "A\tsub/new name.txt"]
    assert git(repo, "show", f"{kept}:both.txt") == "later\n"
    assert git(repo, "show", f"{kept}~1:both.txt") == "staged\n"
    assert "NOT" not in done.stdout


def test_passwords_stay_out_and_are_named(repo: Path) -> None:
    for name in ("sub/.env.local", "Passwords.txt", "mine.txt", "ok.txt"):
        write(repo / name, "x\n")
    done = keep(repo, "mine.txt")
    (kept,) = branches(repo)
    assert git(repo, "diff", "--name-only", "work", kept).split() == ["ok.txt"]
    left = done.stdout.split("NOT on a branch")[1]
    assert all(n in left for n in ("sub/.env.local", "Passwords.txt", "mine.txt"))


def test_a_staged_password_is_on_no_commit(repo: Path) -> None:
    write(repo / ".env", "KEY=1\n")
    write(repo / "ok.txt", "x\n")
    git(repo, "add", ".")
    keep(repo)
    (kept,) = branches(repo)
    assert ".env" not in git(repo, "log", "--name-only", "--format=", f"work..{kept}")


def test_a_project_inside_is_never_a_silent_loss(repo: Path) -> None:
    write(repo / "old.txt", "2\n")
    write(repo / "nest/x.txt", "x\n")
    git(repo / "nest", "init", "-q")
    done = keep(repo)  # git add stops at a project without a commit
    assert done.returncode == 1
    assert "NOT kept" in done.stderr
    assert branches(repo) == []


def test_an_inner_project_with_a_commit_is_named(repo: Path) -> None:
    write(repo / "nest/x.txt", "x\n")
    git(repo / "nest", "init", "-q")
    git(repo / "nest", "add", ".")
    who = ("-c", "user.name=t", "-c", "user.email=t@example.com")
    git(repo / "nest", *who, "commit", "-qm", "n")
    assert "project of its own" in keep(repo).stdout


def test_no_commit_and_no_git_say_so(tmp_path: Path) -> None:
    assert keep(tmp_path).returncode == 1
    git(tmp_path, "init", "-q")
    write(tmp_path / "a.txt", "a\n")
    done = keep(tmp_path)
    assert done.returncode == 1
    assert "copy the whole folder" in done.stderr


def test_ignored_files_and_an_empty_rescue_are_said(repo: Path) -> None:
    assert "nothing to keep" in keep(repo).stdout
    assert branches(repo) == []
    write(repo / ".gitignore", "*.db\n")
    write(repo / "shop.db", "x\n")
    assert "git ignores are not kept" in keep(repo).stdout


def test_an_open_merge_keeps_the_files(repo: Path) -> None:
    git(repo, "switch", "-qc", "other")
    write(repo / "old.txt", "theirs\n")
    git(repo, "commit", "-qam", "b")
    git(repo, "switch", "-q", "work")
    write(repo / "old.txt", "ours\n")
    git(repo, "commit", "-qam", "c")
    subprocess.run(
        ["git", "-C", str(repo), "merge", "other"], capture_output=True, check=False
    )
    before = state(repo)
    done = keep(repo)
    assert done.returncode == 0, done.stderr
    assert state(repo) == before
    (kept,) = branches(repo)
    assert "<<<<<<<" in git(repo, "show", f"{kept}:old.txt")
