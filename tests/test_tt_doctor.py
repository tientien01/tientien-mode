"""tt-doctor (dev tooling) passes on this repo and on a clean fixture, and fails
on planted breaks. A user's project checks live in test_tt_check.py."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
DOCTOR = REPO / "scripts/doctor.py"

PROFILE = """\
language: {chat: vi, files: en}
authority: [AGENTS.md]
done: make check
plans: plans
bricks: []
project_terms: [acme]
"""
CATALOG = """\
bricks:
  ecc: {names: ["ecc:"]}
  codex: {names: ["codex:", "/codex:"], second_model: true}
hosts:
  claude-code: ["isolation:"]
  codex: ["codex exec"]
runtimes:
  codex: {provider: openai}
capabilities:
  explore:
    - {brick: ecc, use: "ecc:code-explorer", start: model}
"""


def _run(root: Path, skill: Path | None = None) -> subprocess.CompletedProcess[str]:
    args = [sys.executable, str(DOCTOR), str(root)]
    if skill:
        args += ["--skill", str(skill)]
    return subprocess.run(
        args, check=False, capture_output=True, text=True, encoding="utf-8"
    )


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _fixture(tmp: Path) -> tuple[Path, Path]:
    skill = tmp / "skill"
    _write(skill / "SKILL.md", "Read `core/principles.md`; route `cap:explore`.\n")
    _write(skill / "worker.md", "Brief.\n")
    _write(skill / "core" / "principles.md", "Log to `.tientien/state/f.md`.\n")
    _write(skill / "catalog" / "bricks.yaml", CATALOG)
    _write(tmp / ".tientien" / "state" / "f.md", "")
    _write(tmp / ".tientien" / "profile.yaml", PROFILE)
    return tmp, skill


def test_this_repo_is_healthy() -> None:
    result = _run(REPO)
    assert result.returncode == 0, result.stdout + result.stderr


def test_clean_fixture_passes(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(
        skill / "adapters" / "hosts" / "claude-code.md", "Use isolation: worktree.\n"
    )
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


def test_no_profile_still_checks_the_skill(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    (root / ".tientien/profile.yaml").unlink()
    assert _run(root, skill).returncode == 0  # `.tientien/` refs not checked
    _write(skill / "core" / "principles.md", "Push to `main`.\n")
    result = _run(root, skill)
    assert result.returncode == 1
    assert "SPEC R8" in result.stdout


@pytest.mark.parametrize(
    ("break_it", "message"),
    [
        (lambda r, s: (s / "SKILL.md").write_text("x\n" * 101), "101 lines"),
        (lambda r, s: (s / "core" / "principles.md").unlink(), "core/principles.md"),
        (lambda r, s: (r / ".tientien/state/f.md").unlink(), ".tientien/state/f.md"),
        (lambda r, s: (s / "worker.md").write_text("Run acme."), "term `acme`"),
        (lambda r, s: (s / "worker.md").unlink(), "missing `worker.md`"),
        (lambda r, s: _write(s / "scripts" / "x.py", ""), "SPEC R54"),
    ],
)
def test_planted_break_fails(
    tmp_path: Path, break_it: Callable[[Path, Path], object], message: str
) -> None:
    root, skill = _fixture(tmp_path)
    break_it(root, skill)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


@pytest.mark.parametrize(
    ("rel", "text", "message"),
    [
        ("core/principles.md", "Use `ecc:orch-x`.\n", "brick name `ecc:`"),
        ("playbooks/ship.md", "Type /codex:review.\n", "brick name `/codex:`"),
        ("references/agents.md", "Set isolation: worktree.\n", "host term"),
        ("SKILL.md", "Route `cap:nope`.\n", "unknown capability `nope`"),
        (
            "catalog/bricks.yaml",
            CATALOG + "  plan:\n    - {brick: zzz, use: z}\n",
            "unknown brick `zzz`",
        ),
    ],
)
def test_engine_leak_fails(tmp_path: Path, rel: str, text: str, message: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


def test_capability_without_catalog_fails(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    (skill / "catalog" / "bricks.yaml").unlink()
    result = _run(root, skill)
    assert result.returncode == 1
    assert "unknown capability `explore`" in result.stdout


# SPEC R40: each check has a positive proof (a correct case passes) and a
# negative proof (the past mistake fails with a message naming the rule).


@pytest.mark.parametrize(
    ("rel", "text"),
    [
        ("core/autonomy.md", "The Lead runs in the main thread.\n"),
        ("core/autonomy.md", "Never commit on the default branch; read it from git.\n"),
        ("adapters/hosts/claude-code.md", "Use isolation: worktree.\n"),  # own host
        # a runtime's terms in its provider's second-model adapter (R34)
        ("adapters/second-model/openai.md", "Never a bare codex exec.\n"),
        ("references/agents.md", "Ask the user before sending diffs.\n"),
    ],
)
def test_r40_correct_text_passes(tmp_path: Path, rel: str, text: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("rel", "text", "message"),
    [  # each line is a real past mistake from the 2026-12-10 review (D1, D4)
        ("core/autonomy.md", "Never commit to `main`; branch first.\n", "SPEC R8"),
        (
            "catalog/bricks.yaml",
            CATALOG
            + '  review:\n    - {brick: codex, use: "/codex:review --base main",'
            " start: user}\n",
            "default branch written as `--base main`",
        ),
        ("playbooks/ship.md", "6. On a new branch from master: move it.\n", "SPEC R8"),
        (
            "adapters/second-model/openai.md",
            "The user approved sending this repo's diffs to OpenAI.\n",
            "one user's consent",
        ),
        ("references/windows.md", "Logs live in C:\\Users\\tien\\logs.\n", "SPEC P2"),
        (
            "adapters/second-model/openai.md",
            "Set isolation: worktree.\n",
            "outside the `claude-code`",
        ),
        # R34: a flat adapters/<host>.md is no longer any host's adapter
        ("adapters/codex.md", "Run codex exec.\n", "outside the `codex`"),
        (
            "catalog/bricks.yaml",
            CATALOG + '  rescue:\n    - {brick: codex, use: "codex:r", start: model}\n',
            "SPEC R18",
        ),
    ],
)
def test_r40_past_mistake_fails(
    tmp_path: Path, rel: str, text: str, message: str
) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


def test_second_model_with_start_ask_passes(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(
        skill / "catalog" / "bricks.yaml",
        CATALOG + '  rescue:\n    - {brick: codex, use: "codex:r", start: ask}\n',
    )
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


def test_invalid_catalog_yaml_is_one_line(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", "bricks: [unclosed\n")
    result = _run(root, skill)
    assert result.returncode == 2
    assert result.stderr.startswith("tt-doctor: ")
    assert "invalid YAML line" in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1
