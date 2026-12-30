"""tt_guard flags files a role may not touch; tt_run picks sandbox and worktree."""

import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tientien-mode/scripts"
from conftest import find_sh

LEVELS = {
    "scout": "read-only",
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


def _repo(tmp_path: Path, roles: str = "roles: {}\n", consent: str = "[codex]") -> Path:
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
        f"data_consent: {consent}\n{roles}", encoding="utf-8"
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
    assert Path(cmd[5]).resolve() == root.resolve()
    assert cmd[6:] == ["-m", "gpt-x", "-c", 'model_reasoning_effort="high"', "-"]


def test_run_write_role_needs_linked_worktree(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    card = root.parent / "card.md"
    card.write_text("Build X.\n", encoding="utf-8")
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/builder")

    no_cwd = _script("tt_run.sh", root, "builder", str(card), "--dry-run")
    main = _script(
        "tt_run.sh", root, "builder", str(card), "--cwd", str(root), "--dry-run"
    )
    cmd = _cmd(
        _script(
            "tt_run.sh", root, "builder", str(card), "--cwd", str(tree), "--dry-run"
        )
    )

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
while [ $# -gt 0 ]; do [ "$1" = -C ] && dir=$2; shift; done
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
