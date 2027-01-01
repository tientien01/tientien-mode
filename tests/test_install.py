"""install.sh copies the skill folder for hosts that read SKILL.md folders."""

import subprocess
from pathlib import Path

import pytest
from conftest import find_sh

INSTALL = Path(__file__).resolve().parents[1] / "scripts/install.sh"


def _install(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(INSTALL), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_copies_the_whole_skill(tmp_path: Path) -> None:
    result = _install("cursor", "--dest", str(tmp_path))
    assert result.returncode == 0, result.stderr
    skill = tmp_path / "tientien-mode"
    for rel in (
        "SKILL.md",
        "worker.md",
        "scripts/tt_check.sh",
        "templates/profile.yaml",
        "agents/openai.yaml",
    ):
        assert (skill / rel).is_file(), rel
    assert not list(skill.rglob("__pycache__"))
    # The router reads the skills beside it (SPEC R21, R22).
    for name in ("work-report", "explain"):
        assert (tmp_path / name / "SKILL.md").is_file(), name


def test_a_skill_of_that_name_is_not_replaced_unasked(tmp_path: Path) -> None:
    (tmp_path / "work-report").mkdir()
    (tmp_path / "work-report" / "SKILL.md").write_text("mine", encoding="utf-8")
    result = _install("codex", "--dest", str(tmp_path))
    assert result.returncode == 1
    assert "work-report exists" in result.stderr
    # An upgrade needs --force for the router; it must not take this one along.
    forced = _install("codex", "--dest", str(tmp_path), "--force")
    assert forced.returncode == 1
    assert "is not from tientien-mode" in forced.stderr
    assert (tmp_path / "work-report/SKILL.md").read_text("utf-8") == "mine"
    assert not (tmp_path / "tientien-mode").exists()


def test_the_source_is_not_copied_onto_itself(tmp_path: Path) -> None:
    clone = tmp_path / "clone"
    for name in ("tientien-mode", "work-report"):
        (clone / "skills" / name).mkdir(parents=True)
        (clone / "skills" / name / "SKILL.md").write_text("tientien-mode\n", "utf-8")
    (clone / "scripts").mkdir()
    script = clone / "scripts/install.sh"
    script.write_bytes(INSTALL.read_bytes())
    result = subprocess.run(
        [find_sh(), str(script), "codex", "--dest", str(clone / "skills"), "--force"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 2, result.stdout
    assert (clone / "skills/tientien-mode/SKILL.md").is_file()


def test_refuses_to_overwrite_without_force(tmp_path: Path) -> None:
    assert _install("codex", "--dest", str(tmp_path)).returncode == 0
    (tmp_path / "tientien-mode" / "local.txt").write_text("mine", encoding="utf-8")
    second = _install("codex", "--dest", str(tmp_path))
    assert second.returncode == 1
    assert "--force" in second.stderr
    assert (tmp_path / "tientien-mode" / "local.txt").is_file()


def test_force_replaces_the_copy(tmp_path: Path) -> None:
    assert _install("codex", "--dest", str(tmp_path)).returncode == 0
    (tmp_path / "tientien-mode" / "stale.txt").write_text("old", encoding="utf-8")
    assert _install("codex", "--dest", str(tmp_path), "--force").returncode == 0
    assert not (tmp_path / "tientien-mode" / "stale.txt").exists()
    assert (tmp_path / "tientien-mode" / "SKILL.md").is_file()


# The line of the skill as 0.9.0 shipped it.
OURS = "Start from `templates/milestone-report.md` in the folder of tientien-mode, beside\n"


def _old_report_skill(folder: Path, text: str) -> Path:
    old = folder / "milestone-report"
    old.mkdir()
    (old / "SKILL.md").write_text(text, encoding="utf-8")
    return old


def test_force_takes_our_old_report_skill_away(tmp_path: Path) -> None:
    """It became `work-report`; the old one asks for a template that is gone."""
    assert _install("codex", "--dest", str(tmp_path)).returncode == 0
    old = _old_report_skill(tmp_path, OURS)
    forced = _install("codex", "--dest", str(tmp_path), "--force")
    assert forced.returncode == 0, forced.stderr
    assert not old.exists()
    assert "milestone-report" in forced.stdout


@pytest.mark.parametrize(
    ("text", "more"),
    [
        ("mine\n", ""),
        ("Mine. Works beside tientien-mode.\n", ""),
        (OURS, "my-notes.md"),
    ],
)
def test_a_report_skill_that_is_not_ours_is_named_and_kept(
    tmp_path: Path, text: str, more: str
) -> None:
    """Found in review: a skill that only speaks of tientien-mode was deleted."""
    old = _old_report_skill(tmp_path, text)
    if more:
        (old / more).write_text("x", encoding="utf-8")
    for force in ([], ["--force"]):
        done = _install("codex", "--dest", str(tmp_path), *force)
        assert done.returncode == 0, done.stderr
        assert (old / "SKILL.md").read_text("utf-8") == text
        assert "milestone-report" in done.stdout
