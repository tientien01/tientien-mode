"""tt_run: when an answer counts, and that a missing vendor stops nothing."""

import os
import re
import subprocess
import time
from pathlib import Path

import pytest
from conftest import find_sh, loose_mkdir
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
    env["TT_PULSE"] = "0.1"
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


def _in(tree: Path) -> list[str]:
    base = _git(tree, "rev-parse", "HEAD").strip()
    given = ["--allow", "src/*", "--protect", "tests/test_app.py", "--base", base]
    return ["--cwd", str(tree), *given]


def _tree(root: Path) -> Path:
    tree = root.parent / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    return tree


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


@pytest.mark.parametrize("role", ["skeptic", "builder"])
def test_stopping_the_launcher_stops_the_worker(tmp_path: Path, role: str) -> None:
    """D51: the worker went on, and wrote a file nobody checked."""
    root = _repo(tmp_path)
    args = _in(_tree(root)) if role == "builder" else []
    fake = _fake(tmp_path, 'echo x >"$HERE/up"; (sleep 5; echo x >"$HERE/late") & wait')
    # sh sends the signal itself: Windows has no TERM for a native caller
    command = _command(root, role, str(tmp_path / "card.md"), *args)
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
    if args:  # nobody compared what it did before the stop
        again = _run(root, EDIT + DONE, *args, role="builder")
        assert again.returncode == 2
        assert "use a fresh worktree" in again.stderr
    time.sleep(5)
    assert not (tmp_path / "late").exists()
    assert "tt-run: unchecked" in _receipt(root)
    assert len(_git(root, "worktree", "list").splitlines()) == 1 + bool(args)
    assert not (root / ".tientien/state/writer").exists()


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
    args = [*_in(tree), "--protect", "tests/*"]
    result = _run(root, does, *args, role="builder")
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_writer_gets_no_folder_with_ignored_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = tmp_path / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "tt/b")
    (tree / ".env").write_text("A=1\n", encoding="utf-8")
    result = _run(root, ANSWER, *_in(tree), role="builder")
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
    result = _run(root, does, *_in(tree), role="builder")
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
    result = _run(root, ANSWER, *_in(outer / "sub"), role="builder")
    assert result.returncode == 2
    assert "linked worktree" in result.stderr


BOTH = "roles:\n  lead: codex\n  reviewer: [codex, claude-opus-5-6@high]\n"
SAYS = """#!/bin/sh
[ "$1" != --help ] || { echo "$KNOWS"; exit 0; }
cat >"$HERE/prompt.txt"; pwd >"$HERE/pwd.txt"; ls -a >"$HERE/ls.txt"
printf '%s\\n' "$@" >"$HERE/args.txt"
[ ! -f "$HERE/does.sh" ] || . "$HERE/does.sh"
cat "$HERE/says.json"; exit "$(cat "$HERE/code")"
"""


def _claude(
    root: Path,
    says: str,
    code: int = 0,
    *args: str,
    role: str = "reviewer",
    knows: str = "  --restricted   Restricted mode",
) -> subprocess.CompletedProcess[str]:
    here = root.parent
    fake = here / "fake_claude.sh"
    fake.write_text(SAYS, encoding="utf-8", newline="\n")
    fake.chmod(0o755)
    (here / "says.json").write_text(says, encoding="utf-8")
    (here / "code").write_text(str(code), encoding="utf-8")
    env = {**_env(root, "no-such-codex"), "TT_CLAUDE": str(fake), "KNOWS": knows}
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
    says = '{"type":"result","is_error":true,"result":"You\'ve hit your session limit"}'
    result = _claude(root, says, 1)
    assert result.returncode == 4, result.stdout + result.stderr
    assert "claude unavailable (usage limit" in result.stdout
    assert (root / ".tientien/state/unavailable-claude").exists()
    assert not (root / ".tientien/state/unavailable-codex").exists()


def test_an_error_of_claude_is_no_review(tmp_path: Path) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    result = _claude(root, '{"type":"result","is_error":true,"result":"findings: 0"}')
    assert result.returncode == 3, result.stdout + result.stderr
    result = _claude(
        root, '{"type":"result","is_error":false,"result":"findings: 0'
    )  # cut off
    assert result.returncode == 3, result.stdout + result.stderr


def test_a_review_of_nothing_says_so(tmp_path: Path) -> None:
    """Committed work without --base: the reviewer read an empty diff."""
    root = _repo(tmp_path, BOTH, consent="[claude]")
    result = _claude(root, '{"type":"result","is_error":false,"result":"findings: 0"}')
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


def test_a_role_that_needs_a_shell_does_not_run_on_claude(tmp_path: Path) -> None:
    root = _repo(tmp_path, "roles:\n  lead: claude\n", consent="[claude]")
    result = _claude(root, "{}", role="skeptic")
    assert result.returncode == 2
    assert "runs on the host" in result.stderr


EDIT = "echo 'x = 2' >\"$dir/src/app.py\"; "
DONE = "echo 'result: done' >\"$answer\""


def test_a_writer_names_its_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    result = _run(root, EDIT + DONE, "--cwd", str(tree), role="builder")
    assert result.returncode == 2
    assert "--allow" in result.stderr
    no_base = _in(tree)[:-2]  # it was compared with itself, and called checked
    result = _run(root, EDIT + DONE, *no_base, role="builder")
    assert result.returncode == 2
    assert "--base" in result.stderr
    assert (tree / "src/app.py").read_text(encoding="utf-8") != "x = 2\n"


def test_a_writer_starts_at_the_base_of_its_card(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    old = _git(root, "rev-parse", "HEAD").strip()
    _git(root, "commit", "-q", "--allow-empty", "-m", "later")
    args = [*_in(_tree(root)), "--base", old]
    result = _run(root, EDIT + DONE, *args, role="builder")
    assert result.returncode == 2
    assert "is not at the base commit" in result.stderr


@pytest.mark.parametrize(
    ("does", "why"),
    [
        (EDIT + "echo 'result: blocked' >\"$answer\"", "says it is blocked"),
        (DONE, "changed nothing"),
    ],
)
def test_a_part_that_is_not_there_is_not_ok(
    tmp_path: Path, does: str, why: str
) -> None:
    """`result: blocked` was printed as ok, with the advice to commit."""
    root = _repo(tmp_path)
    result = _run(root, does, *_in(_tree(root)), role="builder")
    assert result.returncode == 3, result.stdout + result.stderr
    assert why in result.stdout
    assert "commit it there" not in result.stdout
    assert "tt-run: unchecked" in _receipt(root)


def test_a_writer_may_not_change_the_check(tmp_path: Path) -> None:
    """The check lies in its folder, not committed, inside its own scope."""
    root = _repo(tmp_path)
    tree = _tree(root)
    (tree / "src/test_part.py").write_text("assert False\n", encoding="utf-8")
    does = EDIT + 'echo pass >"$dir/src/test_part.py"; ' + DONE
    args = [*_in(tree), "--protect", "src/test_part.py"]
    result = _run(root, does, *args, role="builder")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "src/test_part.py: protected" in result.stdout


def test_the_receipt_of_a_writer_is_for_what_it_made(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "tt-run: valid" in _receipt(tree)
    (tree / "src/app.py").write_text("x = 3\n", encoding="utf-8")
    assert "tt-run: stale" in _receipt(tree)


def test_one_writer_at_a_time(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    other = tmp_path / "wt2"
    _git(root, "worktree", "add", "-q", str(other), "-b", "tt/c")
    slow = 'echo x >"$HERE/up"; while [ ! -f "$HERE/go" ]; do sleep 1; done; '
    fake = str(_fake(tmp_path, slow + EDIT + DONE))
    card = str(tmp_path / "card.md")
    with subprocess.Popen(
        _command(root, "builder", card, *_in(tree)),
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=_env(root, fake),
    ) as first:
        assert _wait_for(tmp_path / "up")
        (tmp_path / "2").mkdir()
        quick = str(_fake(tmp_path / "2", EDIT + DONE))
        second = _run(root, "", *_in(other), role="builder", codex=quick)
        (tmp_path / "go").write_text("", encoding="utf-8")
        said, _ = first.communicate(timeout=60)
    assert first.returncode == 0, said
    assert second.returncode == 2
    assert "another writer is at work" in second.stderr
    later = _run(root, EDIT + DONE, *_in(other), role="builder")
    assert later.returncode == 0, later.stdout + later.stderr


def test_a_writer_that_is_gone_blocks_no_one(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    mark = root / ".tientien/state/writer"
    mark.mkdir(parents=True)
    (mark / "pids").write_text("99999999\n", encoding="utf-8")
    result = _run(root, EDIT + DONE, *_in(_tree(root)), role="builder")
    assert result.returncode == 0, result.stdout + result.stderr
    assert not mark.exists()


BUILDS = "roles:\n  lead: codex\n  builder: [codex, claude-opus-5-6]\n"
BUILT = '{"type":"result","is_error":false,"result":"Changed.\\nresult: done"}'


def test_claude_builds_without_a_shell(tmp_path: Path) -> None:
    root = _repo(tmp_path, BUILDS, consent="[claude]")
    tree = _tree(root)
    (tree / "src/test_part.py").write_text("assert 41\n", encoding="utf-8")
    (tmp_path / "does.sh").write_text("echo 'x = 2' >src/app.py\n", encoding="utf-8")
    args = [*_in(tree), "--protect", "src/test_part.py"]
    result = _claude(root, BUILT, 0, *args, role="builder")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tree / "src/app.py").read_text(encoding="utf-8") == "x = 2\n"
    given = (tmp_path / "args.txt").read_text(encoding="utf-8").split("\n")
    assert given[given.index("--tools") + 1] == "Read,Grep,Glob,Edit,Write"
    assert given[given.index("--permission-mode") + 1] == "acceptEdits"
    assert {"--restricted", "--safe-mode", "--strict-mcp-config"} <= set(given)
    prompt = (tmp_path / "prompt.txt").read_text(encoding="utf-8")
    assert "+assert 41" in prompt
    assert "You have no shell" in prompt
    assert _git(root, "rev-parse", "HEAD").strip() in prompt


def test_claude_builds_only_behind_its_wall(tmp_path: Path) -> None:
    root = _repo(tmp_path, BUILDS, consent="[claude]")
    args = _in(_tree(root))
    result = _claude(root, BUILT, 0, *args, role="builder", knows="  --safe-mode")
    assert result.returncode == 4, result.stdout + result.stderr
    assert "no --restricted" in result.stdout
    assert not (tmp_path / "prompt.txt").exists()


def test_what_a_discarded_run_left_is_not_the_next_ones_work(tmp_path: Path) -> None:
    """The second snapshot took the bad change for the state at the start."""
    root = _repo(tmp_path)
    tree = _tree(root)
    bad = "echo 'x = 1' >\"$dir/tests/test_app.py\"; " + EDIT + DONE
    assert _run(root, bad, *_in(tree), role="builder").returncode == 1
    again = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert again.returncode == 2
    assert "touched what it may not; use a fresh worktree" in again.stderr


def test_a_foreign_change_in_the_folder_stops_the_start(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    (tree / "a b.txt").write_text("mine\n", encoding="utf-8")
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 2
    assert "a b.txt` is changed" in result.stderr
    # its own files may be changed: a second round starts from the first
    (tree / "a b.txt").unlink()
    (tree / "src/app.py").write_text("x = 5\n", encoding="utf-8")
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    "says",
    [
        "401 Unauthorized is expected.\\nresult: blocked",
        "Is not logged in.\\nresult: done",
    ],
)
def test_an_answer_about_logins_is_not_a_login_error(tmp_path: Path, says: str) -> None:
    root = _repo(tmp_path)
    does = f"printf '{says}\\n' >\"$answer\""
    result = _run(root, does, *_in(_tree(root)), role="builder")
    assert result.returncode == 3, result.stdout + result.stderr
    assert "is not to be merged" in result.stdout
    assert not (root / ".tientien/state/unavailable-codex").exists()


def test_a_writer_that_breaks_its_folder_leaves_a_receipt(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    does = EDIT + "echo 'gitdir: nowhere' >\"$dir/.git\"; " + DONE
    result = _run(root, does, *_in(_tree(root)), role="builder")
    assert result.returncode in (1, 3), result.stdout + result.stderr
    assert "tt-run: unchecked" in _receipt(root)


@pytest.mark.parametrize("loose", [False, True])
def test_of_two_writers_at_once_one_starts(
    tmp_path: Path, loose: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    if loose:
        monkeypatch.setenv("PATH", loose_mkdir(tmp_path / "bin"))
    root = _repo(tmp_path)
    mark = root / ".tientien/state/writer"
    mark.mkdir(parents=True)  # left by a crash, so both also try to clear it
    (mark / "pids").write_text("99999999\n", encoding="utf-8")
    fake = str(_fake(tmp_path, 'echo x >>"$HERE/started"; sleep 6; ' + EDIT + DONE))
    card = str(tmp_path / "card.md")
    trees = [tmp_path / "wt", tmp_path / "wt2"]
    _tree(root)
    _git(root, "worktree", "add", "-q", str(trees[1]), "-b", "tt/c")
    runs = [
        subprocess.Popen(
            _command(root, "builder", card, *_in(tree)),
            cwd=root,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=_env(root, fake),
        )
        for tree in trees
    ]
    assert sorted(run.wait(timeout=90) for run in runs) == [0, 2]
    assert (tmp_path / "started").read_text(encoding="utf-8").count("x") == 1


@pytest.mark.skipif(os.name == "nt", reason="links need a privilege on Windows")
def test_a_writer_gets_no_link_to_outside(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (tmp_path / "private").write_text("p\n", encoding="utf-8")
    (root / "out").symlink_to("../private")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "a link")
    result = _run(root, EDIT + DONE, *_in(_tree(root)), role="builder")
    assert result.returncode == 2
    assert "out`, a link to outside" in result.stderr


@pytest.mark.parametrize(
    ("args", "why"),
    [
        (["--protect", "tests/--allow-x.py"], "--allow"),  # the word in a name
        (["--allow", "src/*"], "--protect"),
        (["--allow", "src/*", "--protect", "tests/none.py"], "--protect"),
    ],
)
def test_a_writer_needs_scope_and_check(
    tmp_path: Path, args: list[str], why: str
) -> None:
    root = _repo(tmp_path)
    given = ["--cwd", str(_tree(root)), "--base", "HEAD", *args]
    result = _run(root, EDIT + DONE, *given, role="builder")
    assert result.returncode == 2, result.stdout + result.stderr
    assert why in result.stderr


def test_a_hidden_foreign_change_stops_the_start(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "other.txt").write_text("1\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "one more")
    tree = _tree(root)
    _git(tree, "update-index", "--assume-unchanged", "other.txt")
    (tree / "other.txt").write_text("2\n", encoding="utf-8")
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 2
    assert "other.txt` is changed" in result.stderr


def test_a_writer_gets_no_repository_inside_its_folder(tmp_path: Path) -> None:
    """What that one ignores, a scan of the outer one does not see."""
    root = _repo(tmp_path)
    tree = _tree(root)
    inner = tree / "src/inner"
    inner.mkdir()
    _git(inner, "init", "-q")
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 2
    assert "a repository of its own" in result.stderr


def test_without_a_receipt_nothing_is_ok(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / ".tientien/state").mkdir()
    (root / ".tientien/state/runs").write_text("a file\n", encoding="utf-8")
    result = _run(root, ANSWER)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "no receipt could be written" in result.stdout
    assert "tt-run: ok" not in result.stdout


@pytest.mark.parametrize(("minutes", "code"), [(0, 2), (5, 0)])
def test_a_mark_without_a_process_ends(tmp_path: Path, minutes: int, code: int) -> None:
    """A launcher killed right after it made the mark blocked every later one."""
    root = _repo(tmp_path)
    tree = _tree(root)
    then = time.time() - minutes * 60
    for name in ("writer", "writer.clear"):
        mark = root / ".tientien/state" / name
        mark.mkdir(parents=True)
        os.utime(mark, (then, then))
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == code, result.stdout + result.stderr


@pytest.mark.skipif(os.name == "nt", reason="no quote in a file name on Windows")
def test_a_name_with_a_quote_is_its_own_file(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    (tree / 'src/a "b".py').write_text("x = 1\n", encoding="utf-8")
    result = _run(root, EDIT + DONE, *_in(tree), role="builder")
    assert result.returncode == 0, result.stdout + result.stderr


BURST = "echo 'ERROR: Reconnecting... 2/5'; "
GONE = "echo 'ERROR: Reconnecting... waiting for network'; sleep 0.5; "
LOGGED = "echo '2026-12-31T04:43:07Z ERROR codex_api::endpoint: failed to connect'; "


def _receipt_text(root: Path) -> str:
    return max((root / ".tientien/state/runs").glob("*.receipt")).read_text("utf-8")


def test_a_lost_connection_costs_minutes_and_no_work(tmp_path: Path) -> None:
    """D55: it waited for the time limit, and Codex then rested for an hour."""
    root = _repo(tmp_path)
    tree = _tree(root)
    child = 'echo x >"$HERE/up"; (sleep 8; echo x >"$HERE/late") & '
    lost = EDIT + child + f"i=0; while [ $i -lt 99 ]; do i=$((i+1)); {GONE}{LOGGED}done"
    start = time.monotonic()
    first = _run(root, lost, *_in(tree), "--timeout", "40", role="builder")
    took = time.monotonic() - start
    assert first.returncode == 4, first.stdout + first.stderr
    assert "codex unavailable (connection lost)" in first.stdout
    assert "a later run may go on from them" in first.stdout
    assert took < 30
    assert (tree / "src/app.py").read_text(encoding="utf-8") == "x = 2\n"
    assert "status: unchecked" in _receipt_text(root)
    assert not (root / ".tientien/state/writer").exists()

    assert _run(root, DONE, *_in(tree), role="builder").returncode == 4  # not at once
    away = root / ".tientien/state/unavailable-codex"
    away.write_text(f"{int(time.time()) - 301} connection lost\n", encoding="utf-8")
    more = "echo 'x = 3' >>\"$dir/src/app.py\"; "
    again = _run(root, more + DONE, *_in(tree), role="builder")
    assert again.returncode == 0, again.stdout + again.stderr
    assert (tree / "src/app.py").read_text(encoding="utf-8") == "x = 2\nx = 3\n"
    time.sleep(max(0, (tmp_path / "up").stat().st_mtime + 10 - time.time()))
    assert not (tmp_path / "late").exists()


def test_a_limit_with_a_zero_in_front_is_a_number(tmp_path: Path) -> None:
    result = _run(_repo(tmp_path), "sleep 3; " + ANSWER, "--timeout", "0060")
    assert result.returncode == 0, result.stdout + result.stderr
    late = _run(_repo(tmp_path / "b"), "sleep 30", "--timeout", "08")
    assert "no answer within 8 s" in late.stdout


def test_out_of_quota_still_rests_for_an_hour(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    away = root / ".tientien/state/unavailable-codex"
    away.parent.mkdir(parents=True, exist_ok=True)
    away.write_text(f"{int(time.time()) - 301} usage limit\n", encoding="utf-8")
    assert _run(root, ANSWER).returncode == 4


@pytest.mark.parametrize(
    "does",
    [
        "echo 'exec'; sleep 4; echo 'succeeded'; ",  # a silent check
        f"echo 'exec'; {GONE}sleep 4; ",  # it read a file that says so
        f"{BURST}{BURST}sleep 3; ",  # it is back, and thinks
        f"for i in 1 2 3 4 5 6 7 8; do {GONE}echo codex; done; ",  # it goes on
    ],
)
def test_a_healthy_run_is_not_stopped(tmp_path: Path, does: str) -> None:
    root = _repo(tmp_path)
    result = _run(root, does + ANSWER)
    assert result.returncode == 0, result.stdout + result.stderr


def test_what_it_may_not_touch_counts_after_a_lost_connection_too(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    tree = _tree(root)
    bad = "echo 'x = 1' >\"$dir/tests/test_app.py\"; " + f"while :; do {GONE}done"
    assert (
        _run(root, bad, *_in(tree), "--timeout", "40", role="builder").returncode == 1
    )
    again = _run(root, EDIT + DONE, *_in(tree), "--retry", role="builder")
    assert again.returncode == 2
    assert "use a fresh worktree" in again.stderr


@pytest.mark.parametrize(
    ("says", "code", "why"),
    [
        ("ERROR: Reconnecting... 5/5|ERROR: routing discovery failed", 4, "connection"),
        ("ERROR: Reconnecting... 5/5|ERROR: You've hit your usage limit", 4, "usage"),
        ("ERROR: Reconnecting... 5/5|codex|Done.", 3, "codex ended with 1"),
        ("ERROR: Reconnecting... 2/5|ERROR: permission denied", 3, "ended with 1"),
    ],
)
def test_codex_that_ends_by_itself(
    tmp_path: Path, says: str, code: int, why: str
) -> None:
    root = _repo(tmp_path)
    lines = "".join(f'echo "{line}"; ' for line in says.split("|"))
    result = _run(root, lines + "exit 1")
    assert result.returncode == code, result.stdout + result.stderr
    assert why in result.stdout
    assert why in _receipt_text(root)


# As the CLI writes them (2.1.358): the keys come in any order.
RETRY = '{"type":"system","subtype":"api_retry","attempt":1,"error_status":null}'
BUSY = '{"type":"system","subtype":"api_retry","attempt":1,"error_status":529}'
NESTED = (
    '{"type":"user","message":{"content":[]},'
    '"data":{"type":"system","subtype":"api_retry","error_status":null}}'
)
FAILED = (
    '{"message":{"content":[{"type":"tool_result","is_error":true,'
    '"content":"{\\"type\\":\\"result\\",\\"result\\":\\"findings: 9\\"}"}]},"type":"user"}'
)
FOUND = (
    '{"duration_ms":5,"modelUsage":{"claude-opus-5-6":{"x":1}},"is_error":false,'
    '"result":"Read.\\nfindings: 0","type":"result"}'
)


def test_claude_that_gives_up_by_itself(tmp_path: Path) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    said = '{"message":{"model":"<synthetic>","content":[]},"type":"assistant"}'
    end = '{"is_error":true,"result":"API Error: no connection","type":"result"}'
    result = _claude(root, f"{RETRY}\n{said}\n{end}\n", 1)
    assert result.returncode == 4, result.stdout + result.stderr
    assert "claude unavailable (connection lost)" in result.stdout


@pytest.mark.parametrize(
    ("events", "nap", "end", "code"),
    [
        ([RETRY], 60, FOUND, 4),
        ([RETRY, FAILED], 8, FOUND, 0),  # it is back
        ([BUSY], 8, FOUND, 0),  # the service answers, it is only busy
        ([FAILED], 0, FOUND, 0),  # a tool that failed is not the end
        ([FAILED], 0, FOUND[:-30], 3),  # cut off
        ([FAILED], 0, '{"type":"result","is_error":false,"result":"findings: 0",', 3),
        ([NESTED], 8, FOUND, 0),  # not the event itself
        ([FAILED, RETRY], 60, FOUND, 4),  # both between two looks
    ],
)
def test_claude_says_when_the_connection_is_gone(
    tmp_path: Path, events: list[str], nap: int, end: str, code: int
) -> None:
    root = _repo(tmp_path, BOTH, consent="[claude]")
    (tmp_path / "events").write_text("\n".join(events) + "\n", encoding="utf-8")
    does = f'cat "$HERE/events"; sleep {nap}\n'
    (tmp_path / "does.sh").write_text(does, encoding="utf-8")
    result = _claude(root, end + "\n")
    assert result.returncode == code, result.stdout + result.stderr
    assert ("claude unavailable (connection lost)" in result.stdout) == (code == 4)
    if code == 0:
        assert "model: claude-opus-5-6\n" in _receipt_text(root)
    args = (tmp_path / "args.txt").read_text(encoding="utf-8").split("\n")
    assert args[args.index("--output-format") + 1] == "stream-json"
    assert "--verbose" in args
