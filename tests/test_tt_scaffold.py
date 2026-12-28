"""tt_scaffold.sh writes the base scaffold (SPEC R15, R16, acceptance A6).

SF1-SF8 and "acceptance N" name docs/plans/active/setup-three-files.md (AU26)."""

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


NO_DONE = "- Done command: none yet; say `no project check` in reports."
ENV_NOTE = "tt-scaffold: note: git does not ignore .env"
NOTHING = "tt-scaffold: nothing to change"

# The developer's own git settings (a global ignore of `.env`) must not decide.
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "XDG_CONFIG_HOME": str(REPO / "no-such-folder"),
}


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(SCRIPT), "--root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=GIT_ENV,
        check=False,
    )


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=GIT_ENV,
        check=False,
    ).stdout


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
    assert len(block) <= 15  # SPEC R15
    assert any("`SPEC.md`, `AGENTS.md`" in line for line in block)
    for result in (dry, first, second):
        assert result.stdout.splitlines().count(ENV_NOTE) == 1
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
    assert "- Done command: `make check`. It passes before every commit." in block
    assert (root / ".tientien/.gitignore").read_text(encoding="utf-8") == "/mine\n"
    assert "keep .tientien/.gitignore (exists)" in result.stdout


@pytest.mark.parametrize(
    ("stack", "package", "smoke", "ignores"),
    [
        (
            "python-uv",
            "pyproject.toml",
            "tests/test_smoke.py",
            [".venv/", "__pycache__/"],
        ),
        ("node", "package.json", "tests/smoke.test.js", ["node_modules/"]),
    ],
)
def test_stack_adapters(
    tmp_path: Path, stack: str, package: str, smoke: str, ignores: list[str]
) -> None:
    """SF6, acceptance 4: a new project works, and gets no docs/ folder and no
    CLAUDE.md. A second run changes nothing (A6)."""
    root = _project(tmp_path)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    result = _run(root, "--stack", stack, "--apply")
    assert result.returncode == 0, result.stderr
    after_first = _tree(root)
    profile = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    assert "done: bash scripts/check.sh\n" in profile
    assert "tt-scaffold: set profile done: bash scripts/check.sh" in result.stdout
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "- Done command: `bash scripts/check.sh`. It passes" in agents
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

    # python-uv's own command would download pytest: run its test with ours.
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", smoke]
    if stack == "node":
        command = [find_sh(), "scripts/check.sh"]
    if stack != "node" or shutil.which("npm"):
        done = subprocess.run(
            command, cwd=root, capture_output=True, text=True, check=False
        )
        assert done.returncode == 0, done.stdout + done.stderr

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


def test_state_folder_ignored_but_friction_kept(tmp_path: Path) -> None:
    """Q3 (b) of onboarding-v2: every personal state file stays out of git,
    a future one included, and the shared friction log stays in. A plain
    `.tientien/state/` would hide friction.md too: git cannot re-include a
    file under an ignored folder."""
    root = _project(tmp_path)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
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
    assert ignored == paths[:-1]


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
    assert _run(root, "--apply").returncode == 0
    after = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert after.startswith(text)
    assert "@AGENTS.md" in _block(after)


def test_other_claude_files_get_a_note_not_an_edit(tmp_path: Path) -> None:
    """SF2, acceptance 3: with one of these files Claude Code reads AGENTS.md
    only when it is imported, and an import resolves from the file's folder."""
    root = _project(tmp_path)
    nested, local = root / ".claude/CLAUDE.md", root / "CLAUDE.local.md"
    nested.parent.mkdir()

    def notes(path: Path, text: str, *args: str) -> list[str]:
        path.write_bytes(text.encode())
        result = _run(root, *args)
        assert result.returncode == 0, result.stderr
        assert path.read_bytes() == text.encode()
        assert not (root / "CLAUDE.md").exists()
        lines = result.stdout.splitlines()
        return [line for line in lines if line.startswith("tt-scaffold: note: ")]

    # `@AGENTS.md` here means .claude/AGENTS.md: not an import of ours
    (note,) = notes(nested, "Use tabs.\n@AGENTS.md\n", "--apply")
    assert ".claude/CLAUDE.md" in note and "@../AGENTS.md" in note
    assert (root / "AGENTS.md").is_file()
    assert notes(nested, "Use tabs.\n@../AGENTS.md\n") == []
    nested.unlink()
    (note,) = notes(local, "Mine.\n")
    assert "CLAUDE.local.md" in note and "@AGENTS.md" in note
    nested.write_text("Use tabs.\n", encoding="utf-8")
    assert notes(local, "@AGENTS.md\n") == []  # one import is enough


@pytest.mark.parametrize("doc", [SCAFFOLD / "AGENTS.block.md", REPO / "AGENTS.md"])
def test_agents_are_not_told_to_start_what_only_the_user_can(doc: Path) -> None:
    """AF7: with `disable-model-invocation` the host hides the skill from the
    agent, so an order to start it sends the agent looking for nothing."""
    router = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "\ndisable-model-invocation: true\n" in router, "flag gone: drop this test"
    lines = [
        line
        for line in doc.read_text(encoding="utf-8").splitlines()
        if line.startswith("- ") and "`/tientien-mode" in line
    ]
    assert len(lines) == 1 and "user" in lines[0]
    order = re.compile(
        r"^- (start|use|run|invoke|load|open)\b.*tientien-mode", re.IGNORECASE
    )
    text = doc.read_text(encoding="utf-8")
    assert not [line for line in text.splitlines() if order.match(line)]
