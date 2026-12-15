"""install.sh copies the skill folder for hosts that read SKILL.md folders."""

import subprocess
from pathlib import Path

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
