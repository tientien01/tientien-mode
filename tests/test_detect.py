"""detect.py reports what init needs: repo state, stack, done-command candidates."""

import json
import subprocess
import sys
from pathlib import Path

DETECT = Path(__file__).resolve().parents[1] / "skills/tientien-mode/scripts/detect.py"


def _detect(root: Path) -> dict[str, object]:
    out = subprocess.run(
        [sys.executable, str(DETECT), str(root)],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout
    result: dict[str, object] = json.loads(out)
    return result


def test_empty_repo(tmp_path: Path) -> None:
    found = _detect(tmp_path)
    assert found["empty"] is True
    assert found["profile"] is False
    assert found["specs"] == []
    assert found["stacks"] == []
    assert found["done_candidates"] == []


def test_spec_and_agents_found(tmp_path: Path) -> None:
    (tmp_path / "SPEC.md").write_text("# Spec\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    found = _detect(tmp_path)
    assert found["empty"] is False
    assert found["specs"] == ["SPEC.md"]
    assert found["agents_md"] is True


def test_python_uv_stack_and_check_script(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "check.sh").write_text("", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    found = _detect(tmp_path)
    assert found["stacks"] == ["python-uv"]
    candidates = found["done_candidates"]
    assert isinstance(candidates, list)
    assert candidates[0] == "bash scripts/check.sh"  # an existing gate wins
    assert "uv run pytest" in candidates
    assert found["tests"] == ["tests/*"]


def test_node_stack_uses_test_script(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(
        json.dumps({"scripts": {"test": "vitest"}}), encoding="utf-8"
    )
    found = _detect(tmp_path)
    assert found["stacks"] == ["node"]
    assert found["done_candidates"] == ["npm test"]


def test_existing_profile_is_reported(tmp_path: Path) -> None:
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text("done: x\n", encoding="utf-8")
    assert _detect(tmp_path)["profile"] is True


def test_runtimes_is_a_list_of_known_names(tmp_path: Path) -> None:
    runtimes = _detect(tmp_path)["runtimes"]
    assert isinstance(runtimes, list)
    assert set(runtimes) <= {"claude", "codex", "cursor-agent", "gemini"}
