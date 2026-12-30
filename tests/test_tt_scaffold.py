"""tt_scaffold.sh writes the base scaffold (SPEC R15, R16, acceptance A6).

SF1-SF8 and "acceptance N" name docs/plans/completed/setup-three-files.md (AU26);
AB1-AB9 name docs/plans/active/agents-block-rules.md (AU27)."""

import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/tientien-mode"
SCAFFOLD = SKILL / "scaffold"
SCRIPT = SKILL / "scripts/tt_scaffold.sh"
CHECK = SKILL / "scripts/tt_check.sh"

PROFILE = """\
schema: 1
project: Demo App
language: {chat: vi, files: en}
authority: [SPEC.md, AGENTS.md]
done:
plans: docs/plans/active
decisions: docs/decisions
bricks: []
"""


NO_DONE = (
    "- Done command: none yet; run what proves the change and say"
    " `no project check` in reports."
)
DONE = [
    "- Done command: `make check`. Run it before every commit; show its result lines.",
    "- It fails or did not run: say `not done` and why.",
]
ENV_NOTE = "tt-scaffold: note: git does not ignore .env"
NOTHING = "tt-scaffold: nothing to change"

# The developer's own git settings (a global ignore of `.env`) must not decide,
# nor the repo of a git hook that runs these tests.
HOOK_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")
GIT_ENV = {
    **{k: v for k, v in os.environ.items() if k not in HOOK_VARS},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "XDG_CONFIG_HOME": str(REPO / "no-such-folder"),
}


def _run(root: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(SCRIPT), "--root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**GIT_ENV, **env},
        check=False,
    )


def _notes(result: subprocess.CompletedProcess[str]) -> list[str]:
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    return [line for line in lines if line.startswith("tt-scaffold: note: ")]


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=GIT_ENV,
        check=False,
    ).stdout


def _call(root: Path, command: list[str], env: dict[str, str]) -> int:
    return subprocess.run(
        command, cwd=root, env=env, capture_output=True, check=False
    ).returncode


def _commit_all(root: Path) -> None:
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    who = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
    _git(root, *who, "commit", "-q", "-m", "start")
    assert _git(root, "status", "--porcelain") == ""
    assert _git(root, "log", "--format=%s") == "start\n"


def _project(tmp: Path) -> Path:
    (tmp / ".tientien").mkdir()
    (tmp / ".tientien/profile.yaml").write_text(PROFILE, encoding="utf-8")
    (tmp / "SPEC.md").write_text("# Demo App — Specification\n", encoding="utf-8")
    return tmp


def _tree(root: Path) -> dict[str, str]:
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def _block(text: str) -> list[str]:
    lines = text.splitlines()
    start = lines.index("<!-- TIENTIEN:BEGIN -->")
    end = lines.index("<!-- TIENTIEN:END -->")
    return lines[start + 1 : end]


def test_dry_run_writes_nothing(tmp_path: Path) -> None:
    root = _project(tmp_path)
    before = _tree(root)
    result = _run(root)
    assert result.returncode == 0, result.stderr
    assert "tt-scaffold: create AGENTS.md" in result.stdout
    assert "tt-scaffold: create .tientien/.gitignore" in result.stdout
    assert "set profile done" not in result.stdout  # SF3
    assert "note:" not in result.stdout  # SF5: not a git repo
    assert result.stdout.rstrip().endswith(
        "rerun with --apply after the user says yes)"
    )
    assert _tree(root) == before


def test_a_repo_with_code_gets_three_files(tmp_path: Path) -> None:
    """Acceptance 1 and 2; SF1, SF3, SF4, SF5; SPEC R15. The source file does
    not parse: a green done command here would be a lie."""
    (tmp_path / "SPEC.md").write_text("# Demo App\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Mine\n", encoding="utf-8")
    (tmp_path / "package.json").write_text('{"name": "mine"}\n', encoding="utf-8")
    (tmp_path / ".gitignore").write_bytes(b"node_modules/\nbuild")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/app.js").write_text("function broken( {\n", encoding="utf-8")
    _commit_all(tmp_path)
    (tmp_path / ".tientien/state").mkdir(parents=True)
    (tmp_path / ".tientien/state/mode").write_text("team\n", encoding="utf-8")
    profile = tmp_path / ".tientien/profile.yaml"
    profile.write_text(PROFILE, encoding="utf-8")
    as_it_was = profile.read_bytes()

    dry = _run(tmp_path)
    first = _run(tmp_path, "--apply")
    after_first = _tree(tmp_path)
    second = _run(tmp_path, "--apply")
    assert [r.returncode for r in (dry, first, second)] == [0, 0, 0], first.stderr

    status = _git(tmp_path, "status", "--porcelain", "-uall").splitlines()
    assert status == [
        "?? .tientien/.gitignore",
        "?? .tientien/profile.yaml",
        "?? AGENTS.md",
    ]
    assert profile.read_bytes() == as_it_was  # `done` stays empty
    block = _block((tmp_path / "AGENTS.md").read_text(encoding="utf-8"))
    assert NO_DONE in block
    assert any("`SPEC.md`, `AGENTS.md`" in line for line in block)
    for result in (dry, first, second):
        assert _notes(result) == [ENV_NOTE]  # and none about .tientien/state/
        assert "CLAUDE.md" not in result.stdout
    assert second.stdout.rstrip().endswith(NOTHING)
    assert _tree(tmp_path) == after_first
    check = subprocess.run(
        [find_sh(), str(CHECK), "--root", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert check.returncode == 0, check.stdout + check.stderr


def test_a_tracked_agents_md_leaves_two_new_files(tmp_path: Path) -> None:
    """Acceptance 1, second case; SF5: no note when `.env` is ignored. The
    profile has no `done` line at all, which means the same as an empty one."""
    (tmp_path / "SPEC.md").write_text("# Demo App\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# Team rules\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    _commit_all(tmp_path)
    (tmp_path / ".tientien").mkdir()
    profile = tmp_path / ".tientien/profile.yaml"
    profile.write_text(PROFILE.replace("done:\n", ""), encoding="utf-8")
    as_it_was = profile.read_bytes()
    result = _run(tmp_path, "--apply")
    assert result.returncode == 0, result.stderr
    status = _git(tmp_path, "status", "--porcelain", "-uall").splitlines()
    assert status == [
        " M AGENTS.md",
        "?? .tientien/.gitignore",
        "?? .tientien/profile.yaml",
    ]
    assert "note:" not in result.stdout
    assert profile.read_bytes() == as_it_was
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert text.startswith("# Team rules\n\n<!-- TIENTIEN:BEGIN -->")
    assert NO_DONE in _block(text)


def test_user_text_outside_markers_survives(tmp_path: Path) -> None:
    """A6: a user edit outside the markers survives a rerun."""
    root = _project(tmp_path)
    (root / "AGENTS.md").write_text("# Team rules\n\nUse tabs.\n", encoding="utf-8")
    assert _run(root, "--apply").returncode == 0
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert text.startswith("# Team rules\n\nUse tabs.\n\n<!-- TIENTIEN:BEGIN -->")
    (root / "AGENTS.md").write_text(text + "\nMore of mine.\n", encoding="utf-8")
    edited = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert _run(root, "--apply").returncode == 0
    assert (root / "AGENTS.md").read_text(encoding="utf-8") == edited


def test_stale_block_is_replaced_in_place(tmp_path: Path) -> None:
    root = _project(tmp_path)
    (root / "AGENTS.md").write_text(
        "top\n<!-- TIENTIEN:BEGIN -->\nold\n<!-- TIENTIEN:END -->\nbottom\n",
        encoding="utf-8",
    )
    result = _run(root, "--apply")
    assert "merge AGENTS.md" in result.stdout
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert text.startswith("top\n<!-- TIENTIEN:BEGIN -->\n## Working with")
    assert text.endswith("<!-- TIENTIEN:END -->\nbottom\n")
    assert "old" not in _block(text)


OLD_BLOCK = """\
<!-- TIENTIEN:BEGIN -->
## Working with coding agents (tientien-mode)

- Done command: `make check`. It passes before every commit.
- Authority: `SPEC.md`, `AGENTS.md`. These win; report a conflict, never resolve it.
- Plans: `docs/plans/active`. Decisions: `docs/decisions`.
- Commits only on a feature branch, one logical step each.
- Never read `.env*` or credentials.
- The user starts the working mode by typing `/tientien-mode <task>`; agents
  cannot start it: without it, follow the lines above.
<!-- TIENTIEN:END -->"""  # as 0.7.0 wrote it


def _expected_block(*rules: str) -> str:
    """The draft in agents-block-rules.md, `rules` in place of its done and tool
    lines."""
    return "\n".join(
        [
            "<!-- TIENTIEN:BEGIN -->",
            "## Working with coding agents (tientien-mode)",
            "",
            "- Rules outside this block win over it.",
            *rules,
            (
                "- Authority: `SPEC.md`, `AGENTS.md`. These win; report a conflict,"
                " never resolve it."
            ),
            "- Plans: `docs/plans/active`. Decisions: `docs/decisions`.",
            "- Commit only on a feature branch, one logical step each.",
            "- Ask the user before a push, pull request, merge, tag or deploy.",
            "- Never read `.env*` or credentials.",
            "- Only the user starts the working mode, by calling the `tientien-mode`",
            (
                "  skill with a task; agents cannot start it: without it, follow the"
                " lines above."
            ),
            "<!-- TIENTIEN:END -->",
        ]
    )


def _set_profile(root: Path, old: str, new: str) -> None:
    assert old in PROFILE, old
    text = PROFILE.replace(old, new)
    (root / ".tientien/profile.yaml").write_text(text, encoding="utf-8")


@pytest.mark.parametrize(
    ("settings", "rules"),
    [
        (
            'done: make check\ntooling: ["Use pnpm; never npm", "Format with biome."]',
            [*DONE, "- Tools: Use pnpm; never npm. Format with biome."],
        ),
        (
            "done: make check\ntooling:\n  - Format with biome.\n  - Lint & test",
            [*DONE, "- Tools: Format with biome. Lint & test."],
        ),
        (
            'done:\ntooling: ["Use pnpm, never npm"]',  # AB8 reaches the block
            [NO_DONE, "- Tools: Use pnpm, never npm."],
        ),
        ("done: <one command>\ntooling: []", [NO_DONE]),
        ("done: make check", DONE),
    ],
    ids=["full", "block-list", "comma", "placeholder", "no-tooling"],
)
def test_the_block_carries_the_daily_rules(
    tmp_path: Path, settings: str, rules: list[str]
) -> None:
    """AB1, AB2, AB3; SPEC R15."""
    root = _project(tmp_path)
    _set_profile(root, "done:", settings)
    result = _run(root, "--apply")
    assert result.returncode == 0, result.stderr
    text = (root / "AGENTS.md").read_text(encoding="utf-8").strip()
    assert text == _expected_block(*rules)
    assert len(text.splitlines()) <= 15


def test_an_old_block_is_refreshed_and_the_rest_is_untouched(tmp_path: Path) -> None:
    """Acceptance 6 of agents-block-rules.md."""
    root = _project(tmp_path)
    _set_profile(root, "done:", "done: make check")
    agents = root / "AGENTS.md"
    before = "# Team rules\n\nCommit straight to trunk.  \n\n"
    after = "\n\n\tMore of mine.\n\n"
    agents.write_bytes((before + OLD_BLOCK + after).encode())
    assert _run(root, "--apply").returncode == 0
    refreshed = agents.read_bytes()
    text = refreshed.decode()
    assert text.startswith(before)
    assert text.endswith(after)
    block = text.removeprefix(before).removesuffix(after)
    assert block == _expected_block(*DONE)
    second = _run(root, "--apply")
    assert second.stdout.rstrip().endswith(NOTHING)
    assert agents.read_bytes() == refreshed


@pytest.mark.parametrize("marker", ["BEGIN", "END"])
@pytest.mark.parametrize(
    ("key", "old", "new"),
    [
        ("done", "done:", "done: make check {}"),
        ("tooling", "done:", 'done:\ntooling: [Use uv, "x {}"]'),
        ("authority", "[SPEC.md, AGENTS.md]", '[SPEC.md, "{}"]'),
        ("plans", "docs/plans/active", "docs/{}"),
        ("decisions", "docs/decisions", "docs/{}"),
    ],
)
def test_a_marker_in_a_profile_value_stops_before_any_write(
    tmp_path: Path, key: str, old: str, new: str, marker: str
) -> None:
    """AB9 (defect D27)."""
    root = _project(tmp_path)
    _set_profile(root, old, new.format(f"<!-- TIENTIEN:{marker} -->"))
    before = _tree(root)
    for args in ((), ("--apply",)):
        result = _run(root, *args)
        assert result.returncode == 2, result.stdout
        assert len(result.stderr.strip().splitlines()) == 1
        assert re.search(rf"\b{key}\b", result.stderr), result.stderr
        assert _tree(root) == before


def test_existing_files_are_kept(tmp_path: Path) -> None:
    root = _project(tmp_path)
    (root / "README.md").write_text("# Mine\n", encoding="utf-8")
    (root / ".gitignore").write_bytes(b".env\r\nbuild/")
    result = _run(root, "--stack", "node", "--apply")
    assert "keep README.md (exists)" in result.stdout
    assert (root / "README.md").read_text(encoding="utf-8") == "# Mine\n"
    assert "tt-scaffold: append .gitignore: .env.*" in result.stdout
    ignore = (root / ".gitignore").read_bytes()
    assert ignore.startswith(b".env\r\nbuild/\n")
    lines = ignore.decode().splitlines()
    assert lines.count(".env") == 1  # CRLF line still counts as present
    assert sorted(lines[2:]) == ["!.env.example", ".env.*", "node_modules/"]


def test_broken_markers_stop_before_any_write(tmp_path: Path) -> None:
    root = _project(tmp_path)
    (root / "CLAUDE.md").write_text(
        "<!-- TIENTIEN:BEGIN -->\n<!-- TIENTIEN:BEGIN -->\n", encoding="utf-8"
    )
    before = _tree(root)
    result = _run(root, "--apply")
    assert result.returncode == 2
    assert "CLAUDE.md: needs exactly one TIENTIEN:BEGIN" in result.stderr
    assert _tree(root) == before


def test_profile_done_is_kept(tmp_path: Path) -> None:
    root = _project(tmp_path)
    profile = root / ".tientien/profile.yaml"
    profile.write_text(PROFILE.replace("done:\n", "done: make check\n"), "utf-8")
    (root / ".tientien/.gitignore").write_text("/mine\n", encoding="utf-8")
    result = _run(root, "--apply")
    assert "set profile done" not in result.stdout
    assert "done: make check\n" in profile.read_text(encoding="utf-8")
    block = _block((root / "AGENTS.md").read_text(encoding="utf-8"))
    assert DONE[0] in block
    assert (root / ".tientien/.gitignore").read_text(encoding="utf-8") == "/mine\n"
    assert "keep .tientien/.gitignore (exists)" in result.stdout
    assert _notes(result) == []  # not a git repo


def test_a_stack_keeps_the_projects_done(tmp_path: Path) -> None:
    """R15: a stack fills `done` only when it is empty."""
    root = _project(tmp_path)
    profile = root / ".tientien/profile.yaml"
    profile.write_text(PROFILE.replace("done:\n", "done: make check\n"), "utf-8")
    as_it_was = profile.read_bytes()
    result = _run(root, "--stack", "node", "--apply")
    assert result.returncode == 0, result.stderr
    assert "set profile done" not in result.stdout
    assert profile.read_bytes() == as_it_was
    block = _block((root / "AGENTS.md").read_text(encoding="utf-8"))
    assert DONE[0] in block


def test_git_notes_for_a_committed_env_and_exposed_state(tmp_path: Path) -> None:
    """An ignore rule does not hide a file git already tracks, and a kept
    .tientien/.gitignore may leave the personal state in view."""
    root = _project(tmp_path)
    (root / ".env").write_text("X=1\n", encoding="utf-8")
    ours = root / ".tientien/.gitignore"
    ours.write_text("/mine\n", encoding="utf-8")
    _commit_all(root)
    committed = "tt-scaffold: note: .env is committed to git"
    exposed = "tt-scaffold: note: git does not ignore .tientien/state/"

    notes = _notes(_run(root, "--apply"))
    assert len(notes) == 3, notes
    assert [n for n in notes if n.startswith(committed)], notes
    assert [n for n in notes if n.startswith(exposed)], notes
    assert [n for n in notes if "`/profile.local.yaml`" in n], notes
    assert ours.read_text(encoding="utf-8") == "/mine\n"

    (root / ".gitignore").write_text(".env\n", encoding="utf-8")
    ours.write_text("/state/*\n/profile.local.yaml\n", encoding="utf-8")
    (note,) = _notes(_run(root))
    assert note.startswith(committed)


@pytest.mark.parametrize(
    ("stack", "tool", "package", "smoke", "ignores"),
    [
        (
            "python-uv",
            "uv run pytest",
            "pyproject.toml",
            "tests/test_smoke.py",
            [".venv/", "__pycache__/"],
        ),
        ("node", "npm test", "package.json", "tests/smoke.test.js", ["node_modules/"]),
    ],
)
def test_stack_adapters(
    tmp_path: Path,
    stack: str,
    tool: str,
    package: str,
    smoke: str,
    ignores: list[str],
) -> None:
    """SF6, acceptance 4: a new project works, and gets no docs/ folder and no
    CLAUDE.md. A second run changes nothing (A6)."""
    (tmp_path / "app").mkdir()
    root = _project(tmp_path / "app")
    _git(root, "init", "-q")
    result = _run(root, "--stack", stack, "--apply")
    assert result.returncode == 0, result.stderr
    after_first = _tree(root)
    profile = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    assert "done: bash scripts/check.sh\n" in profile
    assert "tt-scaffold: set profile done: bash scripts/check.sh" in result.stdout
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "- Done command: `bash scripts/check.sh`. Run it" in agents
    assert "demo-app" in (root / package).read_text("utf-8")  # slug of `Demo App`
    assert (root / "README.md").read_text(encoding="utf-8").startswith("# Demo App\n")
    attributes = (root / ".gitattributes").read_text(encoding="utf-8")
    assert "*.sh text eol=lf" in attributes  # found by the A1 acceptance run
    # `.env` files stay out of git, `.env.example` stays in (positive and
    # negative proof, R28; github/gitignore's Node template does the same)
    names = [".env", ".env.local", ".env.production", ".env.example"]
    assert _git(root, "check-ignore", *names).split() == names[:-1]

    second = _run(root, "--stack", stack, "--apply")
    assert second.returncode == 0, second.stderr
    assert second.stdout.rstrip().endswith(NOTHING)
    assert _tree(root) == after_first

    # The done command runs the stack's tool and passes its status on. A stub
    # stands in: the real `uv run pytest` would download pytest.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stub = bin_dir / tool.split()[0]
    stub.write_bytes(b'#!/bin/sh\necho "$*" >>"$STUB_LOG"\nexit "$STUB_EXIT"\n')
    stub.chmod(0o755)
    log = tmp_path / "calls"
    for status in (0, 7):
        env = {
            **GIT_ENV,
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "STUB_LOG": log.as_posix(),
            "STUB_EXIT": str(status),
        }
        assert _call(root, [find_sh(), "scripts/check.sh"], env) == status
    calls = log.read_text(encoding="utf-8").splitlines()
    assert len(calls) == 2
    assert all(f"{stub.name} {call}".startswith(tool) for call in calls), calls

    ignore = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert sorted(ignore) == sorted([".env", ".env.*", "!.env.example", *ignores])
    assert set(after_first) == {
        ".gitattributes",
        ".gitignore",
        ".tientien/.gitignore",
        ".tientien/profile.yaml",
        "AGENTS.md",
        "README.md",
        "SPEC.md",
        "scripts/check.sh",
        package,
        smoke,
    } | {p for p in after_first if p.startswith(".git/")}

    # The smoke test itself, for real; last, so a skip hides nothing above.
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", smoke]
    if stack == "node":
        if not shutil.which("npm"):
            pytest.skip("no npm: the real smoke test did not run")
        command = [find_sh(), "scripts/check.sh"]
    assert _call(root, command, GIT_ENV) == 0


def test_unknown_stack_is_one_line(tmp_path: Path) -> None:
    """`sh` was a stack until 0.7.0; its check was always green (SF3)."""
    root = _project(tmp_path)
    before = _tree(root)
    for stack in ("cobol", "sh"):
        result = _run(root, "--stack", stack, "--apply")
        assert result.returncode == 2, stack
        assert f"unknown stack `{stack}`" in result.stderr
        assert _tree(root) == before


LISTS = ("manifest.txt", "new-project.txt", "uninstall.txt")


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines if line.strip() and line[0] != "#"]
    return [row for row in rows if row[0] != "done"]


def test_manifests_and_payload_match() -> None:
    """R15: the lists and the shipped files stay in sync."""
    files = {p for p in SCAFFOLD.rglob("*") if p.is_file()}
    lists = {p for p in files if p.name in LISTS}
    listed: set[Path] = set()
    for path in lists:
        for row in _rows(path):
            assert len(row) == 3, f"{path}: {row}"
            assert row[0] in ("create", "block", "line", "import"), f"{path}: {row}"
            if row[1] == "-":
                assert path.name == "uninstall.txt" and row[0] != "line", row
                continue
            source = path.parent / row[1]
            assert source.is_file(), f"{path}: {row[1]} missing"
            listed.add(source)
    assert files - lists == listed
    names = {p.relative_to(SCAFFOLD).as_posix() for p in lists}
    assert names == {
        *LISTS,
        "stacks/node/manifest.txt",
        "stacks/python-uv/manifest.txt",
    }


def test_uninstall_knows_every_target() -> None:
    """SF8: a target setup writes is one uninstall can name. `.tientien/` goes
    as a whole folder, so its files need no row."""
    known = {row[2] for row in _rows(SCAFFOLD / "uninstall.txt")}
    for name in ("manifest.txt", "new-project.txt"):
        targets = {row[2] for row in _rows(SCAFFOLD / name)}
        assert targets, name
        assert {t for t in targets if not t.startswith(".tientien/")} <= known, name


def test_the_state_folder_is_ignored(tmp_path: Path) -> None:
    """Every personal state file stays out of git, a future one and the
    friction log (R24, AU29) included."""
    root = _project(tmp_path)
    _git(root, "init", "-q")
    assert _run(root, "--apply").returncode == 0
    state = root / ".tientien" / "state"
    state.mkdir(parents=True, exist_ok=True)
    names = ("mode", "hook.log", "halt-asks.log", "a-future-file", "friction.md")
    for name in names:
        (state / name).write_text("x\n", encoding="utf-8")
    paths = [f".tientien/state/{n}" for n in names]
    ignored = _git(
        root, "check-ignore", "--no-index", *paths, ".tientien/profile.yaml"
    ).split()
    assert ignored == paths


RULES = "# Team rules\n\nUse tabs.\n"


def _link(source: Path, link: Path, kind: str) -> None:
    if kind == "hard":
        os.link(source, link)
        return
    try:
        link.symlink_to(source.name)
    except OSError:
        pytest.skip("this Windows account may not create symlinks")


# AF5: writing CLAUDE.md's block through a link replaced AGENTS.md's block.
@pytest.mark.parametrize("kind", ["hard", "symbolic"])
@pytest.mark.parametrize(
    ("real", "link"), [("AGENTS.md", "CLAUDE.md"), ("CLAUDE.md", "AGENTS.md")]
)
def test_a_linked_claude_md_keeps_the_rules(
    tmp_path: Path, kind: str, real: str, link: str
) -> None:
    root = _project(tmp_path)
    (root / real).write_text(RULES, encoding="utf-8")
    _link(root / real, root / link, kind)
    first = _run(root, "--apply")
    assert first.returncode == 0, first.stderr
    assert "keep CLAUDE.md (the same file as AGENTS.md)" in first.stdout
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert text.startswith(RULES)
    assert any("Done command" in line for line in _block(text))
    assert "@AGENTS.md" not in text
    assert os.path.samefile(root / "AGENTS.md", root / "CLAUDE.md")
    after = _tree(root)
    second = _run(root, "--apply")
    assert second.stdout.rstrip().endswith(NOTHING)
    assert _tree(root) == after


def test_a_link_to_a_missing_agents_md_is_not_written_through(tmp_path: Path) -> None:
    root = _project(tmp_path)
    _link(root / "AGENTS.md", root / "CLAUDE.md", "symbolic")
    result = _run(root, "--apply")
    assert result.returncode == 0, result.stderr
    assert "keep CLAUDE.md (a link)" in result.stdout
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert any("Done command" in line for line in _block(text))


# D26: the block went through the link into a file the project does not own.
@pytest.mark.parametrize("name", ["AGENTS.md", "CLAUDE.md", ".gitignore"])
def test_a_link_out_of_the_project_is_not_written_through(
    tmp_path: Path, name: str
) -> None:
    (tmp_path / "project").mkdir()
    root = _project(tmp_path / "project")
    outside = tmp_path / "shared.md"
    outside.write_text("Shared rules.\n", encoding="utf-8")
    try:
        (tmp_path / "hop.md").symlink_to("shared.md")
        (root / name).symlink_to("../hop.md")
    except OSError:
        pytest.skip("this Windows account may not create symlinks")
    result = _run(root, "--stack", "node", "--apply")
    assert result.returncode == 0, result.stderr
    assert f"keep {name} (a link to a file outside the project)" in result.stdout
    assert outside.read_text(encoding="utf-8") == "Shared rules.\n"
    assert (root / name).is_symlink()


def test_a_link_inside_the_project_is_followed(tmp_path: Path) -> None:
    root = _project(tmp_path)
    (root / "docs").mkdir()
    (root / "docs/rules.md").write_text(RULES, encoding="utf-8")
    try:
        (root / "AGENTS.md").symlink_to("docs/rules.md")
    except OSError:
        pytest.skip("this Windows account may not create symlinks")
    assert _run(root, "--apply").returncode == 0
    text = (root / "docs/rules.md").read_text(encoding="utf-8")
    assert text.startswith(RULES) and "TIENTIEN:BEGIN" in text


def test_git_is_not_asked_inside_a_hidden_repository(tmp_path: Path) -> None:
    """D31: a clone can hold, in the project's folder, files that look like a
    bare repository; its config names a program that `ls-files` starts."""
    project = tmp_path / "sub"
    project.mkdir()
    root = _project(project)
    (root / ".env").write_text("X=1\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-f", "sub/.env")
    _git(root, "init", "-q", "--bare", ".")
    proof = tmp_path / "started"
    program = tmp_path / "program.sh"
    program.write_text(f'#!/bin/sh\n: >"{proof.as_posix()}"\n', encoding="utf-8")
    program.chmod(0o755)
    config = root / "config"
    text = config.read_text(encoding="utf-8").replace("bare = true", "bare = false")
    config.write_text(
        f'{text}\tworktree = .\n\tfsmonitor = "{program.as_posix()}"\n', "utf-8"
    )
    # The trap works: git asked from the project's folder starts the program.
    _git(root, "ls-files", ".env")
    if not proof.exists():
        pytest.skip("this git does not read a repository without .git here")
    proof.unlink()
    notes = _notes(_run(root))
    assert not proof.exists()
    assert any(".env is committed to git" in note for note in notes)


def test_a_dangling_gitignore_link_is_not_written_through(tmp_path: Path) -> None:
    root = _project(tmp_path)
    link = root / ".tientien/.gitignore"
    _link(root / ".tientien/elsewhere", link, "symbolic")
    result = _run(root, "--apply")
    assert result.returncode == 0, result.stderr
    assert link.is_symlink()
    assert not (root / ".tientien/elsewhere").exists()
    assert "tt-scaffold: keep .tientien/.gitignore (" in result.stdout


def test_notes_at_home_and_behind_a_dangling_link(tmp_path: Path) -> None:
    """Second review of AU26: a project that is the home folder has the user's
    own ~/.claude/CLAUDE.md, which hides nothing; a dangling link at
    .tientien/.gitignore ignores nothing."""
    root = _project(tmp_path)
    _git(root, "init", "-q")
    (root / ".claude").mkdir()
    (root / ".claude/CLAUDE.md").write_text("Mine.\n", encoding="utf-8")
    assert _notes(_run(root, HOME=str(root))) == [ENV_NOTE]
    _link(root / ".tientien/elsewhere", root / ".tientien/.gitignore", "symbolic")
    notes = _notes(_run(root))
    assert any(".claude/CLAUDE.md is read instead" in note for note in notes)
    assert any("does not ignore .tientien/state/" in note for note in notes)


@pytest.mark.parametrize(
    "text",
    ["@AGENTS.md\n", "# Mine\r\n\r\nSee @./AGENTS.md for the rules.\r\n"],
)
def test_an_importing_claude_md_is_left_alone(tmp_path: Path, text: str) -> None:
    root = _project(tmp_path)
    (root / "CLAUDE.md").write_bytes(text.encode())
    for _ in range(2):
        result = _run(root, "--apply")
        assert "keep CLAUDE.md (it already imports AGENTS.md)" in result.stdout
        assert (root / "CLAUDE.md").read_bytes() == text.encode()


@pytest.mark.parametrize(
    "text",
    [
        "Read AGENTS.md.\n",
        "mail me@AGENTS.md\n",
        "Write `@AGENTS.md` to import.\n",
        "```\n@AGENTS.md\n```\n",
        "@docs/AGENTS.md\n",
    ],
)
def test_a_mention_is_not_an_import(tmp_path: Path, text: str) -> None:
    root = _project(tmp_path)
    (root / "CLAUDE.md").write_text(text, encoding="utf-8")
    (root / "CLAUDE.local.md").write_text("Mine.\n", encoding="utf-8")
    assert _notes(_run(root, "--apply")) == []  # the import goes in CLAUDE.md
    after = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert after.startswith(text)
    assert "@AGENTS.md" in _block(after)


def test_other_claude_files_get_a_note_not_an_edit(tmp_path: Path) -> None:
    """SF2, acceptance 3: with one of these files Claude Code reads AGENTS.md
    only when it is imported, and an import resolves from the file's folder.
    An import in the personal CLAUDE.local.md does not cover the team."""
    root = _project(tmp_path)
    nested, local = root / ".claude/CLAUDE.md", root / "CLAUDE.local.md"
    nested.parent.mkdir()

    def notes(files: dict[Path, str], *args: str) -> list[str]:
        for path in (nested, local):
            path.unlink(missing_ok=True)
        for path, text in files.items():
            path.write_bytes(text.encode())
        found = _notes(_run(root, *args))
        for path, text in files.items():
            assert path.read_bytes() == text.encode()
        assert not (root / "CLAUDE.md").exists()
        return found

    # `@AGENTS.md` here means .claude/AGENTS.md: not an import of ours
    (note,) = notes({nested: "Use tabs.\n@AGENTS.md\n"}, "--apply")
    assert ".claude/CLAUDE.md" in note and "@../AGENTS.md" in note
    assert (root / "AGENTS.md").is_file()
    (note,) = notes({local: "Mine.\n"})
    assert "CLAUDE.local.md" in note and "@AGENTS.md" in note
    assert notes({local: "@AGENTS.md\n"}) == []
    (note,) = notes({nested: "Use tabs.\n", local: "@AGENTS.md\n"})
    assert ".claude/CLAUDE.md" in note
    assert notes({nested: "@../AGENTS.md\n", local: "Mine.\n"}) == []


def test_a_claude_file_in_a_folder_above_gets_a_note(tmp_path: Path) -> None:
    """SF2: Claude Code also loads these files from the folders above, and
    then skips AGENTS.md. The user's own ~/.claude/CLAUDE.md does not count."""
    home = tmp_path / "home"
    above = home / "workspace"
    (above / "app").mkdir(parents=True)
    root = _project(above / "app")

    def notes(rel: str, *args: str) -> list[str]:
        path = home / rel
        path.parent.mkdir(exist_ok=True)
        path.write_text("Use tabs.\n", encoding="utf-8")
        found = _notes(_run(root, *args, HOME=str(home)))
        assert path.read_text(encoding="utf-8") == "Use tabs.\n"
        return found

    assert notes(".claude/CLAUDE.md", "--apply") == []
    for rel in (
        "workspace/CLAUDE.md",
        "workspace/.claude/CLAUDE.md",
        "CLAUDE.local.md",
    ):
        (note,) = notes(rel, "--apply")
        path = rel if "/" in rel else f"home/{rel}"
        assert path in note and "@AGENTS.md" in note, note
        assert not (root / "CLAUDE.md").exists()
        (home / rel).unlink()
    # a CLAUDE.md here is the fix, whatever else exists
    (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    (root / "CLAUDE.local.md").write_text("Mine.\n", encoding="utf-8")
    assert notes("workspace/CLAUDE.md") == []


@pytest.mark.parametrize("doc", [SCAFFOLD / "AGENTS.block.md", REPO / "AGENTS.md"])
def test_agents_are_not_told_to_start_what_only_the_user_can(doc: Path) -> None:
    """AF7: with `disable-model-invocation` the host hides the skill from the
    agent, so an order to start it sends the agent looking for nothing."""
    router = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "\ndisable-model-invocation: true\n" in router, "flag gone: drop this test"
    lines = [
        line
        for line in doc.read_text(encoding="utf-8").splitlines()
        if line.startswith("- ") and "`tientien-mode`" in line
    ]
    assert len(lines) == 1 and "user" in lines[0]
    order = re.compile(
        r"^- (start|use|run|invoke|load|open)\b.*tientien-mode", re.IGNORECASE
    )
    text = doc.read_text(encoding="utf-8")
    assert not [line for line in text.splitlines() if order.match(line)]


@pytest.mark.parametrize("eol", ["\n", "\r\n"])
@pytest.mark.parametrize("tail", ["", "- Mine, no last newline"])
def test_a_refresh_keeps_every_byte_outside_the_block(
    tmp_path: Path, eol: str, tail: str
) -> None:
    """R15: text outside the markers is never changed, line endings included."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien/profile.yaml").write_text(PROFILE, encoding="utf-8")
    old = ["<!-- TIENTIEN:BEGIN -->", "old", "<!-- TIENTIEN:END -->"]
    before = eol.join(["# Mine", "", ""]).encode()
    after = eol.join(["", "Kept.", tail]).encode()
    target = tmp_path / "AGENTS.md"
    target.write_bytes(before + eol.join([*old, ""]).encode() + after)

    assert _run(tmp_path, "--apply").returncode == 0
    data = target.read_bytes()
    assert data.startswith(before + b"<!-- TIENTIEN:BEGIN -->" + eol.encode())
    assert data.endswith(b"<!-- TIENTIEN:END -->" + eol.encode() + after)
    assert b"old" not in data
    if eol == "\r\n":
        assert data.count(b"\n") == data.count(b"\r\n")

    assert "nothing to change" in _run(tmp_path, "--apply").stdout
    assert target.read_bytes() == data
