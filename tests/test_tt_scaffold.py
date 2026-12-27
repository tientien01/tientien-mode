"""tt_scaffold.sh writes the base scaffold (SPEC R15, R16, acceptance A6)."""

import hashlib
import os
import re
import subprocess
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


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(SCRIPT), "--root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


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
    assert "set profile done: sh scripts/check.sh" in result.stdout
    assert result.stdout.rstrip().endswith(
        "rerun with --apply after the user says yes)"
    )
    assert _tree(root) == before


def test_apply_writes_a_working_project(tmp_path: Path) -> None:
    root = _project(tmp_path)
    result = _run(root, "--apply")
    assert result.returncode == 0, result.stderr
    for rel in (
        "AGENTS.md",
        "CLAUDE.md",
        "docs/README.md",
        "docs/decisions/README.md",
        "docs/plans/active/README.md",
        "docs/plans/completed/README.md",
        "README.md",
        ".gitignore",
        ".gitattributes",
        "scripts/check.sh",
        "tests/smoke.sh",
    ):
        assert (root / rel).is_file(), rel
    profile = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    assert "done: sh scripts/check.sh\n" in profile
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert len(_block(agents)) <= 15  # SPEC R15
    assert "`sh scripts/check.sh`" in agents
    assert "`SPEC.md`, `AGENTS.md`" in agents
    assert "@AGENTS.md" in (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "- `SPEC.md`: authority" in (root / "docs/README.md").read_text("utf-8")
    assert (root / "README.md").read_text(encoding="utf-8").startswith("# Demo App\n")
    attributes = (root / ".gitattributes").read_text(encoding="utf-8")
    assert "*.sh text eol=lf" in attributes  # found by the A1 acceptance run
    done = subprocess.run(
        [find_sh(), "scripts/check.sh"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr  # the done command passes
    check = subprocess.run(
        [find_sh(), str(CHECK), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert check.returncode == 0, check.stdout + check.stderr


def test_second_apply_changes_nothing(tmp_path: Path) -> None:
    """A6: running onboarding twice creates no duplicates, changes nothing."""
    root = _project(tmp_path)
    assert _run(root, "--apply").returncode == 0
    after_first = _tree(root)
    second = _run(root, "--apply")
    assert second.returncode == 0, second.stderr
    assert second.stdout.rstrip().endswith("tt-scaffold: nothing to change")
    assert _tree(root) == after_first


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
    (root / ".gitignore").write_text(".env*\r\nbuild/", encoding="utf-8")
    result = _run(root, "--apply")
    assert "keep README.md (exists)" in result.stdout
    assert (root / "README.md").read_text(encoding="utf-8") == "# Mine\n"
    ignore = (root / ".gitignore").read_text(encoding="utf-8")
    assert ignore.count(".env*") == 1  # CRLF line still counts as present
    assert ignore.endswith(
        "build/\n.env\n.env.*\n!.env.example\n.tientien/state/*\n"
        "!.tientien/state/friction.md\n"
    )


def test_env_secrets_ignored_and_example_kept(tmp_path: Path) -> None:
    """`.env` files stay out of git, `.env.example` stays in (positive and
    negative proof, R28; github/gitignore's Node template does the same)."""
    root = _project(tmp_path)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    assert _run(root, "--apply").returncode == 0
    for name in (".env", ".env.local", ".env.production", ".env.example"):
        (root / name).write_text("X=1\n", encoding="utf-8")
    ignored = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "check-ignore",
            ".env",
            ".env.local",
            ".env.production",
            ".env.example",
        ],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    assert ignored == [".env", ".env.local", ".env.production"]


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
    result = _run(root, "--apply")
    assert "set profile done" not in result.stdout
    assert "done: make check\n" in profile.read_text(encoding="utf-8")
    assert "`make check`" in (root / "AGENTS.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("stack", "files"),
    [
        ("python-uv", ["pyproject.toml", "tests/test_smoke.py", "scripts/check.sh"]),
        ("node", ["package.json", "tests/smoke.test.js", "scripts/check.sh"]),
    ],
)
def test_stack_adapters(tmp_path: Path, stack: str, files: list[str]) -> None:
    root = _project(tmp_path)
    result = _run(root, "--stack", stack, "--apply")
    assert result.returncode == 0, result.stderr
    for rel in files:
        assert (root / rel).is_file(), rel
    package = (root / files[0]).read_text(encoding="utf-8")
    assert "demo-app" in package  # slug of `project: Demo App`
    profile = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    assert "done: bash scripts/check.sh\n" in profile


def test_unknown_stack_is_one_line(tmp_path: Path) -> None:
    result = _run(_project(tmp_path), "--stack", "cobol")
    assert result.returncode == 2
    assert "unknown stack `cobol`" in result.stderr


def test_manifests_and_payload_match() -> None:
    """R15: the manifest and the shipped files stay in sync."""
    listed: set[Path] = set()
    for manifest in SCAFFOLD.rglob("manifest.txt"):
        for line in manifest.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if not parts or parts[0].startswith("#") or parts[0] == "done":
                continue
            assert parts[0] in ("create", "block", "line"), line
            source = manifest.parent / parts[1]
            assert source.is_file(), f"{manifest}: {parts[1]} missing"
            listed.add(source)
    payload = {
        p for p in SCAFFOLD.rglob("*") if p.is_file() and p.name != "manifest.txt"
    }
    assert payload == listed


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
    ignored = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "--no-index"]
        + [f".tientien/state/{n}" for n in names],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    assert ignored == [f".tientien/state/{n}" for n in names[:-1]]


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
    assert second.stdout.rstrip().endswith("tt-scaffold: nothing to change")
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
