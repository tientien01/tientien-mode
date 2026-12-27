"""The halt-guard hook asks the user before HALT commands (SPEC P5, R28).

Each asked case has a silent twin, so the rule proves both what it stops
and what it lets through (plan `halt-guard.md` FR-001 to FR-003)."""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py


def _project(tmp: Path, profile: str = "done: x\n") -> Path:
    (tmp / ".tientien").mkdir(exist_ok=True)
    (tmp / ".tientien" / "profile.yaml").write_text(profile, "utf-8")
    return tmp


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


def test_silent_outside_a_git_repo(tmp_path: Path, run_hook: RunHook) -> None:
    assert _guard(run_hook, tmp_path, "git push") == ""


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


def test_silent_when_switched_off(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "done: x\nhooks:\n  halt_guard: off\n")
    assert _guard(run_hook, root, "git push") == ""


def test_other_hooks_off_leave_it_on(tmp_path: Path, run_hook: RunHook) -> None:
    root = _project(tmp_path, "done: x\nhooks:\n  context_budget: off\n")
    assert _asked(_guard(run_hook, root, "git push")) == "push"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def _repo(tmp: Path, branch: str) -> Path:
    """A repo whose default branch is `trunk` (read from origin/HEAD, so a
    guessed name like main would fail) with `branch` checked out."""
    root = _project(tmp)
    _git(root, "init", "-q", "-b", "trunk")
    _git(
        root,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "init",
    )
    _git(root, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    _git(root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    if branch != "trunk":
        _git(root, "switch", "-q", "-c", branch)
    return root


def test_merge_on_the_default_branch_is_asked(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _repo(tmp_path, "trunk")
    assert _asked(_guard(run_hook, root, "git merge feat/x")) == "merge into trunk"


def test_merge_on_a_feature_branch_is_silent(tmp_path: Path, run_hook: RunHook) -> None:
    root = _repo(tmp_path, "feat/x")
    assert _guard(run_hook, root, "git merge trunk") == ""


def test_merge_without_a_known_default_is_silent(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _project(tmp_path)
    _git(root, "init", "-q", "-b", "main")  # no origin/HEAD: no name is assumed
    assert _guard(run_hook, root, "git merge feat/x") == ""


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
