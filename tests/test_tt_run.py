"""tt_run: when an answer counts, and that a missing vendor stops nothing."""

import os
import re
import subprocess
import time
from pathlib import Path

import pytest
from conftest import find_sh
from test_tt_guard import SCRIPTS, _git, _repo

ANSWER = "echo 'One look.' >\"$answer\"; echo '**findings: 0**' >>\"$answer\""


def _fake(tmp: Path, does: str) -> Path:
    fake = tmp / "fake_codex.sh"
    fake.write_text(
        """#!/bin/sh
while [ $# -gt 0 ]; do
  [ "$1" = -C ] && dir=$2
  [ "$1" = -o ] && answer=$2
  shift
done
cat >"$HERE/prompt.txt"
echo "model: gpt-seen"
"""
        + does
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    fake.chmod(0o755)
    return fake


def _command(root: Path, *args: str) -> list[str]:
    card = root.parent / "card.md"
    card.write_text("Look at X.\n", encoding="utf-8")
    tail = ["--skill", str(root / "skill")]
    return [find_sh(), str(SCRIPTS / "tt_run.sh"), *args, *tail]


def _env(root: Path, codex: str) -> dict[str, str]:
    env = {**os.environ, "TT_CODEX": codex, "HERE": str(root.parent), "MSYS": "noglob"}
    env.pop("TT_WORKER", None)
    return env


def _run(
    root: Path, does: str, *args: str, role: str = "skeptic", codex: str = ""
) -> subprocess.CompletedProcess[str]:
    fake = codex or str(_fake(root.parent, does))
    return subprocess.run(
        _command(root, role, str(root.parent / "card.md"), *args),
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_env(root, fake),
        check=False,
    )


def _receipt(root: Path) -> str:
    result = subprocess.run(
        _command(root, "receipt"),
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_env(root, "none"),
        check=False,
    )
    return result.stdout + result.stderr


def test_a_usable_answer_leaves_a_receipt_for_this_change(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / ".gitignore").write_text(".tientien/state/\n", encoding="utf-8")
    result = _run(root, ANSWER)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "One look." in result.stdout
    [file] = (root / ".tientien/state/runs").glob("*.receipt")
    text = file.read_text(encoding="utf-8")
    assert "model: gpt-seen" in text
    assert "status: usable" in text
    assert "tt-run: valid" in _receipt(root)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "the same content")
    assert "tt-run: valid" in _receipt(root)
    (root / "src/new.py").write_text("y = 1\n", encoding="utf-8")  # untracked counts
    stored = _git(root, "count-objects")
    assert "tt-run: stale" in _receipt(root)
    assert _git(root, "count-objects") == stored  # Codex keeps .git read-only


@pytest.mark.parametrize(
    "does",
    [
        "exit 0",
        "echo 'All good.' >\"$answer\"",
        "echo 'findings: none' >\"$answer\"",
        "echo 'findings: 0 unfinished' >\"$answer\"",
    ],
)
def test_an_answer_that_says_nothing_is_not_a_review(tmp_path: Path, does: str) -> None:
    """D48: the worker only exited, and the run was `ok`."""
    root = _repo(tmp_path)
    result = _run(root, does)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "unchecked: no usable answer" in result.stdout
    assert "on this host in a fresh context" in result.stdout
    assert "tt-run: unchecked" in _receipt(root)


@pytest.mark.parametrize(
    ("does", "why"),
    [
        ('echo "ERROR: You\'ve hit your usage limit."; exit 1', "usage limit"),
        # the program may end with 0 and say it as its answer
        ("echo 'You have reached your weekly limit' >\"$answer\"", "usage limit"),
        ("echo 'Not logged in. Run codex login.' >&2; exit 1", "not logged in"),
    ],
)
def test_without_the_other_vendor_the_work_goes_on(
    tmp_path: Path, does: str, why: str
) -> None:
    """One host alone: said once, no error, not tried again for an hour."""
    root = _repo(tmp_path)
    first = _run(root, does)
    assert first.returncode == 4, first.stdout + first.stderr
    assert f"codex unavailable ({why}" in first.stdout
    assert "on this host in a fresh context" in first.stdout
    assert first.stderr == ""

    again = _run(root, f'touch "$HERE/started"; {ANSWER}')
    assert again.returncode == 4
    assert not (tmp_path / "started").exists()

    back = _run(root, ANSWER, "--retry")
    assert back.returncode == 0, back.stdout + back.stderr
    assert _run(root, ANSWER).returncode == 0  # and it stays back


def test_a_vendor_that_is_not_installed_is_no_error(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = _run(root, "", codex="no-such-codex")
    assert result.returncode == 4
    assert "codex unavailable (not installed)" in result.stdout
    assert result.stderr == ""


def test_code_that_mentions_a_quota_is_not_a_quota(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    noise = "echo 'tests/test_subscription.py: ok'; echo 'm = \"Not logged in\"'"
    result = _run(root, f"{noise}; exit 7")
    assert result.returncode == 3
    assert "codex ended with 7" in result.stdout


def _wait_for(path: Path, seconds: float = 30) -> bool:
    end = time.monotonic() + seconds
    while not path.exists() and time.monotonic() < end:
        time.sleep(0.1)
    return path.exists()


def test_the_time_limit_stops_the_worker_and_its_children(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    slow = 'trap "" TERM; (sleep 6; echo x >"$HERE/late") & wait'
    result = _run(root, slow, "--timeout", "2")
    assert result.returncode == 4, result.stdout + result.stderr
    assert "no answer within 2 s" in result.stdout
    time.sleep(5)
    assert not (tmp_path / "late").exists()


def test_stopping_the_launcher_stops_the_worker(tmp_path: Path) -> None:
    """D51: the worker went on, and wrote a file nobody checked."""
    root = _repo(tmp_path)
    fake = _fake(tmp_path, 'echo x >"$HERE/up"; (sleep 5; echo x >"$HERE/late") & wait')
    # sh sends the signal itself: Windows has no TERM for a native caller
    command = _command(root, "skeptic", str(tmp_path / "card.md"))
    caller = tmp_path / "caller.sh"  # a file: quotes in an argument get lost on Windows
    caller.write_text(
        '/bin/sh "$@" & p=$!\nwhile [ ! -f "$HERE/up" ]; do sleep 1; done\n'
        'kill -TERM $p; wait $p; echo "exit=$?"\n',
        encoding="utf-8",
        newline="\n",
    )
    result = subprocess.run(
        # not find_sh(): Git's bin/sh.exe is a wrapper that takes the signal
        [find_sh(), str(caller), *command[1:]],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_env(root, str(fake)),
        check=False,
    )
    assert "exit=143" in result.stdout, result.stdout + result.stderr
    time.sleep(5)
    assert not (tmp_path / "late").exists()
    assert "tt-run: unchecked" in _receipt(root)
    assert len(_git(root, "worktree", "list").splitlines()) == 1


LOOK = (
    'cp -R "$dir" "$HERE/seen"; cd "$dir"; git status --short >"$HERE/status.txt"; '
    'eval "$(grep "^git diff" "$HERE/prompt.txt")" >"$HERE/diff.txt"; '
)


def test_the_copy_holds_the_change_and_no_secret(tmp_path: Path) -> None:
    """D52, SPEC R35."""
    root = _repo(tmp_path)
    (root / ".env.shared").write_text("A=1\n", encoding="utf-8")
    _git(root, "add", "-A", "-f")
    _git(root, "commit", "-q", "-m", "a tracked one")
    base = _git(root, "rev-parse", "HEAD").strip()
    (root / ".env.shared").write_text("A=sekret\n", encoding="utf-8")
    _git(root, "commit", "-q", "-a", "-m", "it changed")
    empty = root / "empty-inner"  # git cannot add it, and that emptied the change
    empty.mkdir()
    _git(empty, "init", "-q")
    (empty / "f").write_text("f\n", encoding="utf-8")
    _git(root, "config", "diff.noprefix", "true")  # D53: stopped the launch
    (root / ".gitignore").write_text("secret.txt\n.env.local\n", encoding="utf-8")
    (root / "secret.txt").write_text("s\n", encoding="utf-8")
    (root / ".env.local").write_text("B=2\n", encoding="utf-8")
    (root / "src/.env").write_text("C=3\n", encoding="utf-8")
    (root / "src/a b.py").write_text("n = 1\n", encoding="utf-8")
    (root / "src/app.py").write_text("x = 99\n", encoding="utf-8")
    (root / "tests/test_app.py").unlink()
    nested = root / "vendor/inner"
    nested.mkdir(parents=True)
    _git(nested, "init", "-q")
    (nested / "f").write_text("f\n", encoding="utf-8")
    _git(nested, "add", "-A")
    _git(nested, "commit", "-q", "-m", "inner")

    result = _run(root, LOOK + ANSWER, "--base", base)

    assert result.returncode == 0, result.stdout + result.stderr
    seen = tmp_path / "seen"
    names = {p.name for p in seen.rglob("*") if p.is_file()}
    assert {"app.py", "a b.py", ".gitignore"} <= names
    assert not {n for n in names if n.startswith(".env")} | ({"secret.txt"} & names)
    assert not (seen / "tests/test_app.py").exists()
    assert (seen / "src/app.py").read_text(encoding="utf-8") == "x = 99\n"
    status = (tmp_path / "status.txt").read_text(encoding="utf-8")
    assert " M src/app.py" in status
    assert ".env" not in status
    assert "vendor/inner (a repository of its own)" in result.stdout
    prompt = (tmp_path / "prompt.txt").read_text(encoding="utf-8")
    assert "vendor/inner" in prompt
    assert "empty-inner (a repository of its own)" in result.stdout
    diff = (tmp_path / "diff.txt").read_text(encoding="utf-8")
    assert "x = 99" in diff
    assert "sekret" not in diff


def test_a_run_leaves_other_worktrees_alone(tmp_path: Path) -> None:
    """A folder that is away for now, on a drive say, is no rubbish."""
    root = _repo(tmp_path)
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    tree.rename(tmp_path / "away")
    assert _run(root, ANSWER).returncode == 0
    (tmp_path / "away").rename(tree)
    assert "tt/b" in _git(tree, "status")


def test_globs_reach_the_guard_as_given(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "src/two.py").write_text("y = 1\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "two files match")
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    does = "echo 'x = 2' >\"$dir/src/new.py\"; echo 'result: done' >\"$answer\""
    args = ["--cwd", str(tree), "--allow", "src/*", "--protect", "tests/*"]
    result = _run(root, does, *args, role="builder")
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_writer_gets_no_folder_with_ignored_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    (tree / ".env").write_text("A=1\n", encoding="utf-8")
    result = _run(root, ANSWER, "--cwd", str(tree), role="builder")
    assert result.returncode == 2
    assert ".env`, which a second provider does not get" in result.stderr


@pytest.mark.skipif(os.name == "nt", reason="links need a privilege on Windows")
def test_a_link_to_outside_is_left_out(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (tmp_path / "private").write_text("p\n", encoding="utf-8")
    (root / "out").symlink_to("../private")
    (root / "in").symlink_to("src/app.py")
    (root / "up").symlink_to("..")
    result = _run(root, 'ls "$dir" >"$HERE/ls.txt"; ' + ANSWER)
    assert "out (a link to outside)" in result.stdout, result.stdout + result.stderr
    listed = (tmp_path / "ls.txt").read_text(encoding="utf-8").split()
    assert "in" in listed
    assert "out" not in listed
    assert "up" not in listed


def test_a_worker_starts_no_other(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    inner = (
        f'sh "{(SCRIPTS / "tt_run.sh").as_posix()}" scout x.md >"$HERE/in.txt" 2>&1; '
    )
    result = _run(root, inner + ANSWER)
    assert result.returncode == 0, result.stdout + result.stderr
    said = (tmp_path / "in.txt").read_text(encoding="utf-8")
    assert "a worker does not start another agent" in said


@pytest.mark.parametrize("roles", ["roles: {}\n", "roles:\n  lead: claude\n"])
def test_a_role_no_one_mapped_stays_on_the_host(tmp_path: Path, roles: str) -> None:
    result = _run(_repo(tmp_path, roles), ANSWER)
    assert result.returncode == 2
    assert "so it runs on the host" in result.stderr


def test_a_role_goes_only_where_the_profile_sends_it(tmp_path: Path) -> None:
    """D53: `scout: claude` started codex, without a model."""
    root = _repo(tmp_path, "roles:\n  skeptic: claude\n")
    result = _run(root, ANSWER)
    assert result.returncode == 2
    assert "does not map `skeptic` to codex" in result.stderr


def test_solo_needs_the_user(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / ".tientien/state").mkdir()
    (root / ".tientien/state/mode").write_text("solo\n", encoding="utf-8")
    refused = _run(root, ANSWER)
    assert refused.returncode == 2
    assert "only when the user asked" in refused.stderr
    asked = _run(root, ANSWER, "--user-asked")
    assert asked.returncode == 0, asked.stdout + asked.stderr


def test_a_writer_is_told_how_its_work_gets_in(tmp_path: Path) -> None:
    """D49: the worker may not commit, and the Lead merged an empty branch."""
    root = _repo(tmp_path)
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    does = "echo 'x = 2' >\"$dir/src/app.py\"; echo 'result: done' >\"$answer\""
    result = _run(root, does, "--cwd", str(tree), role="builder")
    assert result.returncode == 0, result.stdout + result.stderr
    assert re.search(
        r"next: read the diff in .*wt, commit it there, then merge", result.stdout
    )


def test_a_submodule_is_not_a_linked_worktree(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    outer = tmp_path / "outer"
    outer.mkdir()
    _git(outer, "init", "-q")
    _git(
        outer,
        "-c",
        "protocol.file.allow=always",
        "submodule",
        "add",
        "-q",
        str(root),
        "sub",
    )
    result = _run(root, ANSWER, "--cwd", str(outer / "sub"), role="builder")
    assert result.returncode == 2
    assert "linked worktree" in result.stderr


BOTH = "roles:\n  lead: codex\n  reviewer: [codex, claude-opus-5-6@high]\n"
SAYS = """#!/bin/sh
cat >"$HERE/prompt.txt"; pwd >"$HERE/pwd.txt"; ls -a >"$HERE/ls.txt"
printf '%s\\n' "$@" >"$HERE/args.txt"
cat "$HERE/says.json"; exit "$(cat "$HERE/code")"
"""


def _claude(
    root: Path, says: str, code: int = 0, *args: str, role: str = "reviewer"
) -> subprocess.CompletedProcess[str]:
    here = root.parent
    fake = here / "fake_claude.sh"
    fake.write_text(SAYS, encoding="utf-8", newline="\n")
    fake.chmod(0o755)
    (here / "says.json").write_text(says, encoding="utf-8")
    (here / "code").write_text(str(code), encoding="utf-8")
    env = {**_env(root, "no-such-codex"), "TT_CLAUDE": str(fake)}
    return subprocess.run(
        _command(root, role, str(here / "card.md"), "--on", "claude", *args),
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_claude_reviews_with_the_diff_and_no_shell(tmp_path: Path) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    (root / "src/new.py").write_text("y = 41\n", encoding="utf-8")
    (root / "src/.env").write_text("C=sekret\n", encoding="utf-8")
    says = (
        '{"type":"result","is_error":false,"result":"See `a\\\\b` \\"x\\".\\n\\nfindings: 1",'
        '"modelUsage":{"claude-haiku-9":{"inputTokens":1},"claude-opus-5-6":{"x":1}}}'
    )
    result = _claude(root, says)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'See `a\\b` "x".\n\nfindings: 1' in result.stdout
    prompt = (tmp_path / "prompt.txt").read_text(encoding="utf-8")
    assert "+y = 41" in prompt
    assert "sekret" not in prompt
    assert "tt-run-" in (tmp_path / "pwd.txt").read_text(encoding="utf-8")
    args = (tmp_path / "args.txt").read_text(encoding="utf-8").split("\n")
    assert args[args.index("--tools") + 1] == "Read,Grep,Glob"
    assert args[args.index("--model") + 1] == "claude-opus-5-6"
    assert "--safe-mode" in args
    [file] = (root / ".tientien/state/runs").glob("*.receipt")
    receipt = file.read_text(encoding="utf-8")
    assert "vendor: claude\nmodel: claude-opus-5-6\n" in receipt


def test_codex_alone_goes_on_without_claude(tmp_path: Path) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    says = '{"is_error":true,"result":"You\'ve hit your session limit"}'
    result = _claude(root, says, 1)
    assert result.returncode == 4, result.stdout + result.stderr
    assert "claude unavailable (usage limit" in result.stdout
    assert (root / ".tientien/state/unavailable-claude").exists()
    assert not (root / ".tientien/state/unavailable-codex").exists()


def test_an_error_of_claude_is_no_review(tmp_path: Path) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    result = _claude(root, '{"is_error":true,"result":"findings: 0"}')
    assert result.returncode == 3, result.stdout + result.stderr
    result = _claude(root, '{"is_error":false,"result":"findings: 0')  # cut off
    assert result.returncode == 3, result.stdout + result.stderr


def test_a_review_of_nothing_says_so(tmp_path: Path) -> None:
    """Committed work without --base: the reviewer read an empty diff."""
    root = _repo(tmp_path, BOTH, consent="[claude]")
    result = _claude(root, '{"is_error":false,"result":"findings: 0"}')
    assert "for committed work pass --base" in result.stdout
    assert "no change was read" in _receipt(root)


def test_a_hidden_edit_is_read_and_env_is_no_card(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _git(root, "update-index", "--assume-unchanged", "src/app.py")
    (root / "src/app.py").write_text("x = 77\n", encoding="utf-8")
    result = _run(root, 'cat "$dir/src/app.py" >"$HERE/app.txt"; ' + ANSWER)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / "app.txt").read_text(encoding="utf-8") == "x = 77\n"
    assert _git(root, "ls-files", "-v", "src/app.py").startswith("h ")  # still set
    (tmp_path / ".env").write_text("A=1\n", encoding="utf-8")
    refused = subprocess.run(
        _command(root, "skeptic", str(tmp_path / ".env")),
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_env(root, "none"),
        check=False,
    )
    assert refused.returncode == 2
    assert "cannot be a `.env*` file" in refused.stderr


def test_only_the_reviewer_runs_on_claude(tmp_path: Path) -> None:
    root = _repo(tmp_path, "roles:\n  lead: claude\n", consent="[claude]")
    result = _claude(root, "{}", role="skeptic")
    assert result.returncode == 2
    assert "runs on the host" in result.stderr
