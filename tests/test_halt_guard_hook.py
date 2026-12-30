"""The halt-guard hook asks the user before HALT commands (SPEC P5, R28).

Each asked case has a silent twin, so the rule proves both what it stops
and what it lets through (plan `halt-guard.md` FR-001 to FR-003)."""

import json
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import copy_repo

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py


def _project(tmp: Path, profile: str = "done: x\n") -> Path:
    (tmp / ".tientien").mkdir(exist_ok=True)
    (tmp / ".tientien" / "profile.yaml").write_text(profile, "utf-8")
    return tmp


def _personal_off(root: Path) -> None:
    """The one switch that works (SPEC R26); git must not track the file."""
    personal = root / ".tientien" / "profile.local.yaml"
    personal.write_text("hooks: {halt_guard: off}\n", "utf-8")


def _event(root: Path, command: str, tool: str = "Bash") -> dict[str, object]:
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": {"command": command, "description": "x"},
        "cwd": str(root),
    }


def _guard(run_hook: RunHook, root: Path, command: str, tool: str = "Bash") -> str:
    return run_hook("halt-guard", _event(root, command, tool))


def _asked(out: str) -> str:
    """The HALT kind named in an `ask` answer; fails on anything else."""
    spec = json.loads(out)["hookSpecificOutput"]
    assert spec["hookEventName"] == "PreToolUse"
    assert spec["permissionDecision"] == "ask"
    reason: str = spec["permissionDecisionReason"]
    assert reason.endswith("]") and " [HALT: " in reason
    return reason.rsplit(" [HALT: ", 1)[1][:-1]


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("git push", "push"),
        ("git push -u origin feat/x", "push"),
        ("git push --force-with-lease", "push"),
        ("git -C ../other push origin x", "push"),
        ("git --no-pager -c core.x=1 push", "push"),
        ("git add . && git commit -m wip && git push", "push"),
        ("cd repo; git push", "push"),
        ("git status || git push", "push"),
        ("sh -c 'git push'", "push"),
        ("X=1 git push", "push"),
        ("echo $(git push 2>&1)", "push"),
        ("gh pr create --base main --title t", "pr create"),
        ("gh pr merge 6 --squash", "pr merge"),
        ("gh release create v1.0.0", "release create"),
        ("git tag v1.0.0", "tag"),
        ("git tag -a v1 -m release", "tag"),
        ("git tag -d v1", "tag"),
        ("git status\ngit push", "push"),
        ('bash -lc "git push origin x"', "push"),
        ('bash -c "git status\ngit push"', "push"),
        ("sh -c 'cd x\ngit push'", "push"),
        ('eval "ls\ngit push"', "push"),
        ("pwsh -Command 'git push'", "push"),
        ('eval "git push"', "push"),
        ("echo `git push`", "push"),
        ('echo "$(git push)"', "push"),
        ("cat <<'EOF' > notes.txt\nhello\nEOF\ngit push", "push"),
    ],
)
def test_halt_commands_are_asked(
    tmp_path: Path, run_hook: RunHook, command: str, kind: str
) -> None:
    assert _asked(_guard(run_hook, _project(tmp_path), command)) == kind


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        'git commit -m "push the fix"',
        "git log --oneline origin/main..HEAD",
        "git push-helper",  # another word, not the push subcommand
        "git fetch && git pull",
        "git stash push -m x",  # `push` is stash's argument, not git's command
        "gh pr view 6",
        "gh pr checks 6",
        "gh pr list",
        "git tag",
        "git tag -l",
        "git tag --list 'v*'",
        "git tag -n --sort=-v:refname",
        "ls ghost/git",
        # quoted text and heredoc bodies are arguments, not commands
        'git commit -m "fix: git push no longer asks twice"',
        'echo "next: git push and gh pr create"',
        "git commit -q -F - <<'EOF'\nfeat: guard git push\n\n- gh pr merge too\nEOF",
        "python - <<'EOF'\nimport subprocess\nprint('git push')\nEOF",
        "grep -n 'git push' docs/x.md",
    ],
)
def test_other_commands_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _guard(run_hook, _project(tmp_path), command) == ""


def test_powershell_tool_is_guarded_too(tmp_path: Path, run_hook: RunHook) -> None:
    out = _guard(run_hook, _project(tmp_path), "git push; Get-Date", "PowerShell")
    assert _asked(out) == "push"


def _reason(out: str) -> str:
    return str(json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"])


def test_reason_is_plain_english_by_default(tmp_path: Path, run_hook: RunHook) -> None:
    reason = _reason(_guard(run_hook, _project(tmp_path), "git push"))
    assert reason.startswith("Push to the remote: others will see it")
    assert "Approve only if you asked for this." in reason


def test_reason_follows_the_chat_language(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "done: x\nlanguage:\n  chat: vi\n  files: en\n")
    reason = _reason(_guard(run_hook, root, "gh pr create --title t"))
    assert reason.startswith("Mở pull request: người khác sẽ thấy")
    assert reason.endswith("[HALT: pr create]")


def test_asks_in_a_folder_that_is_no_git_repo(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """SPEC R26 since 2026-12-28 (D21): the command may enter a repo."""
    for command in ("git push", "cd repo && git push", "git -C repo push"):
        assert _asked(_guard(run_hook, tmp_path, command)) == "push"
    assert _asked(_guard(run_hook, tmp_path, "gh pr create -R a/b")) == "pr create"
    assert _guard(run_hook, tmp_path, "git status") == ""
    assert not (tmp_path / ".tientien").exists()


def test_asks_in_a_git_repo_without_a_profile(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """SPEC R26 (onboarding-v2 Q1 (a-prime)): a small task may run before init,
    so the guard must not wait for the profile. It writes nothing there:
    a `.tientien/` folder would switch the other hooks on."""
    _git(tmp_path, "init", "-q", "-b", "main")
    assert _asked(_guard(run_hook, tmp_path, "git push -u origin feat/x")) == "push"
    assert _asked(_guard(run_hook, tmp_path, "gh pr create --title t")) == "pr create"
    assert _guard(run_hook, tmp_path, "git status") == ""
    assert not (tmp_path / ".tientien").exists()


def test_the_shared_profile_cannot_switch_it_off(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """SPEC R26 since 2026-12-28; the personal file can (test_personal_profile)."""
    root = _project(tmp_path, "done: x\nhooks:\n  halt_guard: off\n")
    assert _asked(_guard(run_hook, root, "git push")) == "push"


def test_other_hooks_off_leave_it_on(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    _git(root, "init", "-q")
    personal = root / ".tientien" / "profile.local.yaml"
    personal.write_text("hooks:\n  context_budget: off\n", "utf-8")
    assert _asked(_guard(run_hook, root, "git push")) == "push"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def _repo(tmp: Path, branch: str) -> Path:
    """A repo whose default branch is `trunk` (read from origin/HEAD, so a
    guessed name like main would fail) with `branch` checked out."""

    def build(root: Path) -> None:
        _git(root, "init", "-q", "-b", "trunk")
        who = ("-c", "user.name=t", "-c", "user.email=t@t")
        _git(root, *who, "commit", "-q", "--allow-empty", "-m", "init")
        _git(root, "update-ref", "refs/remotes/origin/trunk", "HEAD")
        head = "refs/remotes/origin/HEAD"
        _git(root, "symbolic-ref", head, "refs/remotes/origin/trunk")
        if branch != "trunk":
            _git(root, "switch", "-q", "-c", branch)

    root = _project(tmp)
    copy_repo(f"guard {branch}", root, build)
    return root


def test_merge_on_the_default_branch_is_asked(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _repo(tmp_path, "trunk")
    assert _asked(_guard(run_hook, root, "git merge feat/x")) == "merge into trunk"


def test_merge_on_a_feature_branch_is_silent(tmp_path: Path, run_hook: RunHook) -> None:
    root = _repo(tmp_path, "feat/x")
    assert _guard(run_hook, root, "git merge trunk") == ""


@pytest.mark.parametrize("branch", ["main", "feat/x", 'a"b'])
def test_merge_without_a_known_default_is_asked(
    tmp_path: Path, run_hook: RunHook, branch: str
) -> None:
    """D36: no origin/HEAD and no `default_branch`. No name is assumed, so any
    branch may be the default one; the question says so and how to end it."""
    root = _project(tmp_path)
    _git(root, "init", "-q")
    head = root / ".git" / "HEAD"  # Windows refuses to create a file named a"b
    head.write_text(f"ref: refs/heads/{branch}\n", "utf-8")
    out = _guard(run_hook, root, "git merge topic")
    assert _asked(out) == f"merge into {branch.replace(chr(34), '')}"
    assert "`default_branch`" in _reason(out)
    # A name from the command goes into the JSON answer as well.
    out = _guard(run_hook, root, "git switch -c 'a\\q' && git merge topic")
    assert _asked(out) == "merge into aq"
    # Outside a repo there is nothing to merge into.
    (tmp_path / "plain").mkdir()
    event = _event(tmp_path / "plain", "git merge topic")
    head.unlink()
    assert run_hook("halt-guard", event) == ""


@pytest.mark.parametrize("command", ["git push", "git merge feat/x"])
def test_a_missing_temporary_folder_does_not_silence_the_guard(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    """D43: the hook sent its errors to a file there and ended when it could
    not, so the command ran without a question."""
    root = _repo(tmp_path, "trunk")
    (root / ".tientien" / "state").mkdir()
    out = run_hook("halt-guard", _event(root, command), TMPDIR="/no/such/folder")
    assert _asked(out) in ("push", "merge into trunk")


# AF3: ordinary shapes of the listed commands. Each shape hides the command
# behind a shell keyword, a wrapper with its options, a comment or a line join.
@pytest.mark.parametrize(
    "command",
    [
        "if true; then git push; fi",
        "if git push; then echo ok; fi",
        "if a; then b; elif git push; then c; else git push; fi",
        "for r in a b; do git push $r; done",
        "while git push; do sleep 1; done",
        "until git push\ndo sleep 1\ndone",
        "timeout 60 git push",
        "timeout -k 5 -s KILL 60s git push",
        "timeout --signal=KILL --kill-after 5 60 git push",
        "nice -n 5 git push",
        "time -p git push",
        "stdbuf -oL git push",
        "setsid git push",
        "sudo -E git push",
        "sudo -nu me git push",
        "env -i -u FOO A=1 git push",
        "builtin command -p git push",
        "nohup git push",
        "doas -u me git push",
        "caffeinate -t 5 git push",
        "ionice -c 3 git push",
        "exec git push",
        "winpty git push",
        "! git push",
        "timeout 60 env A=1 nice git push",
        "timeout 60 sh -c 'git push'",
        "echo origin | xargs git push",
        "xargs -0 -n 1 -P4 -I {} git push {}",
        "git --git-dir .git --work-tree . push",
        "git --namespace x --config-env a=b push",
        "git \\\n  push origin x",
        "git pu\\\nsh",
        'git "pu\\\nsh"',
        "# don't forget\ngit push",
        "git status # it's fine\ngit push",
        "ls;# it's\ngit push",
        "echo ${#list}; git push",  # `#` inside a word starts no comment
        "echo a#b $#; git push",
        "echo ''#'x'; git push",
        "cat <<EOF # it's a note\nbody\nEOF\ngit push",
    ],
)
def test_ordinary_shapes_are_asked(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _asked(_guard(run_hook, _project(tmp_path), command)) == "push"


@pytest.mark.parametrize(
    "command",
    [
        "timeout 60 git status",
        "timeout push git status",
        "for push in a; do git add $push; done",
        "if grep -q 'git push' f; then echo git push; fi",
        "xargs grep 'git push'",
        "xargs -I push git add push",
        "sudo -u push ls",
        "env -u git push",  # runs `push`, not git
        "command -v git push",
        "git --git-dir push status",
        "git --namespace push log",
        "ls # git push",
        "# git push",
        "git status # then: git push; gh pr create",
        "echo then git push",
        "echo do \\\n git push",
        'git commit -m "it\'s # git push"',
        "git commit -m 'one\n# git push\ntwo'",
        "git commit -q -F - <<'EOF'\nif true; then git push; fi\n# it's\nEOF",
        "timeout",
        "env",
        "sudo -u",
        "git --git-dir",
    ],
)
def test_ordinary_shapes_of_other_commands_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _guard(run_hook, _project(tmp_path), command) == ""


def test_powershell_line_join(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path)
    assert _asked(_guard(run_hook, root, "git `\n  push", "PowerShell")) == "push"
    assert _guard(run_hook, root, "echo git `\n  push", "PowerShell") == ""


GUARDED = {
    "git push": "push",
    "git tag v1": "tag",
    "gh pr create": "pr create",
    "gh pr merge 6": "pr merge",
    "gh release create v1": "release create",
}


@pytest.mark.parametrize("split", ['""', "''", "\\", "\\\n", "\r"])
@pytest.mark.parametrize("command", GUARDED)
def test_the_early_exit_reads_through_quotes_and_joins(
    tmp_path: Path, run_hook: RunHook, command: str, split: str
) -> None:
    """The guard leaves early when no guarded word is in the event. A word
    split by quotes, a backslash or a line join is still that word."""
    root = _project(tmp_path)
    words = command.split(" ")
    for at, word in enumerate(words):
        if word.isalpha():
            cut = [*words[:at], word[:1] + split + word[1:], *words[at + 1 :]]
            got = _guard(run_hook, root, " ".join(cut))
            assert _asked(got) == GUARDED[command], cut


def test_the_early_exit_covers_a_split_merge(tmp_path: Path, run_hook: RunHook) -> None:
    root = _repo(tmp_path, "trunk")
    for command in ('git me""rge x', "git m\\erge x", "git mer\\\nge x"):
        assert _asked(_guard(run_hook, root, command)) == "merge into trunk"


@pytest.mark.parametrize("stdin", ["", "not json", '{"tool_input": 5}'])
def test_bad_input_never_blocks(
    tmp_path: Path,
    run_hook_raw: Callable[..., subprocess.CompletedProcess[str]],
    stdin: str,
) -> None:
    result = run_hook_raw("halt-guard", stdin, _project(tmp_path))
    assert result.returncode == 0
    assert result.stdout == ""


ASKS = Path(".tientien") / "state" / "halt-asks.log"


def test_each_ask_appends_one_line(tmp_path: Path, run_hook: RunHook) -> None:
    """Q-E of the roadmap counts real asks: one line per ask, kind and
    branch, never the command (it may hold a token in a remote URL)."""
    root = _repo(tmp_path, "feat/x")
    _asked(_guard(run_hook, root, "git push https://user:secret@host/r feat/x"))
    _asked(_guard(run_hook, root, "gh pr create --title t"))
    lines = (root / ASKS).read_text("utf-8").splitlines()
    assert len(lines) == 2
    stamp, kind, branch = lines[0].split(" | ")
    assert stamp.endswith("Z") and "T" in stamp
    assert (kind, branch) == ("push", "feat/x")
    assert lines[1].split(" | ")[1:] == ["pr create", "feat/x"]
    assert "secret" not in (root / ASKS).read_text("utf-8")


def test_no_line_when_nothing_is_asked(tmp_path: Path, run_hook: RunHook) -> None:
    root = _repo(tmp_path, "feat/x")
    assert _guard(run_hook, root, "git status") == ""
    assert _guard(run_hook, root, "git merge trunk") == ""  # feature branch
    assert not (root / ASKS).exists()


# AF4: the branch is read where the command runs, not where the session began.
@pytest.mark.parametrize(
    ("branch", "command", "asked"),
    [
        ("feat/x", "git checkout trunk && git merge feat/x", True),
        ("feat/x", "git switch trunk; git merge feat/x", True),
        ("feat/x", "git checkout -q trunk\ngit pull\ngit merge feat/x", True),
        ("feat/x", "sh -c 'git checkout trunk && git merge feat/x'", True),
        ("feat/x", "(git checkout trunk); git merge feat/x", True),
        ("feat/x", "git checkout -B trunk feat/x && git merge a", True),
        ("feat/x", "git switch -C trunk && git merge a", True),
        ("feat/x", "git checkout trunk && git checkout - && git merge trunk", False),
        ("feat/x", "git switch trunk; git switch feat/x; git merge trunk", False),
        ("feat/x", "git merge trunk && git checkout trunk", False),
        ("trunk", "git checkout feat/x && git merge trunk", False),
        ("trunk", "git switch -c new && git merge feat/x", False),
        ("trunk", "git checkout -b new trunk && git merge feat/x", False),
        ("trunk", "git checkout - && git merge trunk", False),
        # not a switch: files, or a name git does not know as a branch
        ("trunk", "git checkout . && git merge feat/x", True),
        ("trunk", "git checkout -- a.txt && git merge feat/x", True),
        ("trunk", "git checkout feat/x a.txt && git merge feat/x", True),
        ("trunk", "git checkout nope; git merge feat/x", True),
    ],
)
def test_merge_follows_a_switch_in_the_same_command(
    tmp_path: Path, run_hook: RunHook, branch: str, command: str, asked: bool
) -> None:
    root = _repo(tmp_path, "feat/x")
    if branch == "trunk":
        _git(root, "switch", "-q", "trunk")
    out = _guard(run_hook, root, command)
    assert (out != "") is asked, out
    if asked:
        assert _asked(out) == "merge into trunk"


def test_a_folder_named_like_a_branch_prefix_is_not_a_branch(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """`git checkout docs` restores a folder though a branch `docs/x` exists."""
    root = _repo(tmp_path, "trunk")
    _git(root, "branch", "docs/x")
    _git(root, "update-ref", "refs/remotes/origin/src/y", "HEAD")
    for folder in ("docs", "src"):
        out = _guard(run_hook, root, f"git checkout {folder} && git merge docs/x")
        assert _asked(out) == "merge into trunk"
    # a branch only the remote has is one: git creates it locally
    assert _guard(run_hook, root, "git checkout src/y && git merge docs/x") == ""


def test_a_switch_back_with_no_earlier_branch_moves_nothing(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _repo(tmp_path, "trunk")
    out = _guard(run_hook, root, "git switch -; git merge feat/x")
    assert _asked(out) == "merge into trunk"


def _worktree(tmp: Path) -> tuple[Path, Path]:
    """The repo on `trunk`, and a worktree of it on `feat/x`."""
    (tmp / "repo").mkdir()
    root = _repo(tmp / "repo", "trunk")
    _git(root, "worktree", "add", "-q", str(tmp / "my wt"), "-b", "feat/x")
    return root, tmp / "my wt"


def test_merge_reads_the_branch_of_the_events_folder(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root, tree = _worktree(tmp_path)

    def ask(project: Path, cwd: Path, command: str) -> str:
        event = _event(cwd, command)
        return run_hook("halt-guard", event, CLAUDE_PROJECT_DIR=str(project))

    assert ask(root, tree, "git merge trunk") == ""
    assert _asked(ask(tree, root, "git merge feat/x")) == "merge into trunk"
    assert _asked(ask(root, root, "git merge feat/x")) == "merge into trunk"


@pytest.mark.parametrize(
    ("start", "command", "asked"),
    [
        ("tree", "cd ../repo && git merge feat/x", True),
        ("tree", "git -C ../repo merge feat/x", True),
        ("tree", "pushd ../repo; git merge feat/x; popd", True),
        ("tree", "cd ../repo && cd - && git merge trunk", False),
        ("tree", "(cd ../repo && git status); git merge trunk", False),
        ("tree", "echo $(cd ../repo; pwd); git merge trunk", False),
        ("repo", "cd '../my wt' && git merge trunk", False),
        ("repo", 'git -C "../my wt" merge trunk', False),
        ("repo", "(cd '../my wt'); git merge feat/x", True),
        ("repo", "cd $SOMEWHERE && git merge feat/x", True),  # unknown folder
        ("repo", "git -C '../my wt' switch -c y; git merge feat/x", True),
    ],
)
def test_merge_follows_the_folder_in_the_command(
    tmp_path: Path, run_hook: RunHook, start: str, command: str, asked: bool
) -> None:
    root, tree = _worktree(tmp_path)
    out = _guard(run_hook, root if start == "repo" else tree, command)
    assert (out != "") is asked, out


@pytest.mark.parametrize("env", [True, False], ids=["project-dir", "cwd-only"])
def test_the_profile_is_found_from_a_subfolder(
    tmp_path: Path, run_hook: RunHook, env: bool
) -> None:
    root = _repo(tmp_path, "feat/x")
    sub = root / "src" / "deep"
    sub.mkdir(parents=True)
    extra = {"CLAUDE_PROJECT_DIR": str(sub)} if env else {}
    _project(root, "done: x\nlanguage: {chat: vi}\n")
    out = run_hook("halt-guard", _event(sub, "git push"), **extra)
    assert _reason(out).startswith("Đẩy code")
    assert (root / ASKS).exists()  # logged beside the profile
    assert not (sub / ".tientien").exists()
    _personal_off(root)
    assert run_hook("halt-guard", _event(sub, "git push"), **extra) == ""


def test_the_search_for_a_profile_stops_at_the_repo(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """A repo inside another project's folder is not run by its profile."""
    _personal_off(_project(tmp_path))
    _git(tmp_path, "init", "-q")
    assert _guard(run_hook, tmp_path, "git push") == ""
    inner = tmp_path / "inner"
    inner.mkdir()
    _git(inner, "init", "-q")
    assert _asked(_guard(run_hook, inner, "git push")) == "push"


def test_another_repos_profile_does_not_switch_the_guard_off(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """The session's project decides; a cloned repo the agent enters does not."""
    for name in ("mine", "cloned"):
        (tmp_path / name).mkdir()
        _project(tmp_path / name)
        _git(tmp_path / name, "init", "-q")
    _personal_off(tmp_path / "cloned")
    event = _event(tmp_path / "cloned", "git push")
    out = run_hook("halt-guard", event, CLAUDE_PROJECT_DIR=str(tmp_path / "mine"))
    assert _asked(out) == "push"


def test_a_project_without_a_profile_is_not_run_by_a_cloned_repos(
    tmp_path: Path, run_hook: RunHook
) -> None:
    for name in ("mine", "cloned"):
        (tmp_path / name).mkdir()
        _git(tmp_path / name, "init", "-q")
    _personal_off(_project(tmp_path / "cloned"))
    event = _event(tmp_path / "cloned", "git push")
    out = run_hook("halt-guard", event, CLAUDE_PROJECT_DIR=str(tmp_path / "mine"))
    assert _asked(out) == "push"


def test_default_branch_comes_from_the_profile_without_origin_head(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _project(tmp_path, "done: x\ndefault_branch: main # no remote yet\n")
    _git(root, "init", "-q", "-b", "main")
    assert _asked(_guard(run_hook, root, "git merge feat/x")) == "merge into main"
    _git(root, "symbolic-ref", "HEAD", "refs/heads/feat/x")
    assert _guard(run_hook, root, "git merge main") == ""


def test_origin_head_wins_over_the_profile(tmp_path: Path, run_hook: RunHook) -> None:
    root = _repo(tmp_path, "feat/x")
    _project(root, "done: x\ndefault_branch: feat/x\n")
    assert _guard(run_hook, root, "git merge trunk") == ""


# The review after PR #27: shapes agents write that the guard did not see.
@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("git commit -m @'\nfix: don't crash\n'@\ngit push", "push"),
        ('git commit -m @"\nfix: the 6" case\n"@\ngit push', "push"),
        ('$x = @"\n$(git push)\n"@', "push"),
        ('Write-Host "done`n"; git push', "push"),
        ('git commit -m "rename `"foo`""; git push', "push"),
        ("$out = git push 2>&1", "push"),
        ("[string]$out = git push", "push"),
        ("$url=gh pr create --fill", "pr create"),
        ("$script:url = gh pr create --fill", "pr create"),
        ('& "C:\\Program Files\\Git\\cmd\\git.exe" push', "push"),
        ("C:\\Git\\cmd\\GIT.EXE push", "push"),
        ("cd .\\sub\\; git push", "push"),
        ('cd "D:\\a b\\"; git push', "push"),
        ('git -C "D:\\repo\\" push', "push"),
        ("<# it's time #>\ngit push", "push"),
        ("cmd /c git push", "push"),
        ('cmd /c "git push"', "push"),
        ("pwsh -NoProfile -Command git push", "push"),
        ("powershell -NoProfile -com 'git push'", "push"),
        ("pwsh -cwa 'git push'", "push"),
        ("git commit -m \"$(@'\nit's\n'@)\"; git push", "push"),
        ('bash -c "git status \\\\\n; git push"', "push"),
        ("git add .; if ($?) { git push }", "push"),
    ],
)
def test_powershell_shapes_are_asked(
    tmp_path: Path, run_hook: RunHook, command: str, kind: str
) -> None:
    root = _project(tmp_path)
    assert _asked(_guard(run_hook, root, command, "PowerShell")) == kind


@pytest.mark.parametrize(
    "command",
    [
        "git commit -m @'\ndon't\ngit push\n'@",
        'git commit -m @"\nthe 6" case\ngit push\n"@',
        'Write-Host "a`"; git push"',
        "<# it's\ngit push #>\ngit status",
        "$out = 'git push'",
        "$push = git status",
        'cd "D:\\a b\\"; git status; echo push',
        "cmd /c echo git push",
        "git log 2>&1 | Select-String 'git push'",
    ],
)
def test_other_powershell_shapes_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _guard(run_hook, _project(tmp_path), command, "PowerShell") == ""


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ('"C:\\Program Files\\Git\\cmd\\git.exe" push', "push"),
        ("(( x = 1 << 2 ))\ngit push", "push"),
        ("for ((i = 1; i < 1 << 3; i++)); do git push; done", "push"),
        ('grep -q x <<< "$v"\ngit push', "push"),
        ("git commit -m $'it\\'s done' && git push", "push"),
        ('x=$(echo ")" ); git push', "push"),
        ('x=$(echo "it\'s $(date) ("); git push', "push"),
        (
            "git commit -m \"$(cat <<'EOF'\nfix: sad path :(\nEOF\n)\" && git push",
            "push",
        ),
        (
            "git commit -m \"$(cat <<'EOF'\na) the 6\" case, don't\nEOF\n)\" && git push",
            "push",
        ),
        ("cat <<A <<'B'\none\nA\ntwo\nB\ngit push", "push"),
        ("x=$(date # don't\n); git push", "push"),
        ("git push>log", "push"),
        (">log git push", "push"),
        ("2>/dev/null git push", "push"),
        ('echo "a>"& git push', "push"),
        ("bash -c '>log.txt git status; git push'", "push"),
        ("((cat <<EOF\nit's\nEOF\n) ); git push", "push"),
        ("cmd //c git push", "push"),
        ("gh pr new --fill", "pr create"),
        ("gh release new v1", "release create"),
        ("git tag v1 > /dev/null", "tag"),
    ],
)
def test_more_bash_shapes_are_asked(
    tmp_path: Path, run_hook: RunHook, command: str, kind: str
) -> None:
    assert _asked(_guard(run_hook, _project(tmp_path), command)) == kind


@pytest.mark.parametrize(
    "command",
    [
        "git tag 2>/dev/null",
        "git tag 2>&1 | head",
        "git tag > tags.txt",
        "git log > push",
        "echo git>push",
        "git commit -m \"$(cat <<'EOF'\n:( git push\nit's; git push\nEOF\n)\"",
        "echo $'it\\'s; git push'",
        "cat <<< 'x; git push'",
        "gh pr view --web # new",
    ],
)
def test_more_bash_shapes_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _guard(run_hook, _project(tmp_path), command) == ""


@pytest.mark.parametrize(
    ("branch", "command", "asked"),
    [
        ("feat/x", "git checkout trunk > /dev/null && git merge feat/x", True),
        ("feat/x", "git checkout trunk 2>&1 > /dev/null && git merge feat/x", True),
        ("feat/x", "git switch trunk 2> /dev/null; git merge feat/x", True),
        ("feat/x", "git switch --detach trunk && git merge feat/x", False),
        ("feat/x", "git checkout trunk && git switch -d trunk; git merge a", False),
        ("trunk", "git checkout --detach && git merge feat/x", False),
        ("trunk", "git checkout feat/x > /dev/null && git merge trunk", False),
        ("trunk", "git checkout -qb new && git merge feat/x", False),
        ("trunk", "git checkout -bnew && git merge feat/x", False),
        ("trunk", "git checkout -t origin/only && git merge feat/x", False),
        ("trunk", "git switch --track origin/only && git merge feat/x", False),
    ],
)
def test_a_switch_with_redirects_or_options_is_followed(
    tmp_path: Path, run_hook: RunHook, branch: str, command: str, asked: bool
) -> None:
    root = _repo(tmp_path, "feat/x")
    if branch == "trunk":
        _git(root, "switch", "-q", "trunk")
    _git(root, "update-ref", "refs/remotes/origin/only", "HEAD")
    out = _guard(run_hook, root, command)
    assert (_asked(out) if out else "") == ("merge into trunk" if asked else "")


def test_powershell_paths_lead_to_the_worktree(
    tmp_path: Path, run_hook: RunHook
) -> None:
    main, work = _worktree(tmp_path)
    for command in (
        "git -C ..\\repo merge feat/x",
        "cd ..\\repo; git merge feat/x",
        'cd "..\\repo\\"; git merge feat/x',
        "Push-Location ..\\repo; git merge feat/x",
        "Set-Location ..\\repo; git merge feat/x",
        "chdir ..\\repo; git merge feat/x",
        f'cd "{main}"; git merge feat/x',
        f'git -C "{main}" merge feat/x',
        "sl ..\\repo; git merge feat/x",
    ):
        out = _guard(run_hook, work, command, "PowerShell")
        assert out and _asked(out) == "merge into trunk", command
    back = f"Push-Location ..\\{work.name}; Pop-Location; git merge feat/x"
    assert _asked(_guard(run_hook, main, back, "PowerShell")) == "merge into trunk"


def test_a_switch_survives_a_visit_to_another_repo(
    tmp_path: Path, run_hook: RunHook
) -> None:
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
        _repo(tmp_path / name, "feat/x")
    command = "git checkout trunk && git -C ../b merge y; git merge feat/x"
    out = _guard(run_hook, tmp_path / "a", command)
    assert out and _asked(out) == "merge into trunk"


def test_a_long_command_is_read_in_time(tmp_path: Path, run_hook: RunHook) -> None:
    """hooks.json gives the hook 10 s; past that no answer can be counted on.
    150 KB took over 20 s when every character copied the rest."""
    root = _project(tmp_path)
    body = "một dòng chữ khá dài, don't\n" * 4500
    start = time.monotonic()
    out = _guard(run_hook, root, f"cat > f <<'EOF'\n{body}EOF\ngit push")
    assert _asked(out) == "push"
    assert time.monotonic() - start < 8


def test_powershell_join_inside_a_word(tmp_path: Path, run_hook: RunHook) -> None:
    out = _guard(run_hook, _project(tmp_path), "git pu`\nsh", "PowerShell")
    assert out and _asked(out) == "push"


def test_absolute_and_home_folders_are_followed(
    tmp_path: Path, run_hook: RunHook
) -> None:
    main, work = _worktree(tmp_path)
    home = tmp_path.as_posix()
    for folder in (f'"{main.as_posix()}"', "~/repo"):
        for command in (f"cd {folder} && git merge a", f"git -C {folder} merge a"):
            out = run_hook("halt-guard", _event(work, command), HOME=home)
            assert out and _asked(out) == "merge into trunk", command


def test_either_folder_in_a_repo_is_enough_without_a_profile(
    tmp_path: Path, run_hook: RunHook
) -> None:
    repo, plain = tmp_path / "repo", tmp_path / "plain"
    repo.mkdir()
    plain.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    for project, cwd in ((plain, repo), (repo, plain)):
        event = _event(cwd, "git push")
        out = run_hook("halt-guard", event, CLAUDE_PROJECT_DIR=str(project))
        assert out and _asked(out) == "push"
