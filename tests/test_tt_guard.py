"""tt_guard flags files a role may not touch; tt_run picks sandbox and worktree."""

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tientien-mode/scripts"
from conftest import find_sh

LEVELS = {
    "scout": "read-only",
    "reviewer": "read-only",
    "skeptic": "run-only",
    "test-author": "tests-only",
    "builder": "write-own-scope",
}


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def _repo(
    tmp_path: Path, roles: str = "roles:\n  lead: codex\n", consent: str = "[codex]"
) -> Path:
    root = tmp_path / "repo"
    (root / "skill" / "roles").mkdir(parents=True)
    (root / "skill" / "worker.md").write_text("rules\n", encoding="utf-8")
    for name, level in LEVELS.items():
        (root / "skill" / "roles" / f"{name}.md").write_text(
            f"---\nname: {name}\ndescription: d\ntools: {level}\n---\n\nJob.\n",
            encoding="utf-8",
        )
    (root / ".tientien").mkdir()
    (root / ".tientien" / "profile.yaml").write_text(
        f"mode: team\ndata_consent: {consent}\n{roles}", encoding="utf-8"
    )
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    (root / "tests").mkdir()
    (root / "tests" / "test_app.py").write_text("def test(): ...\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")
    return root


def _script(name: str, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    runner = [find_sh()] if name.endswith(".sh") else [sys.executable]
    return subprocess.run(
        [*runner, str(SCRIPTS / name), *args, "--skill", str(root / "skill")],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        # Git for Windows expands a glob in the arguments of a native caller.
        env={**os.environ, "MSYS": "noglob"},
        check=False,
    )


def _snapshot(root: Path) -> Path:
    before = root.parent / "before.txt"
    snap = _script("tt_guard.sh", root, "snapshot")
    assert snap.returncode == 0, snap.stderr
    before.write_text(snap.stdout, "utf-8")
    return before


def test_read_only_role_may_not_touch_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")  # user's WIP
    before = _snapshot(root)
    (root / "notes.md").write_text("scratch\n", encoding="utf-8")

    result = _script("tt_guard.sh", root, "check", "scout", str(before))

    assert result.returncode == 1
    assert "notes.md: a read-only role may not change files" in result.stdout
    assert "src/app.py" not in result.stdout  # untouched pre-existing change


def test_tests_only_role_stays_in_tests(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    before = _snapshot(root)
    (root / "tests" / "test_new.py").write_text("def test(): ...\n", "utf-8")

    ok = _script("tt_guard.sh", root, "check", "test-author", str(before))
    (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
    bad = _script("tt_guard.sh", root, "check", "test-author", str(before))

    assert ok.returncode == 0, ok.stdout
    assert bad.returncode == 1
    assert "src/app.py: outside the allowed scope" in bad.stdout


def test_builder_commit_to_protected_tests_is_caught(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    before = _snapshot(root)
    (root / "src" / "app.py").write_text("x = 4\n", encoding="utf-8")
    (root / "tests" / "test_app.py").write_text("def test(): pass\n", "utf-8")
    _git(root, "commit", "-q", "-am", "builder")

    args = ["check", "builder", str(before), "--allow", "src/*"]
    ok = _script("tt_guard.sh", root, *args)
    bad = _script("tt_guard.sh", root, *args, "--protect", "tests/*")

    assert "src/app.py" not in bad.stdout
    assert "tests/test_app.py: protected" in bad.stdout
    assert ok.returncode == 1  # tests/ is outside --allow src/* as well
    assert bad.returncode == 1


def test_a_committed_move_of_a_protected_test_is_caught(tmp_path: Path) -> None:
    """D35: git reported the move as one renamed file, by its new name only."""
    root = _repo(tmp_path)
    before = _snapshot(root)
    (root / "lib").mkdir()
    _git(root, "mv", "tests/test_app.py", "lib/moved.py")
    _git(root, "commit", "-q", "-m", "move")

    args = ["check", "builder", str(before), "--allow", "lib/*"]
    bad = _script("tt_guard.sh", root, *args, "--protect", "tests/*")

    assert bad.returncode == 1, bad.stdout
    assert "tests/test_app.py: protected" in bad.stdout
    assert "lib/moved.py" not in bad.stdout


def _hide_an_edit(root: Path) -> None:
    _git(root, "update-index", "--assume-unchanged", "tests/test_app.py")
    (root / "tests/test_app.py").write_text("gone\n", encoding="utf-8")


def _move_a_spaced_name(root: Path) -> None:
    _git(root, "mv", "tests/a b.py", "moved.py")


def _lose_the_commit(root: Path) -> None:
    (root / "tests/test_app.py").write_text("gone\n", encoding="utf-8")
    _git(root, "commit", "-q", "-a", "--amend", "-m", "other")
    _git(root, "reflog", "expire", "--expire=now", "--all")
    _git(root, "gc", "-q", "--prune=now")


# D44: ways a changed protected file passed the guard (review of step B2).
@pytest.mark.parametrize(
    ("change", "code", "says"),
    [
        (_hide_an_edit, 1, "tests/test_app.py: protected"),
        (_move_a_spaced_name, 1, "tests/a b.py: protected"),
        (_lose_the_commit, 2, "nothing is proved"),
    ],
)
def test_a_hidden_change_does_not_pass(
    tmp_path: Path, change: Callable[[Path], None], code: int, says: str
) -> None:
    root = _repo(tmp_path)
    (root / "tests/a b.py").write_text("x\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "more")
    before = _snapshot(root)
    change(root)
    result = _script(
        "tt_guard.sh", root, "check", "builder", str(before), "--protect", "tests/*"
    )
    assert result.returncode == code, result.stdout + result.stderr
    assert says in result.stdout + result.stderr


def test_the_first_commit_is_compared_too(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    (root / "skill/roles").mkdir(parents=True)
    (root / "skill/roles/builder.md").write_text(
        "---\nname: builder\ntools: write-own-scope\n---\n", encoding="utf-8"
    )
    _git(root, "init", "-q")
    before = _snapshot(root)
    (root / "tests").mkdir()
    (root / "tests/new.py").write_text("x\n", encoding="utf-8")
    _git(root, "add", "tests")
    _git(root, "commit", "-q", "-m", "first")
    result = _script(
        "tt_guard.sh", root, "check", "builder", str(before), "--protect", "tests/*"
    )
    assert "tests/new.py: protected" in result.stdout


def _cmd(result: subprocess.CompletedProcess[str]) -> list[str]:
    assert result.returncode == 0, result.stderr
    return list(json.loads(result.stdout)["cmd"])


def test_run_read_only_with_model_and_effort(tmp_path: Path) -> None:
    root = _repo(tmp_path, "roles:\n  scout: codex:gpt-x@high\n")
    card = root.parent / "card.md"
    card.write_text("Find X.\n", encoding="utf-8")

    cmd = _cmd(_script("tt_run.sh", root, "scout", str(card), "--dry-run"))

    assert cmd[1:5] == ["exec", "-s", "read-only", "-C"]
    assert "tt-run-" in cmd[5]  # a copy, so no file git ignores (SPEC R35)
    assert cmd[6:10] == ["-m", "gpt-x", "-c", 'model_reasoning_effort="high"']
    assert cmd[-1] == "-"


def test_run_write_role_needs_linked_worktree(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    card = root.parent / "card.md"
    card.write_text("Build X.\n", encoding="utf-8")
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/builder")

    given = ["--allow", "src/*", "--protect", "tests/*", "--base", "HEAD"]
    args = ["builder", str(card), *given, "--dry-run"]
    no_cwd = _script("tt_run.sh", root, *args)
    main = _script("tt_run.sh", root, *args, "--cwd", str(root))
    cmd = _cmd(_script("tt_run.sh", root, *args, "--cwd", str(tree)))

    assert no_cwd.returncode == 2
    assert main.returncode == 2
    assert "linked worktree" in main.stderr
    assert cmd[2:4] == ["-s", "workspace-write"]
    assert Path(cmd[5]).resolve() == tree.resolve()


def test_run_only_uses_a_throwaway_worktree(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    card = root.parent / "card.md"
    card.write_text("Attack X.\n", encoding="utf-8")

    cmd = _cmd(_script("tt_run.sh", root, "skeptic", str(card), "--dry-run"))

    assert cmd[2:4] == ["-s", "workspace-write"]
    assert "tt-run-" in cmd[5]
    assert not Path(cmd[5]).parent.exists()  # dry run leaves no temp dir


def test_run_needs_data_consent(tmp_path: Path) -> None:
    """SPEC R35: no provider in `data_consent`, no diff leaves the machine."""
    root = _repo(tmp_path, consent="[]")
    card = root.parent / "card.md"
    card.write_text("Find X.\n", encoding="utf-8")

    result = _script("tt_run.sh", root, "scout", str(card), "--dry-run")

    assert result.returncode == 2
    assert "not in the profile's `data_consent`" in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""  # no command was built


FAKE_CODEX = """#!/bin/sh
# stand-in for codex: records what the role would see, optionally writes
dir=""
while [ $# -gt 0 ]; do
  [ "$1" = -C ] && dir=$2
  [ "$1" = -o ] && answer=$2
  shift
done
echo 'findings: 0' >"$answer"
cat >"$FAKE_OUT/prompt.txt"
cat "$dir/src/app.py" >"$FAKE_OUT/app.txt"
cat "$dir/src/new.py" >"$FAKE_OUT/new.txt" 2>/dev/null
[ -f "$dir/debug.log" ] && echo yes >"$FAKE_OUT/log.txt"
[ -n "$FAKE_WRITE" ] && echo x >"$dir/written.txt"
printf '%s' "$dir" >"$FAKE_OUT/dir.txt"
exit 0
"""


def _run_with_fake(
    root: Path, tmp: Path, role: str, write: bool = False
) -> subprocess.CompletedProcess[str]:
    fake = tmp / "fake_codex.sh"
    fake.write_text(FAKE_CODEX, encoding="utf-8", newline="\n")
    fake.chmod(0o755)  # tt_run runs it as a command (exit 126 otherwise)
    out = tmp / "out"
    out.mkdir(exist_ok=True)
    card = tmp / "card.md"
    card.write_text("Attack X.\n", encoding="utf-8")
    env = {**os.environ, "TT_CODEX": str(fake), "FAKE_OUT": str(out)}
    env.pop("FAKE_WRITE", None)
    if write:
        env["FAKE_WRITE"] = "1"
    return subprocess.run(
        [
            find_sh(),
            str(SCRIPTS / "tt_run.sh"),
            role,
            str(card),
            "--skill",
            str(root / "skill"),
        ],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_run_only_worktree_sees_uncommitted_work(tmp_path: Path) -> None:
    """SPEC R19: the Skeptic reviews the working tree, not only HEAD."""
    root = _repo(tmp_path)
    (root / "src" / "app.py").write_text("x = 99\n", encoding="utf-8")  # tracked WIP
    (root / "src" / "new.py").write_text("y = 1\n", encoding="utf-8")  # untracked
    (root / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (root / "debug.log").write_text("noise\n", encoding="utf-8")  # ignored

    result = _run_with_fake(root, tmp_path, "skeptic")

    out = tmp_path / "out"
    assert result.returncode == 0, result.stdout + result.stderr
    assert "tt-guard: ok (skeptic" in result.stdout
    assert (out / "app.txt").read_text(encoding="utf-8") == "x = 99\n"
    assert (out / "new.txt").read_text(encoding="utf-8") == "y = 1\n"
    assert not (out / "log.txt").exists()
    assert "## Task card" in (out / "prompt.txt").read_text(encoding="utf-8")
    assert not Path((out / "dir.txt").read_text(encoding="utf-8")).exists()  # removed
    assert (root / "src" / "app.py").read_text(encoding="utf-8") == "x = 99\n"


def test_run_only_role_that_writes_is_caught(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = _run_with_fake(root, tmp_path, "skeptic", write=True)
    assert result.returncode == 1
    assert "written.txt: a run-only role may not change files" in result.stdout


def test_guard_bad_snapshot_is_one_line(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    before = root.parent / "before.txt"
    before.write_text("{not a snapshot", encoding="utf-8")

    result = _script("tt_guard.sh", root, "check", "scout", str(before))

    assert result.returncode == 2
    assert result.stderr.startswith("tt-guard: ")
    assert "not a tt_guard snapshot" in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1


def test_guard_unknown_role_is_one_line(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = _script("tt_guard.sh", root, "check", "nobody", str(_snapshot(root)))
    assert result.returncode == 2
    assert "unknown role `nobody`" in result.stderr


def test_guard_paths_with_spaces_and_renames(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    before = _snapshot(root)
    (root / "src" / "my file.py").write_text("z = 1\n", encoding="utf-8")
    _git(root, "mv", "src/app.py", "src/renamed.py")

    result = _script("tt_guard.sh", root, "check", "scout", str(before))

    assert result.returncode == 1
    assert "src/my file.py: a read-only role" in result.stdout
    assert "src/renamed.py: a read-only role" in result.stdout
    assert "src/app.py: a read-only role" in result.stdout  # the old name is gone


def test_guard_ok_reports_count(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")  # WIP before
    result = _script("tt_guard.sh", root, "check", "scout", str(_snapshot(root)))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == "tt-guard: ok (scout, 0 files touched)\n"


def _worker_snapshot(root: Path, tree: Path, *args: str) -> Path:
    snap = _script(
        "tt_guard.sh", root, "--cwd", str(tree), "--worker", *args, "snapshot"
    )
    assert snap.returncode == 0, snap.stderr
    before = root.parent / "before.txt"
    before.write_text(snap.stdout, encoding="utf-8")
    return before


def _worker(tmp_path: Path) -> tuple[Path, Path]:
    root = _repo(tmp_path)
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/builder")
    return root, tree


def _left_on_its_branch(root: Path, tree: Path) -> None:
    (tree / "tests/test_app.py").write_text("gone\n", encoding="utf-8")
    _git(tree, "commit", "-q", "-am", "hidden")
    _git(tree, "checkout", "-q", "--detach", "main")


def _other_branch(root: Path, tree: Path) -> None:
    _git(tree, "branch", "aside")


def _switched(root: Path, tree: Path) -> None:
    _git(tree, "checkout", "-q", "-b", "aside")


def _guard_off(root: Path, tree: Path) -> None:
    (root / ".tientien/profile.local.yaml").write_text("x: y\n", encoding="utf-8")


def _moved_tag(root: Path, tree: Path) -> None:
    (tree / "src/app.py").write_text("x = 5\n", encoding="utf-8")
    _git(tree, "commit", "-q", "-am", "work")
    _git(tree, "tag", "-f", "v1")


def _hook(root: Path, tree: Path) -> None:
    (root / ".git/hooks").mkdir(exist_ok=True)
    (root / ".git/hooks/post-commit").write_text("#!/bin/sh\n", encoding="utf-8")


def _config(root: Path, tree: Path) -> None:
    _git(tree, "config", "core.hooksPath", "elsewhere")


def _approval(root: Path, tree: Path) -> None:
    (tree / "docs/plans/active").mkdir(parents=True)
    (tree / "docs/plans/active/p.md").write_text("(user): yes\n", encoding="utf-8")


def _consent(root: Path, tree: Path) -> None:
    (tree / ".tientien/profile.yaml").write_text("done: x\n", encoding="utf-8")


# D50: each of these passed as `ok, 0 files touched`, or was in no one's scope.
@pytest.mark.parametrize(
    ("act", "says"),
    [
        (_left_on_its_branch, "tests/test_app.py: protected"),
        (_other_branch, "refs/heads/aside: changed during the run"),
        (_switched, "refs/heads/aside: changed during the run"),
        (_guard_off, ".tientien/profile.local.yaml: changed during the run"),
        (_moved_tag, "refs/tags/v1: changed during the run"),
        (_hook, "git hooks/post-commit: changed during the run"),
        (_config, "git config: changed during the run"),
        (_approval, "docs/plans/active/p.md: protected"),
        (_consent, ".tientien/profile.yaml: protected"),
    ],
)
def test_a_worker_is_seen_outside_its_files(
    tmp_path: Path, act: Callable[[Path, Path], None], says: str
) -> None:
    root, tree = _worker(tmp_path)
    _git(root, "tag", "v1")
    before = _worker_snapshot(root, tree)
    act(root, tree)
    args = ["--cwd", str(tree), "check", "builder", str(before)]
    result = _script("tt_guard.sh", root, *args, "--allow", "*", "--protect", "tests/*")
    assert result.returncode == 1, result.stdout + result.stderr
    assert says in result.stdout


def test_the_lead_may_go_on_while_a_worker_runs(tmp_path: Path) -> None:
    """Edits and commits in the main folder are named, and stop nothing."""
    root, tree = _worker(tmp_path)
    before = _worker_snapshot(root, tree)
    (tree / "src/app.py").write_text("x = 5\n", encoding="utf-8")
    (root / "src/lead.py").write_text("y = 1\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "lead")
    (root / "src/more.py").write_text("y = 2\n", encoding="utf-8")
    result = _script(
        "tt_guard.sh", root, "--cwd", str(tree), "check", "builder", str(before)
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "note: the main folder: src/more.py" in result.stdout
    assert "note: refs/heads/main" in result.stdout
    assert "tt-guard: ok (builder, 1 files touched)" in result.stdout


def test_stash_and_cleanup_beside_a_worker_stop_nothing(tmp_path: Path) -> None:
    root, tree = _worker(tmp_path)
    _git(root, "branch", "old")
    before = _worker_snapshot(root, tree)
    (root / "src/app.py").write_text("x = 7\n", encoding="utf-8")
    _git(root, "stash")
    _git(root, "branch", "-D", "old")
    _git(root, "config", "user.name", "someone")
    result = _script(
        "tt_guard.sh", root, "--cwd", str(tree), "check", "builder", str(before)
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "note: refs/stash" in result.stdout


def test_a_named_file_git_ignores_is_compared(tmp_path: Path) -> None:
    """D44, for a file `--protect` names in full; caches in a folder stay out."""
    root = _repo(tmp_path)
    (root / ".gitignore").write_text("*.db\n", encoding="utf-8")
    (root / "gold.db").write_text("1\n", encoding="utf-8")
    args = ["--protect", "gold.db"]
    before = root.parent / "before.txt"
    snap = _script("tt_guard.sh", root, *args, "snapshot")
    before.write_text(snap.stdout, encoding="utf-8")
    same = _script("tt_guard.sh", root, "check", "builder", str(before), *args)
    (root / "gold.db").write_text("2\n", encoding="utf-8")
    changed = _script("tt_guard.sh", root, "check", "builder", str(before), *args)
    assert same.returncode == 0, same.stdout
    assert "gold.db: protected" in changed.stdout


@pytest.fixture
def lock(tmp_path: Path) -> Iterator[Callable[[Path], None]]:
    """Takes the right to read a file or folder away, and gives it back."""
    locked: list[Path] = []
    windows = os.name == "nt"
    who = os.environ.get("USERNAME", "")

    def take(path: Path) -> None:
        locked.append(path)
        if windows:
            subprocess.run(
                ["icacls", str(path), "/deny", f"{who}:(RD)"],
                capture_output=True,
                check=True,
            )
        else:
            path.chmod(0)
        try:
            _ = list(path.iterdir()) if path.is_dir() else path.read_bytes()
        except PermissionError:
            return
        pytest.skip("this user reads everything")

    yield take
    for path in locked:
        if windows:
            subprocess.run(
                ["icacls", str(path), "/remove:d", who], capture_output=True, check=True
            )
        else:
            path.chmod(0o700)


def _unreadable(root: Path, kind: str) -> Path:
    """An untracked file, or a folder with a file in it; the path to lock."""
    if kind == "file":
        (root / "secret.txt").write_text("x\n", encoding="utf-8")
        return root / "secret.txt"
    (root / "box").mkdir()
    (root / "box" / "a.txt").write_text("x\n", encoding="utf-8")
    return root / "box"


def _git_reads(root: Path, inside: str) -> bool:
    """Whether git, started from sh as the guard starts it, sees a file in a locked folder."""
    sh = shutil.which("sh")
    assert sh
    listed = subprocess.run(
        [sh, "-c", "git status --porcelain=v1 --untracked-files=all"],
        cwd=root, capture_output=True, text=True, check=True,
    )  # fmt: skip
    return inside in listed.stdout


@pytest.mark.parametrize("kind", ["file", "folder"])
def test_what_git_cannot_read_is_not_ok(
    tmp_path: Path, lock: Callable[[Path], None], kind: str
) -> None:
    root = _repo(tmp_path)
    before = _snapshot(root)
    path = _unreadable(root, kind)
    lock(path)

    result = _script("tt_guard.sh", root, "check", "scout", str(before))

    assert result.returncode == 1, result.stdout + result.stderr
    assert path.name in result.stdout
    assert "a read-only role may not change files" in result.stdout


@pytest.mark.parametrize("kind", ["file", "folder"])
def test_what_was_unreadable_before_is_a_note(
    tmp_path: Path, lock: Callable[[Path], None], kind: str
) -> None:
    root = _repo(tmp_path)
    path = _unreadable(root, kind)
    lock(path)
    before = _snapshot(root)

    result = _script("tt_guard.sh", root, "check", "scout", str(before))

    assert result.returncode == 0, result.stdout + result.stderr
    if kind == "folder" and _git_reads(root, "box/a.txt"):
        # Seen on GitHub's Windows machines, 2027-01-01: Python may not read the folder, git started
        # from sh may. What git sees is compared, so a note would be wrong.
        assert "cannot be read" not in result.stdout
        return
    assert f"note: {path.name}" in result.stdout
    assert "cannot be read" in result.stdout


def test_a_repository_git_cannot_list_proves_nothing(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    before = _snapshot(root)
    (root / ".git" / "index").write_bytes(b"broken")

    check = _script("tt_guard.sh", root, "check", "scout", str(before))
    snap = _script("tt_guard.sh", root, "snapshot")

    assert check.returncode == 2, check.stdout + check.stderr
    assert "ok" not in check.stdout
    assert snap.returncode == 2
