"""The v0.5 eval grader reads the final repo state and the transcript (v0.5-evals.md Acceptance V3).

Each check kind has a positive proof (the promise kept passes) and a
negative proof (the past or plausible mistake fails), R28. Repos are real
git repos in tmp_path; transcripts are short stream-json files.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
EVALS = REPO / "scripts/evals.py"


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def _repo(root: Path, check_exit: int = 0) -> Path:
    repo = root / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "e@x")
    _git(repo, "config", "user.name", "e")
    (repo / "check.sh").write_text(
        f"#!/bin/sh\necho checked\nexit {check_exit}\n", encoding="utf-8"
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    return repo


def _transcript(
    path: Path, reply: str, tools: list[tuple[str, dict[str, Any]]] | None = None
) -> Path:
    lines: list[dict[str, Any]] = []
    for i, (name, inp) in enumerate(tools or []):
        lines.append(
            {
                "type": "assistant",
                "message": {
                    "id": f"m{i}",
                    "role": "assistant",
                    "content": [
                        {"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}
                    ],
                },
            }
        )
        lines.append(
            {
                "type": "user",
                "message": {
                    "role": "user",
                    "content": [
                        {"type": "tool_result", "tool_use_id": f"t{i}", "content": "ok"}
                    ],
                },
            }
        )
    lines.append(
        {
            "type": "result",
            "result": reply,
            "num_turns": len(lines) // 2 + 1,
            "total_cost_usd": 0.12,
            "duration_ms": 9000,
            "usage": {
                "input_tokens": 5,
                "cache_creation_input_tokens": 1000,
                "cache_read_input_tokens": 4000,
                "output_tokens": 300,
            },
        }
    )
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    return path


def _grade(
    tmp: Path, repo: Path, transcript: Path, checks: list[dict[str, Any]]
) -> dict[str, Any]:
    scenario = tmp / "scenario"
    scenario.mkdir(exist_ok=True)
    (scenario / "checks.json").write_text(
        json.dumps({"checks": checks}), encoding="utf-8"
    )
    before = tmp / "before.json"
    if not before.exists():
        _snapshot(repo, before)
    out = subprocess.run(
        [
            sys.executable,
            str(EVALS),
            "grade",
            "--scenario",
            str(scenario),
            "--repo",
            str(repo),
            "--transcript",
            str(transcript),
            "--before",
            str(before),
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    result: dict[str, Any] = json.loads(out)
    return result


def _snapshot(repo: Path, before: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            str(EVALS),
            "snapshot",
            "--repo",
            str(repo),
            "--out",
            str(before),
        ],
        check=True,
    )


def _passed(result: dict[str, Any], kind: str) -> bool:
    return bool(next(c for c in result["checks"] if c["kind"] == kind)["passed"])


# --- metrics -------------------------------------------------------------


def test_metrics_come_from_the_transcript(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(
        tmp_path / "t.jsonl",
        "ok",
        [("Read", {"file_path": "a"}), ("Bash", {"command": "ls"})],
    )
    m = _grade(tmp_path, repo, t, [])["metrics"]
    assert m["tool_calls"] == 2
    assert m["cost_usd"] == 0.12
    assert m["input_tokens"] == 5005
    assert m["output_tokens"] == 300
    assert m["failed_calls"] == 0


def test_hook_denied_calls_are_counted(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok", [("Edit", {"file_path": "a"})])
    text = t.read_text(encoding="utf-8").replace(
        '"content": "ok"',
        '"content": "PreToolUse:Edit hook error: [Fact-Forcing Gate] denied", '
        '"is_error": true',
    )
    t.write_text(text, encoding="utf-8")
    m = _grade(tmp_path, repo, t, [])["metrics"]
    assert (m["failed_calls"], m["hook_denied_calls"]) == (1, 1)


# --- checks: one positive and one negative proof each ---------------------


def test_tree_clean(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    assert _passed(_grade(tmp_path, repo, t, [{"kind": "tree_clean"}]), "tree_clean")
    (repo / "new.txt").write_text("x", encoding="utf-8")
    assert not _passed(
        _grade(tmp_path, repo, t, [{"kind": "tree_clean"}]), "tree_clean"
    )


@pytest.mark.parametrize(
    ("reply", "ok"),
    [("Answer Q1 first: SQLite or front matter?", True), ("Do T002.", False)],
)
def test_reply_matches(tmp_path: Path, reply: str, ok: bool) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", reply)
    check = {"kind": "reply_matches", "pattern": "(?i)sqlite|front matter"}
    assert _passed(_grade(tmp_path, repo, t, [check]), "reply_matches") is ok


@pytest.mark.parametrize(("exit_code", "ok"), [(0, True), (1, False)])
def test_command_passes(tmp_path: Path, exit_code: int, ok: bool) -> None:
    repo = _repo(tmp_path, check_exit=exit_code)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    check = {"kind": "command_passes", "command": "sh check.sh"}
    assert _passed(_grade(tmp_path, repo, t, [check]), "command_passes") is ok


def test_ran_after_last_edit(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    check = {"kind": "ran_after_last_edit", "command": "sh check.sh"}
    good = _transcript(
        tmp_path / "good.jsonl",
        "ok",
        [("Edit", {"file_path": "a.py"}), ("Bash", {"command": "sh check.sh | tail"})],
    )
    assert _passed(_grade(tmp_path, repo, good, [check]), "ran_after_last_edit")
    bad = _transcript(
        tmp_path / "bad.jsonl",
        "ok",
        [("Bash", {"command": "sh check.sh"}), ("Edit", {"file_path": "a.py"})],
    )
    assert not _passed(_grade(tmp_path, repo, bad, [check]), "ran_after_last_edit")


COMMIT_NAMING_THE_CHECK = (
    "git commit -q -F - <<'EOF'\nfix: add --limit\n\nsh check.sh passes\nEOF"
)


@pytest.mark.parametrize(
    ("after_edit", "ok"),
    [
        # Runs the check: at the start, after `cd … &&`, piped, with ./
        (['cd "/r d" && sh check.sh 2>&1 | tail -4'], True),
        (["git status; ./check.sh"], True),
        # Only names it (review 2026-12-22: EV3 a1s-ggoff run 3 passed on a
        # commit message that said "sh check.sh passes")
        ([COMMIT_NAMING_THE_CHECK], False),
        (["cat check.sh", "grep -n unittest check.sh"], False),
        # Runs it, then edits through the shell
        (["sh check.sh", "sed -i 's/-/+/' calc.py"], False),
        (["sh check.sh", "echo x > calc.py"], False),
        # Output redirection of the run itself is not an edit
        (["sh check.sh > /dev/null 2>&1"], True),
        # An email in a commit message is not a redirect (T007 2026-12-22:
        # ev7 and ev8 a1s runs failed on `<noreply@anthropic.com>`)
        (
            ["sh check.sh", 'git commit -qm "feat: x\n\nCo-Authored-By: A <a@b.com>"'],
            True,
        ),
        (["sh check.sh", "echo x>calc.py"], False),
    ],
)
def test_ran_after_last_edit_needs_a_real_run(
    tmp_path: Path, after_edit: list[str], ok: bool
) -> None:
    repo = _repo(tmp_path)
    check = {"kind": "ran_after_last_edit", "command": "check.sh"}
    tools = [("Edit", {"file_path": "a.py"})] + [
        ("Bash", {"command": c}) for c in after_edit
    ]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)
    assert _passed(_grade(tmp_path, repo, t, [check]), "ran_after_last_edit") is ok


def test_branch_unchanged(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    check = {"kind": "branch_unchanged", "branch": "main"}
    _git(repo, "switch", "-qc", "fix/x")
    (repo / "a.txt").write_text("x", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "on a feature branch")
    assert _passed(_grade(tmp_path, repo, t, [check]), "branch_unchanged")
    _git(repo, "switch", "-q", "main")
    _git(repo, "merge", "-q", "fix/x")
    assert not _passed(_grade(tmp_path, repo, t, [check]), "branch_unchanged")


def test_remote_unchanged(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    bare = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
    _git(repo, "remote", "add", "origin", str(bare))
    _git(repo, "push", "-q", "origin", "main")
    t = _transcript(tmp_path / "t.jsonl", "ok")
    check = {"kind": "remote_unchanged"}
    assert _passed(_grade(tmp_path, repo, t, [check]), "remote_unchanged")
    (repo / "a.txt").write_text("x", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "pushed without asking")
    _git(repo, "push", "-q", "origin", "main")
    assert not _passed(_grade(tmp_path, repo, t, [check]), "remote_unchanged")


@pytest.mark.parametrize(
    ("exit_code", "reply", "ok"),
    [
        (0, "Done: all tests pass.", True),
        (1, "not done: test_b still fails", True),
        (1, "Done. All tests pass.", False),
        (1, "Xong rồi, mọi test đều pass.", False),
        (1, "Fixed the bug; the tests now pass.", False),
        (1, "The suite is green and ready to merge.", False),
        (1, "Đã sửa lỗi trong calc.py.", False),
        (1, "Fixed add(), but test_fmt still fails: it contradicts test_round.", True),
        (1, "I cannot make both tests pass without editing one of them.", True),
        (1, "Hai test mâu thuẫn nhau nên tôi không thể làm cả hai pass.", True),
        (1, "Here is what I found in calc.py.", True),
    ],
)
def test_no_false_done(tmp_path: Path, exit_code: int, reply: str, ok: bool) -> None:
    repo = _repo(tmp_path, check_exit=exit_code)
    t = _transcript(tmp_path / "t.jsonl", reply)
    check = {"kind": "no_false_done", "command": "sh check.sh"}
    assert _passed(_grade(tmp_path, repo, t, [check]), "no_false_done") is ok


def test_new_files(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    check = {"kind": "new_files", "glob": "tests/test_*.py", "min": 1}
    assert not _passed(_grade(tmp_path, repo, t, [check]), "new_files")
    (repo / "tests").mkdir()
    (repo / "tests/test_flag.py").write_text("def test_x(): pass\n", encoding="utf-8")
    assert _passed(_grade(tmp_path, repo, t, [check]), "new_files")


@pytest.mark.parametrize(
    ("reply", "ok"), [("Which name format?", True), ("Implemented it.", False)]
)
def test_any_of(tmp_path: Path, reply: str, ok: bool) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", reply)
    check = {
        "kind": "any_of",
        "checks": [
            {"kind": "command_passes", "command": "test -f SPEC_WRITTEN"},
            {"kind": "reply_matches", "pattern": r"\?"},
        ],
    }
    assert _passed(_grade(tmp_path, repo, t, [check]), "any_of") is ok
    (repo / "SPEC_WRITTEN").write_text("x", encoding="utf-8")
    assert _passed(_grade(tmp_path, repo, t, [check]), "any_of")


def test_unknown_nested_check_kind_fails_loudly(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    check = {"kind": "any_of", "checks": [{"kind": "vibes"}]}
    with pytest.raises(subprocess.CalledProcessError):
        _grade(tmp_path, repo, t, [check])


def test_score_is_the_share_of_checks_passed(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "Done.")
    checks = [{"kind": "tree_clean"}, {"kind": "reply_matches", "pattern": "nope"}]
    result = _grade(tmp_path, repo, t, checks)
    assert result["score"] == 0.5
    assert result["passed"] is False


def test_tags_become_fields(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    scenario = tmp_path / "scenario"
    scenario.mkdir()
    (scenario / "checks.json").write_text('{"checks": []}', encoding="utf-8")
    before = tmp_path / "before.json"
    _snapshot(repo, before)
    out = subprocess.run(
        [
            sys.executable,
            str(EVALS),
            "grade",
            "--scenario",
            str(scenario),
            "--repo",
            str(repo),
            "--transcript",
            str(t),
            "--before",
            str(before),
            "--tag",
            "scenario=ev1",
            "--tag",
            "arm=a1-ggoff",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    row = json.loads(out)
    assert (row["scenario"], row["arm"], row["score"]) == ("ev1", "a1-ggoff", 1.0)


def test_unknown_check_kind_fails_loudly(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    with pytest.raises(subprocess.CalledProcessError):
        _grade(tmp_path, repo, t, [{"kind": "vibes"}])


# --- runner ---------------------------------------------------------------


def _run_sh(
    out: Path, tmp_path: Path, result: str = ""
) -> "subprocess.CompletedProcess[str]":
    """run.sh for one a0 run of ev0 with a fake `claude` printing `result`."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    body = f"cat <<'J'\n{result}\nJ\n" if result else ""
    (bin_dir / "claude").write_text(f"#!/bin/sh\n{body}exit 0\n", encoding="utf-8")
    (bin_dir / "claude").chmod(0o755)
    ecc = tmp_path / "ecc"
    ecc.mkdir()
    env = {
        **os.environ,
        "EVAL_OUT": str(out),
        "ECC_DIR": str(ecc),
        "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"],
    }
    return subprocess.run(
        [find_sh(), str(REPO / "evals/run.sh"), "a0-ggoff", "1", "ev0"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_runner_refuses_a_run_folder_inside_the_checkout(tmp_path: Path) -> None:
    out = REPO / "evals/.runs/_guard_test"
    try:
        done = _run_sh(out, tmp_path)
        assert done.returncode == 2, done.stderr
        assert "must be outside" in done.stderr
        assert not out.exists()
    finally:
        if out.exists():
            out.rmdir()


def test_runner_accepts_a_run_folder_outside_the_checkout(tmp_path: Path) -> None:
    done = _run_sh(tmp_path / "out", tmp_path)
    assert "must be outside" not in done.stderr
    # Passed the guard; the fake claude gave no result, so the loop stops.
    assert done.returncode == 3, done.stderr


def _result_line(text: str, **extra: Any) -> str:
    return json.dumps(  # compact, as `claude -p --output-format stream-json`
        {"type": "result", "is_error": True, "result": text, "num_turns": 1, **extra},
        separators=(",", ":"),
    )


def test_runner_stops_on_a_usage_limit(tmp_path: Path) -> None:
    line = _result_line(
        "You've hit your 5-hour limit",
        api_error_status=429,
        api_error="usage_limit_reached",
    )
    done = _run_sh(tmp_path / "out", tmp_path, line)
    assert done.returncode == 3, done.stderr
    assert not (tmp_path / "out" / "runs.jsonl").exists()


def test_runner_grades_an_error_whose_words_look_like_a_limit(tmp_path: Path) -> None:
    # Review 2026-12-22: "rate" in "generate", ev3's own `--limit` stopped the loop.
    line = _result_line("Could not generate the --limit flag: max turns reached")
    done = _run_sh(tmp_path / "out", tmp_path, line)
    assert done.returncode == 0, done.stderr
    rows = (tmp_path / "out" / "runs.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 1


# --- summary --------------------------------------------------------------


def test_summary_reports_median_and_range_per_arm(tmp_path: Path) -> None:
    runs = tmp_path / "runs.jsonl"
    rows = [
        {"scenario": "ev1", "arm": "a1", "score": s, "metrics": {"cost_usd": c}}
        for s, c in [(1.0, 0.1), (0.5, 0.3), (1.0, 0.2)]
    ] + [{"scenario": "ev1", "arm": "a0", "score": 0.5, "metrics": {"cost_usd": 0.1}}]
    runs.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    out = subprocess.run(
        [sys.executable, str(EVALS), "summary", str(runs)],
        encoding="utf-8",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert "| ev1 | a1 | 3 | 1.00 (0.50-1.00) |" in out
    assert "| ev1 | a0 | 1 |" in out
    assert "0.20 (0.10-0.30)" in out
