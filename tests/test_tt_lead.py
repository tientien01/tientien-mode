"""tt_lead: which session leads the work (SPEC R14). A mark, not a lock."""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from conftest import find_sh, loose_mkdir

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tientien-mode/scripts/tt_lead.sh"


def _git(root: Path, *args: str) -> None:
    who = ["-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", *who, *args], cwd=root, check=True, capture_output=True)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    root = tmp_path / "a repo"
    (root / ".tientien").mkdir(parents=True)
    (root / ".tientien/profile.yaml").write_text("mode: solo\n", encoding="utf-8")
    (root / "src").mkdir()
    (root / "src/x.txt").write_text("x\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "feat/x")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")
    return root


def _lead(cwd: Path, *args: str, worker: bool = False) -> tuple[int, str]:
    env = {k: v for k, v in os.environ.items() if k != "TT_WORKER"}
    if worker:
        env["TT_WORKER"] = "1"
    result = subprocess.run(
        [find_sh(), str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )
    return result.returncode, result.stdout + result.stderr


def _take(cwd: Path, host: str, session: str, *args: str) -> tuple[int, str]:
    return _lead(cwd, "take", "--host", host, "--session", session, *args)


def _mark(root: Path) -> Path:
    return root / ".tientien/state/lead"


def test_take_show_release(root: Path) -> None:
    assert _lead(root, "show", "--session", "s1") == (0, "tt-lead: none\n")
    plan = "docs/plans/active/x y.md"
    code, said = _take(root, "claude-code", "s1", "--plan", plan)
    assert (code, said) == (0, "tt-lead: this session leads\n")
    lines = _mark(root).read_text(encoding="utf-8").splitlines()
    assert lines[:4] == [
        "host: claude-code",
        "session: s1",
        "branch: feat/x",
        f"plan: {plan}",
    ]
    assert lines[4].startswith("since: 20")
    assert len(lines) == 5
    code, said = _lead(root, "show", "--session", "s1")
    assert code == 0
    assert said.startswith("tt-lead: this session leads")
    assert _lead(root, "release", "--session", "s1") == (0, "tt-lead: released\n")
    assert not _mark(root).exists()
    assert _lead(root, "release", "--session", "s1")[0] == 0  # twice is fine


def test_another_session_is_told_and_changes_nothing(root: Path) -> None:
    _take(root, "codex", "s1", "--plan", "p.md")
    before = _mark(root).read_bytes()
    for args in (["show"], ["show", "--session", "s2"]):
        code, said = _lead(root, *args)
        assert code == 1
        for part in ("another session leads", "codex", "s1", "feat/x", "p.md"):
            assert part in said
        assert said.count("\n") == 1  # one line, for the start of a session
    code, said = _take(root, "claude-code", "s2")
    assert code == 1
    assert "another session leads" in said
    assert "ask the user" in said
    code, said = _lead(root, "release", "--session", "s2")
    assert code == 1
    assert _mark(root).read_bytes() == before


def test_taking_over_names_the_one_it_replaces(root: Path) -> None:
    """After the user's yes. The yes was about s1, so it does not cover s9."""
    _take(root, "codex", "s1")
    code, _ = _take(root, "claude-code", "s2", "--over", "s9")
    assert code == 1
    assert "session: s1" in _mark(root).read_text(encoding="utf-8")
    code, _ = _take(root, "claude-code", "s2", "--over", "s1")
    assert code == 0
    assert "session: s2" in _mark(root).read_text(encoding="utf-8")
    # released meanwhile: nobody is in the way
    _lead(root, "release", "--session", "s2")
    assert _take(root, "codex", "s3", "--over", "s2")[0] == 0


def test_taking_it_again_updates_the_plan(root: Path) -> None:
    _take(root, "codex", "s1", "--plan", "old.md")
    _git(root, "switch", "-q", "-c", "feat/y")
    assert _take(root, "codex", "s1", "--plan", "new.md")[0] == 0
    text = _mark(root).read_text(encoding="utf-8")
    assert "plan: new.md" in text
    assert "branch: feat/y" in text


@pytest.mark.parametrize("over", [[], ["--over", "old"]])
@pytest.mark.parametrize("loose", [False, True])
def test_of_many_at_once_one_leads(
    root: Path,
    over: list[str],
    loose: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if loose:
        monkeypatch.setenv("PATH", loose_mkdir(tmp_path / "bin"))
    if over:
        _take(root, "codex", "old")
    names = [f"s{i}" for i in range(6)]
    with ThreadPoolExecutor(6) as pool:
        ended = list(pool.map(lambda s: _take(root, "codex", s, *over), names))
    codes = [code for code, _ in ended]
    assert sorted(codes) == [0, 1, 1, 1, 1, 1], ended  # with what each one said (D57)
    winner = names[codes.index(0)]
    assert f"session: {winner}\n" in _mark(root).read_text(encoding="utf-8")
    left = [p.name for p in _mark(root).parent.iterdir()]
    assert left == ["lead"]  # no temporary file stays


def test_one_mark_for_all_folders_of_the_repository(root: Path) -> None:
    tree = root.parent / "wt"
    _git(root, "worktree", "add", "-q", str(tree), "-b", "part")
    assert _take(root / "src", "codex", "s1")[0] == 0
    assert _mark(root).exists()
    assert not (root / "src/.tientien").exists()
    code, said = _lead(tree, "show", "--session", "s2")
    assert code == 1
    assert "s1" in said
    elsewhere = root.parent
    assert _lead(elsewhere, "show", "--session", "s2", "--root", str(root))[0] == 1


@pytest.mark.parametrize(
    "args",
    [
        ["take", "--session", "s1"],
        ["take", "--host", "codex"],
        ["take", "--host", "codex", "--session", "a\nhost: x"],
        ["release"],
        ["steal"],
        [],
    ],
)
def test_bad_input_is_one_line_and_writes_nothing(root: Path, args: list[str]) -> None:
    code, said = _lead(root, *args)
    assert code == 2
    assert said.startswith("tt-lead: ")
    assert said.count("\n") == 1
    assert not _mark(root).exists()


def test_a_worker_never_leads(root: Path) -> None:
    code, said = _lead(root, "take", "--host", "codex", "--session", "w", worker=True)
    assert code == 2
    assert "worker" in said
    assert not _mark(root).exists()
    _take(root, "codex", "s1")
    code, said = _lead(root, "release", "--session", "s1", worker=True)
    assert code == 2
    assert _mark(root).exists()


def test_a_project_without_the_mode_gets_no_folder(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    assert _take(tmp_path, "codex", "s1")[0] == 2
    assert not (tmp_path / ".tientien").exists()


def test_a_broken_mark_counts_as_another_session(root: Path) -> None:
    """Unreadable is not free: the user decides."""
    _mark(root).parent.mkdir()
    _mark(root).write_text("", encoding="utf-8")
    assert _lead(root, "show", "--session", "s1")[0] == 1
    assert _take(root, "codex", "s1")[0] == 1
    assert _take(root, "codex", "s1", "--over", "unknown")[0] == 0
