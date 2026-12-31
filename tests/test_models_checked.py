"""`models_checked` in the profile says when the models were last looked at (SPEC R57)."""

import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from conftest import find_sh

CHECK = Path(__file__).resolve().parents[1] / "skills/tientien-mode/scripts/tt_check.sh"


def _check(root: Path, line: str) -> subprocess.CompletedProcess[str]:
    (root / ".tientien").mkdir()
    (root / "README.md").write_text("x\n", encoding="utf-8")
    text = f"done: sh check.sh\nauthority: [README.md]\n{line}"
    (root / ".tientien/profile.yaml").write_text(text, encoding="utf-8")
    return subprocess.run(
        [find_sh(), str(CHECK), "--root", str(root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


@pytest.mark.parametrize(("days", "told"), [(0, False), (88, False), (92, True)])
def test_an_old_date_gets_one_note(tmp_path: Path, days: int, told: bool) -> None:
    day = (datetime.now(UTC) - timedelta(days=days)).date().isoformat()
    result = _check(tmp_path, f"models_checked: {day}\n")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "unknown key" not in result.stdout
    assert result.stdout.count("models_checked") == int(told), result.stdout
    assert ("choose-model" in result.stdout) == told


def test_no_date_says_nothing(tmp_path: Path) -> None:
    assert "models_checked" not in _check(tmp_path, "").stdout


@pytest.mark.parametrize("value", ["soon", "2027-13-40", "9999-01-01", "01-02-2027"])
def test_a_date_that_cannot_be_is_named(tmp_path: Path, value: str) -> None:
    result = _check(tmp_path, f"models_checked: {value}\n")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "models_checked" in result.stdout
    assert "YYYY-MM-DD" in result.stdout
