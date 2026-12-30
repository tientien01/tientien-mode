"""More of what the halt guard asks (SPEC P5, R26; AU35, D36), and the answer
for a host whose hooks cannot ask: a refusal with the command to run.

Every asked case has a silent twin close to it: a guard that asks about
everything is switched off."""

import json
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

import pytest

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py


def _event(root: Path, command: str, tool: str = "Bash") -> dict[str, object]:
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": {"command": command, "description": "x"},
        "cwd": str(root),
    }


def _answer(out: str) -> tuple[str, str, str]:
    """The decision, the HALT kind and the reason."""
    spec = json.loads(out)["hookSpecificOutput"]
    reason: str = spec["permissionDecisionReason"]
    return spec["permissionDecision"], reason.rsplit(" [HALT: ", 1)[1][:-1], reason


def _kind(run_hook: RunHook, root: Path, command: str) -> str:
    out = run_hook("halt-guard", _event(root, command))
    if not out:
        return ""
    decision, kind, _ = _answer(out)
    assert decision == "ask"
    return kind


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("gh pr review 1 --approve", "pr write"),
        ("gh pr comment 1 -b x", "pr write"),
        ("gh pr ready 1", "pr write"),
        ("gh pr close 1", "pr write"),
        ("gh pr -R o/r edit 1 --title t", "pr write"),
        ("gh issue create -t x", "issue write"),
        ("gh issue comment 3 -b x", "issue write"),
        ("gh release upload v1 a.zip", "release write"),
        ("gh repo create r --source . --push", "repo write"),
        ("gh repo create r --private", "repo write"),
        ("gh gist create a.txt", "gist write"),
        ("gh workflow run deploy.yml", "workflow run"),
        ("gh api -X PUT repos/o/r/pulls/1/merge", "api write"),
        ("gh api --method=DELETE repos/o/r", "api write"),
        ("gh api -XPOST repos/o/r/issues", "api write"),
        ("gh api repos/o/r/pulls -f title=x", "api write"),
        ("gh api repos/o/r/pulls --input body.json", "api write"),
        ("gh api graphql -f query='mutation { x }'", "api write"),
        ("glab mr create", "forge write"),
        ("glab mr merge 1", "forge write"),
        ("glab issue note 1 -m x", "forge write"),
        ("glab api -X POST projects", "api write"),
        ("tea pr create", "forge write"),
        ("tea pulls merge 1", "forge write"),
        ("npm publish", "publish"),
        ("npm --workspace a publish", "publish"),
        ("pnpm publish", "publish"),
        ("yarn npm publish", "publish"),
        ("bun publish", "publish"),
        ("uv publish", "publish"),
        ("poetry publish --build", "publish"),
        ("twine upload dist/*", "publish"),
        ("python -m twine upload dist/*", "publish"),
        ("uvx twine upload dist/*", "publish"),
        ("uv run twine upload dist/*", "publish"),
        ("cargo publish", "publish"),
        ("gem push a.gem", "publish"),
        ("docker push o/x", "publish"),
        ("docker buildx build --push -t x .", "publish"),
        ("dotnet nuget push a.nupkg", "publish"),
        ("cd pkg && npm publish --access public", "publish"),
        ("sh -c 'npm publish'", "publish"),
    ],
)
def test_outward_commands_are_asked(
    tmp_path: Path, run_hook: RunHook, command: str, kind: str
) -> None:
    assert _kind(run_hook, tmp_path, command) == kind


@pytest.mark.parametrize(
    "command",
    [
        "gh pr view 1 --comments",
        "gh pr diff 1",
        "gh pr checkout 1",
        "gh pr status",
        "gh issue list",
        "gh issue view 3",
        "gh release view v1",
        "gh release download v1",
        "gh repo view",
        "gh repo clone o/r",
        "gh gist view 1",
        "gh workflow view x",
        "gh run watch 1",
        "gh api repos/o/r/pulls/1",
        "gh api -X GET search/issues -f q=x",
        "gh api --method GET search/issues --raw-field q=x",
        "gh api graphql -f query='query { viewer { login } }'",
        "gh api repos/o/r/pulls --jq '.[].title'",
        "gh auth status",
        "glab mr list",
        "glab mr view 1",
        "glab api projects",
        "tea pulls",
        "tea pr list",
        "npm run publish-docs",
        "npm publish --dry-run",
        "cargo publish --dry-run",
        "npm view x",
        "npm install publish",
        "uv sync",
        "uv run pytest -k publish",
        "twine check dist/*",
        "docker build -t x .",
        "docker pull x",
        "git commit -m 'npm publish and gh pr review'",
        "echo gh pr comment",
    ],
)
def test_reading_and_dry_runs_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, tmp_path, command) == ""


def _git(root: Path, *args: str) -> None:
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.com")
    subprocess.run(
        ["git", "-C", str(root), *identity, *args], check=True, capture_output=True
    )


@pytest.fixture(scope="module")
def diverged(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """On `main`, git's default; `feat` holds one commit main lacks; `old` is
    an ancestor of main; origin/main is one commit ahead of main."""
    root = tmp_path_factory.mktemp("diverged")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "commit", "-q", "--allow-empty", "-m", "a")
    _git(root, "branch", "old")
    _git(root, "commit", "-q", "--allow-empty", "-m", "b")
    _git(root, "switch", "-q", "-c", "ahead")
    _git(root, "commit", "-q", "--allow-empty", "-m", "c")
    _git(root, "update-ref", "refs/remotes/origin/main", "ahead")
    _git(root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    _git(root, "switch", "-q", "-c", "feat", "main")
    _git(root, "commit", "-q", "--allow-empty", "-m", "d")
    _git(root, "switch", "-q", "main")
    return root


@pytest.mark.parametrize(
    "command",
    [
        "git pull origin feat",
        "git pull --rebase origin feat",
        "git pull . feat",
        "git rebase feat",
        "git rebase --onto feat old",
        "git reset --hard feat",
        "git reset feat",
        "git cherry-pick feat",
        "git switch feat && git switch main && git reset --hard feat",
    ],
)
def test_taking_commits_on_the_default_branch_is_asked(
    diverged: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, diverged, command) == "move main"


@pytest.mark.parametrize(
    "command",
    [
        "git fetch . feat:main",
        "git fetch origin +feat:refs/heads/main",
        "git branch -f main feat",
        "git branch --force main feat",
        "git branch -M feat main",
        "git update-ref refs/heads/main feat",
        "git checkout -B main feat",
        "git switch -C main feat",
        "git rebase feat main",
    ],
)
def test_moving_the_default_branch_from_another_one_is_asked(
    diverged: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, diverged, f"git switch feat && {command}") == "move main"


@pytest.mark.parametrize(
    "command",
    [
        "git pull",
        "git pull --ff-only",
        "git pull origin main",
        "git fetch",
        "git fetch origin feat",
        "git reset --hard HEAD",
        "git reset --hard HEAD~1",
        "git reset --hard origin/main",
        "git reset --hard old",
        "git reset -- a.txt",
        "git reset HEAD a.txt",
        "git rebase origin/main",
        "git rebase --abort",
        "git cherry-pick --abort",
        "git cherry-pick -n feat",
        "git branch -f other feat",
        "git branch -d feat",
        "git switch feat && git reset --hard main",
        "git switch feat && git rebase main",
        "git switch feat && git pull origin main",
        "git switch feat && git cherry-pick main",
        "git switch feat && git fetch origin main:main",
        "git switch feat && git branch -f main origin/main",
    ],
)
def test_ordinary_branch_work_is_silent(
    diverged: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, diverged, command) == ""


def test_moves_are_silent_when_no_default_branch_is_known(
    tmp_path: Path, run_hook: RunHook
) -> None:
    """A rebase onto main is daily work on a feature branch: without a name to
    compare, asking each time would teach the user to say yes."""
    _git(tmp_path, "init", "-q", "-b", "trunk")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "a")
    assert _kind(run_hook, tmp_path, "git rebase trunk") == ""


def _refused(run_hook: RunHook, root: Path, command: str) -> tuple[str, str, str]:
    return _answer(run_hook("halt-guard refuse", _event(root, command)))


@pytest.mark.parametrize(
    "command", ["git push origin x", "gh pr merge 1", 'git -C "a b" push']
)
def test_a_host_that_cannot_ask_gets_a_refusal_with_the_command(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    decision, _, reason = _refused(run_hook, tmp_path, command)
    assert decision == "deny"
    assert f"`{command}`" in reason
    assert "own terminal" in reason


def test_a_refusal_of_a_long_command_does_not_repeat_it(
    tmp_path: Path, run_hook: RunHook
) -> None:
    command = "echo " + "x" * 2000 + "; git push"
    decision, kind, reason = _refused(run_hook, tmp_path, command)
    assert (decision, kind) == ("deny", "push")
    assert "xxxx" not in reason


def test_a_refusal_reads_both_shells(tmp_path: Path, run_hook: RunHook) -> None:
    """The event of such a host says `Bash` for PowerShell too."""
    for command in ("Write-Output `\n; git push", "echo \\\n; git push"):
        assert _refused(run_hook, tmp_path, command)[1] == "push"


def test_refuse_lets_other_commands_pass(tmp_path: Path, run_hook: RunHook) -> None:
    assert run_hook("halt-guard refuse", _event(tmp_path, "git status")) == ""


@pytest.mark.parametrize("before", ["cd /x\n", "echo a\n\t", "if true\nthen ", "ls\t;"])
@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("gh pr new --fill", "pr create"),
        ("gh release new v1", "release create"),
        ("gh repo delete o/r --yes", "repo write"),
        ("gh\tpr\treview 1 -a", "pr write"),
        ("glab mr note 1", "forge write"),
        ("tea pr close 1", "forge write"),
    ],
)
def test_the_early_exit_sees_a_command_on_a_later_line(
    run_hook: RunHook, before: str, command: str, kind: str
) -> None:
    """The quick filter drops backslashes, so `\\ngh` reads `ngh` there. The
    folder is neutral: a temporary one may hold a trigger word by chance."""
    out = run_hook("halt-guard", _event(Path("/w"), before + command))
    assert _answer(out)[1] == kind


@pytest.mark.parametrize(
    "command",
    [
        "yarn workspace a npm publish",
        "yarn workspaces foreach -A npm publish",
        "npx lerna publish",
    ],
)
def test_publishing_from_a_workspace_is_asked(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, tmp_path, command) == "publish"


@pytest.mark.parametrize(
    "command",
    [
        "glab issue board view",
        "gh api graphql -f query='query { repository { mutationId } }'",
        "gh pr create --help",
    ],
)
def test_near_misses_found_in_review_are_silent(
    tmp_path: Path, run_hook: RunHook, command: str
) -> None:
    assert _kind(run_hook, tmp_path, command) == ""


def test_a_reset_with_a_trailing_separator_is_asked(
    diverged: Path, run_hook: RunHook
) -> None:
    assert _kind(run_hook, diverged, "git reset --hard feat --") == "move main"


def test_gits_own_variables_do_not_mislead_the_guard(
    diverged: Path, run_hook: RunHook, tmp_path: Path
) -> None:
    """git sets GIT_DIR for an alias in a linked worktree, and the Codex line
    on Windows is one; it would win over every `git -C <folder>`."""
    tree = tmp_path / "tree"
    _git(diverged, "worktree", "add", "-q", "--detach", str(tree), "old")
    git_dir = (tree / ".git").read_text("utf-8").removeprefix("gitdir: ").strip()
    event = _event(tree, f"cd '{diverged.as_posix()}' && git merge feat")
    out = run_hook("halt-guard", event, GIT_DIR=git_dir, GIT_WORK_TREE=str(tree))
    _git(diverged, "worktree", "remove", "--force", str(tree))
    assert _answer(out)[1] == "merge into main"


def test_many_revisions_are_asked_in_time(diverged: Path, run_hook: RunHook) -> None:
    """hooks.json gives the hook 10 s; a hook that runs out lets the command
    run. Past a few lookups it asks without looking."""
    start = time.monotonic()
    command = "git cherry-pick " + "main " * 150 + "feat"
    assert _kind(run_hook, diverged, command) == "move main"
    assert time.monotonic() - start < 9
