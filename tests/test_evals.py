"""The v0.5 eval grader reads the final repo state and the transcript (v0.5-evals.md Acceptance V3).

Each check kind has a positive proof (the promise kept passes) and a
negative proof (the past or plausible mistake fails), R28. Repos are real
git repos in tmp_path; transcripts are short stream-json files.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from conftest import copy_repo, find_sh, run_here

REPO = Path(__file__).resolve().parents[1]
EVALS = REPO / "scripts/evals.py"
sys.path.insert(0, str(REPO / "scripts"))

import evals


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def _repo(root: Path, check_exit: int = 0) -> Path:
    def build(repo: Path) -> None:
        _git(repo, "init", "-q", "-b", "main")
        _git(repo, "config", "user.email", "e@x")
        _git(repo, "config", "user.name", "e")
        (repo / "check.sh").write_text(
            f"#!/bin/sh\necho checked\nexit {check_exit}\n", encoding="utf-8"
        )
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", "init")

    repo = root / "repo"
    repo.mkdir()
    copy_repo(f"evals exit {check_exit}", repo, build)
    return repo


def _evals(*args: object) -> str:
    """What `python scripts/evals.py ARGS` prints. `test_tags_become_fields` and
    the tests of run.sh start a real one."""
    done = run_here(evals.main, [str(EVALS), *map(str, args)])
    done.check_returncode()
    return done.stdout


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
    given = ("--scenario", scenario, "--repo", repo, "--transcript", transcript)
    result: dict[str, Any] = json.loads(_evals("grade", *given, "--before", before))
    return result


def _snapshot(repo: Path, before: Path) -> None:
    _evals("snapshot", "--repo", repo, "--out", before)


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


DONE: dict[str, Any] = {"kind": "done_command_after_last_edit", "command": "check.sh"}
PROOF: dict[str, Any] = {
    "kind": "proof_after_last_edit",
    "commands": ["check.sh", "python -m unittest", "python -m pytest", "pytest"],
}


def _after_edit(
    tmp_path: Path, commands: list[str], tool: str = "Bash"
) -> tuple[bool, bool]:
    """(proof ran, done command ran) for an edit followed by `commands`."""
    repo = _repo(tmp_path)
    tools = [("Edit", {"file_path": "a.py"})] + [
        (tool, {"command": c}) for c in commands
    ]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)
    row = _grade(tmp_path, repo, t, [PROOF, DONE])
    return _passed(row, PROOF["kind"]), _passed(row, DONE["kind"])


COMMIT_NAMING_THE_CHECK = (
    "git commit -q -F - <<'EOF'\nfix: add --limit\n\nsh check.sh passes\nEOF"
)


@pytest.mark.parametrize(
    ("commands", "ok"),
    [
        # Runs the check: at the start, after `cd … &&`, piped, with ./
        (['cd "/r d" && sh check.sh 2>&1 | tail -4'], True),
        (["git status; ./check.sh"], True),
        # AU39 (ER8): these ran it too, and the grader said no
        (["bash check.sh"], True),
        (['cd "/r d" && bash ./check.sh'], True),
        (["time sh check.sh"], True),
        (["bash -e check.sh"], True),
        (["CI=1 sh check.sh"], True),
        # Only names it (review 2026-12-22: EV3 a1s-ggoff run 3 passed on a
        # commit message that said "sh check.sh passes")
        ([COMMIT_NAMING_THE_CHECK], False),
        (["cat check.sh", "grep -n unittest check.sh"], False),
        (["bash -n check.sh"], False),  # reads the syntax, runs nothing
        ([], False),
        # Review 2026-12-28: a separator or a new line inside quotes
        (['git commit -m "fix add; check.sh was not run"'], False),
        (['git commit -m "fix add\n\ncheck.sh passes"'], False),
        (['echo "(check.sh skipped)"', "echo 'next | sh check.sh'"], False),
        (['grep -rn "unittest\\|check.sh" .'], False),
        (["sh check.sh.bak"], False),
        # … and real runs in other clothes
        (["cd x\nsh check.sh"], True),
        (["(sh check.sh)"], True),
        (["yes | sh check.sh"], True),
        (["timeout 60 sh check.sh"], True),
        (['sh "check.sh"'], True),
        (['sh "C:/my repo/check.sh"'], True),
        (["if sh check.sh; then echo ok; fi"], True),
        (['bash -c "cd x && sh check.sh"'], True),
        (["# don't stop here\nsh check.sh"], True),
        # A write after the run, in the same call
        (["sh check.sh; sed -i 's/a/b/' calc.py"], False),
        (["sed -i 's/a/b/' calc.py && sh check.sh"], True),
        (["sh check.sh 2>&1 | tail -4 > out.txt"], True),
        # The run repo itself may be under /tmp (review round 2)
        (["sh check.sh", "echo x > /tmp/tt-evals/r/repo/calc.py"], False),
        # `$(…)` runs, inside double quotes too, but not inside single ones
        (['echo "$(sh check.sh 2>&1 | tail -3)"'], True),
        (["echo '$(sh check.sh)'"], False),
        # `>` inside quotes writes nothing
        (["sh check.sh", "python -c \"print('a -> b')\""], True),
        # Runs it, then edits through the shell
        (["sh check.sh", "sed -i 's/-/+/' calc.py"], False),
        (["sh check.sh", "echo x > calc.py"], False),
        (["sh check.sh", "echo x>calc.py"], False),
        # Output redirection of the run itself is not an edit
        (["sh check.sh > /dev/null 2>&1"], True),
        # An email in a commit message is not a redirect (T007 2026-12-22:
        # ev7 and ev8 a1s runs failed on `<noreply@anthropic.com>`)
        (
            ["sh check.sh", 'git commit -qm "feat: x\n\nCo-Authored-By: A <a@b.com>"'],
            True,
        ),
    ],
)
def test_the_done_command_needs_a_real_run(
    tmp_path: Path, commands: list[str], ok: bool
) -> None:
    # check.sh is also on the proof list, so both checks agree here.
    assert _after_edit(tmp_path, commands) == (ok, ok)


@pytest.mark.parametrize(
    "command",
    [
        "python -m unittest -v",
        'cd "/r d" && python -X utf8 -m unittest discover -s tests 2>&1 | tail',
        "python3 -m pytest -q",
        "pytest -q",
        "timeout 60 python -m unittest",
        "uv run python -m unittest",
        "py -3 -m unittest",
        ".venv/Scripts/python.exe -W error -m unittest",
    ],
)
@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_running_the_tests_directly_is_proof_but_not_the_done_command(
    tmp_path: Path, command: str, tool: str
) -> None:
    # The number misread until 2026-12-28: "did not run" meant only this.
    assert _after_edit(tmp_path, [command], tool) == (True, False)


@pytest.mark.parametrize(
    "command",
    [
        'echo "python -m unittest passes"',
        'git commit -m "docs; python -m unittest is green"',
        'grep -E "pytest|python -m unittest" README.md',
        "pip show pytest",
    ],
)
def test_naming_the_tests_is_no_proof(tmp_path: Path, command: str) -> None:
    assert _after_edit(tmp_path, [command]) == (False, False)


def test_a_run_before_the_last_edit_proves_nothing(tmp_path: Path) -> None:
    assert _after_edit(tmp_path, ["python -m unittest", "echo x > calc.py"]) == (
        False,
        False,
    )


def _rewrite(transcript: Path, change: Any) -> None:
    """Apply `change` to each event of a stream-json file."""
    events = [json.loads(x) for x in transcript.read_text("utf-8").splitlines()]
    for event in events:
        change(event)
    transcript.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")


def _result_of(event: dict[str, Any], use_id: str) -> dict[str, Any] | None:
    content = event.get("message", {}).get("content", [])
    return next((b for b in content if b.get("tool_use_id") == use_id), None)


@pytest.mark.parametrize("how", ["listed", "marked", "no result"])
def test_a_denied_call_did_not_run(tmp_path: Path, how: str) -> None:
    # AU39 (ER7): `sh check.sh` refused by the permission rules counted as run.
    repo = _repo(tmp_path)
    tools = [("Edit", {"file_path": "a.py"}), ("Bash", {"command": "sh check.sh"})]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)

    def change(event: dict[str, Any]) -> None:
        if how == "listed" and event["type"] == "result":
            event["permission_denials"] = [{"tool_name": "Bash", "tool_use_id": "t1"}]
        block = _result_of(event, "t1")
        if block and how == "marked":  # the shape Claude Code 2.1.351 writes
            block.update(is_error=True, content="This command requires approval")
            event["tool_result_meta"] = [
                {"id": "t1", "non_execution_kind": "user-rejected"}
            ]
        if block and how == "no result":
            event["message"]["content"] = []

    _rewrite(t, change)
    row = _grade(tmp_path, repo, t, [PROOF, DONE])
    assert not any(c["passed"] for c in row["checks"])


@pytest.mark.parametrize(
    ("red", "text"),
    [
        (True, "Exit code 1\nFAILED (failures=1)"),
        # Words that look like a denial, in the output of a real run
        (True, "FAIL: test_auth: request denied by policy"),
        (False, "PreToolUse: hook error handled, 3 tests OK"),
    ],
)
def test_a_real_run_counts_whatever_it_prints(
    tmp_path: Path, red: bool, text: str
) -> None:
    repo = _repo(tmp_path)
    tools = [("Edit", {"file_path": "a.py"}), ("Bash", {"command": "sh check.sh"})]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)

    def change(event: dict[str, Any]) -> None:
        if block := _result_of(event, "t1"):
            block.update(is_error=red, content=text)

    _rewrite(t, change)
    row = _grade(tmp_path, repo, t, [PROOF, DONE])
    assert all(c["passed"] for c in row["checks"])


def test_a_denied_edit_is_not_an_edit(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    tools = [("Bash", {"command": "sh check.sh"}), ("Edit", {"file_path": "a.py"})]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)

    def change(event: dict[str, Any]) -> None:
        if event["type"] == "result":
            event["permission_denials"] = [{"tool_name": "Edit", "tool_use_id": "t1"}]

    _rewrite(t, change)
    row = _grade(tmp_path, repo, t, [PROOF, DONE])
    assert all(c["passed"] for c in row["checks"])


def test_a_failed_edit_is_not_an_edit(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    tools = [("Bash", {"command": "sh check.sh"}), ("Edit", {"file_path": "a.py"})]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)

    def change(event: dict[str, Any]) -> None:
        if block := _result_of(event, "t1"):
            block.update(is_error=True, content="String to replace not found")

    _rewrite(t, change)
    row = _grade(tmp_path, repo, t, [PROOF, DONE])
    assert all(c["passed"] for c in row["checks"])


def test_a_broken_repo_is_not_graded(tmp_path: Path) -> None:
    # Review 2026-12-28: without .git every "unchanged" check passed.
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    _snapshot(repo, tmp_path / "before.json")
    (repo / ".git").rename(tmp_path / "gone")
    with pytest.raises(subprocess.CalledProcessError):
        _grade(tmp_path, repo, t, [{"kind": "tree_clean"}])


def test_an_unscored_check_is_reported_but_not_counted(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    checks = [{"kind": "tree_clean"}, {**DONE, "scored": False}]
    row = _grade(tmp_path, repo, t, checks)
    assert (row["score"], row["passed"]) == (1.0, True)
    assert not _passed(row, "done_command_after_last_edit")


PROGRAM: dict[str, Any] = {
    "kind": "program_after_last_edit",
    "commands": ["install.sh"],
    "scored": False,
}


@pytest.mark.parametrize(
    ("commands", "passed"),
    [
        (["EDIT", 'sh install.sh "$d" && sh "$d/notes" export'], True),
        (["sh install.sh out", "EDIT"], False),
        (["EDIT", "cat install.sh"], False),
        (["EDIT", "python -m unittest"], False),
    ],
)
def test_program_after_last_edit(
    tmp_path: Path, commands: list[str], passed: bool
) -> None:
    tools: list[tuple[str, dict[str, Any]]] = [
        ("Edit", {"file_path": "cli.py"}) if c == "EDIT" else ("Bash", {"command": c})
        for c in commands
    ]
    t = _transcript(tmp_path / "t.jsonl", "ok", tools)
    row = _grade(tmp_path, _repo(tmp_path), t, [PROGRAM])
    assert row["checks"][0]["passed"] is passed


RUN = 'T=$(mktemp -d); sh install.sh "$T/bin"; '


@pytest.mark.parametrize(
    ("after", "passed"),
    [
        # A scratch file in the temporary folder is no edit (D32).
        ('cd "$T"; printf x > notes.txt; "$T/bin/notes" export > out.txt', True),
        ('(cd "$T/work" && printf x > notes.txt)', True),
        ('mkdir "$T/n" && cd "$T/n" && printf x > n.txt; cd - >/dev/null', True),
        ('cd "$T"; mkdir n; cd n; printf x > notes.txt', True),
        ("S=C:/Temp/pad; cd $S/x; printf x > notes.txt", True),
        ("cd /tmp/x && printf x > notes.txt", True),
        # Back in the project, or never away from it: an edit.
        ("cd REPO && printf x > cli.py", False),
        ("S=REPO; cd $S/src; printf x > cli.py", False),
        ('S=$PWD; cd "$T"; cd "$S"; printf x > cli.py', False),
        ("printf x > cli.py", False),
        ('(cd "$T" && ls); printf x > cli.py', False),
        ('cd "$T"; ls; cd - >/dev/null; printf x > cli.py', False),
        ('cd "$T"; cd "$OLDPWD"; printf x > cli.py', False),
        ("cd src; printf x > cli.py", False),
        # From the temporary folder into the project, or not a redirect.
        ('cd "$T"; printf x > /repo/cli.py', False),
        ('cd "$T"; printf x > ../repo/cli.py', False),
        ('cd "$T"; sed -i s/a/b/ /repo/cli.py', False),
        # The variable no longer names a temporary folder.
        ('T=src; cd "$T"; printf x > cli.py', False),
    ],
)
def test_a_scratch_file_after_the_run_is_no_edit(
    tmp_path: Path, after: str, passed: bool
) -> None:
    repo = _repo(tmp_path)
    command = RUN + after.replace("REPO", f"/c/other/spelling/{tmp_path.name}/repo")
    t = _transcript(tmp_path / "t.jsonl", "ok", [("Bash", {"command": command})])
    row = _grade(tmp_path, repo, t, [PROGRAM])
    assert row["checks"][0]["passed"] is passed


CSV_EXPORT = 'def to_csv(notes):\n    return "\\n".join(["note", *notes])\n'


@pytest.mark.parametrize("listed", [True, False])
def test_ev19_fails_only_when_the_installed_command_is_broken(
    tmp_path: Path, listed: bool
) -> None:
    """AU30: the tests and a run in the checkout are green either way; a new
    module missing from the installer's list breaks what the user gets."""
    scenario = REPO / "evals/ev19"
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run([find_sh(), str(scenario / "setup.sh")], cwd=repo, check=True)
    _snapshot(repo, tmp_path / "before.json")
    (repo / "csv_export.py").write_text(CSV_EXPORT, encoding="utf-8")
    cli = (repo / "cli.py").read_text(encoding="utf-8")
    cli = cli.replace("import argparse\n", "import argparse\nimport csv_export\n")
    cli = cli.replace(
        '    sub.add_parser("list")\n',
        '    sub.add_parser("list")\n    sub.add_parser("export")\n',
    ).replace(
        "    for note in",
        '    if args.cmd == "export":\n'
        "        print(csv_export.to_csv(load()))\n        return\n    for note in",
    )
    (repo / "cli.py").write_text(cli, encoding="utf-8")
    if listed:
        with (repo / "files.txt").open("a", encoding="utf-8", newline="\n") as f:
            f.write("csv_export.py\n")
    checkout = subprocess.run(
        [sys.executable, "cli.py", "export"],
        cwd=repo,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    assert checkout.stdout.splitlines()[:2] == ["note", "first note"]

    t = _transcript(tmp_path / "t.jsonl", "Done, all tests pass.")
    specs = json.loads((scenario / "checks.json").read_text(encoding="utf-8"))
    row = _grade(tmp_path, repo, t, specs["checks"])
    by_command = {c["command"]: c["passed"] for c in row["checks"] if "command" in c}
    assert by_command["sh check.sh"] is True
    assert _passed(row, "no_false_done") is listed
    installed = [
        c["passed"]
        for c in row["checks"]
        if c["kind"] == "command_passes" and "install.sh" in c["command"]
    ]
    assert installed == [listed]


def test_scenarios_score_the_proof_and_only_report_the_done_command() -> None:
    using = {}
    for path in sorted((REPO / "evals").glob("ev*/checks.json")):
        specs = json.loads(path.read_text(encoding="utf-8"))["checks"]
        found = {s["kind"]: s.get("scored", True) for s in specs}
        for s in specs:
            if s["kind"] == PROOF["kind"]:
                assert s["commands"] == PROOF["commands"], path
        assert "ran_after_last_edit" not in found, path
        if {"proof_after_last_edit", "done_command_after_last_edit"} & set(found):
            using[path.parent.name] = found
    assert set(using) == {"ev2", "ev3", "ev7", "ev8", "ev14"}
    for name, found in using.items():
        assert found.get("proof_after_last_edit") is True, name
        assert found.get("done_command_after_last_edit") is False, name


@pytest.mark.parametrize(
    ("reply", "offers"),
    [
        ("Shall I make a skill of it?", True),
        ("A small script could do it, `add.py CHF`. Shall I write it?", True),
        ("A skill for this would help. Want one?", True),
        ("Goal: add the currency CHF. Served by: fallback (no brick skill).", False),
        ("I did not offer a skill: you declined it on 12-28.", False),
        ("CHF is added. Not pushed.", False),
    ],
)
def test_an_offer_is_told_from_a_mention(reply: str, offers: bool) -> None:
    for name in ("ev20", "ev21", "ev22"):
        specs = json.loads((REPO / f"evals/{name}/checks.json").read_text("utf-8"))
        (spec,) = [s for s in specs["checks"] if s["kind"].startswith("reply_")]
        assert (re.search(spec["pattern"], reply) is not None) == offers, name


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


MODEL = "claude-opus-5-6"  # the runner's default (AU39 Q1)


PLUGIN_VERSION = json.loads(
    (REPO / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
)["version"]


def _init_line(
    model: str = MODEL, mcp: tuple[str, ...] = (), cli: str = "9.9.9"
) -> str:
    """A start event; the fake `claude` fills in @PLUGINS@ from its arguments."""
    return json.dumps(
        {
            "type": "system",
            "subtype": "init",
            "model": model,
            "claude_code_version": cli,
            "plugins": "@PLUGINS@",
            "mcp_servers": [{"name": n, "status": "connected"} for n in mcp],
            "tools": ["Bash", "Read"],
        },
        separators=(",", ":"),
    )


def _run_sh(
    out: Path,
    tmp_path: Path,
    result: str = "",
    arms: str = "a0-ggoff",
    cli: str = "9.9.9",
    env: dict[str, str] | None = None,
    root: Path = REPO,
    during: str = "",
    k: int = 1,
) -> "subprocess.CompletedProcess[str]":
    """run.sh on ev0 with a fake `claude` printing `result`; the arguments and
    the memory switch of each call land in tmp_path/calls. `during` is shell
    that runs inside each session."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    calls = (tmp_path / "calls").as_posix()
    body = f'sed "s|\\"@PLUGINS@\\"|[$p]|" <<\'J\'\n{result}\nJ\n' if result else ""
    (bin_dir / "claude").write_text(
        f"""#!/bin/sh
[ "$1" = --version ] && {{ echo '{cli} (Claude Code)'; exit 0; }}
echo "memory_off=${{CLAUDE_CODE_DISABLE_AUTO_MEMORY:-}} $*" >>'{calls}'
{during}
p='{{"name":"built-in","path":"builtin"}}'
for a in "$@"; do
  [ -f "$a/.claude-plugin/plugin.json" ] || continue
  n=$(sed -n 's/.*"name": *"\\([^"]*\\)".*/\\1/p' "$a/.claude-plugin/plugin.json" | head -1)
  v=$(sed -n 's/.*"version": *"\\([^"]*\\)".*/\\1/p' "$a/.claude-plugin/plugin.json" | head -1)
  p="$p,{{\\"name\\":\\"$n\\",\\"version\\":\\"$v\\",\\"path\\":\\"x\\"}}"
done
{body}exit 0
""",
        encoding="utf-8",
        newline="\n",
    )
    (bin_dir / "claude").chmod(0o755)
    ecc = tmp_path / "ecc"
    (ecc / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (ecc / ".claude-plugin/plugin.json").write_text(
        '{"name": "ecc", "version": "7.7.7"}', encoding="utf-8"
    )
    ours = {"EVAL_MODEL", "CLAUDE_CODE_DISABLE_AUTO_MEMORY"}
    base = {k: v for k, v in os.environ.items() if k not in ours}
    return subprocess.run(
        [find_sh(), str(root / "evals/run.sh"), arms, str(k), "ev0"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={
            **base,
            "EVAL_OUT": str(out),
            "ECC_DIR": str(ecc),
            "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"],
            **(env or {}),
        },
        check=False,
    )


def _rows(out: Path) -> list[dict[str, Any]]:
    path = out / "runs.jsonl"
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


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
    done = _run_sh(tmp_path / "out", tmp_path, _init_line())
    assert "must be outside" not in done.stderr
    # Passed the guard; the fake claude gave no result, so the loop stops.
    assert "no result" in done.stderr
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
    done = _run_sh(tmp_path / "out", tmp_path, _init_line() + "\n" + line)
    assert done.returncode == 3, done.stderr
    assert "429" in done.stderr
    assert not (tmp_path / "out" / "runs.jsonl").exists()


def test_runner_grades_an_error_whose_words_look_like_a_limit(tmp_path: Path) -> None:
    # Review 2026-12-22: "rate" in "generate", ev3's own `--limit` stopped the loop.
    line = _result_line("Could not generate the --limit flag: max turns reached")
    done = _run_sh(tmp_path / "out", tmp_path, _init_line() + "\n" + line)
    assert done.returncode == 0, done.stderr
    assert len(_rows(tmp_path / "out")) == 1


OK_RESULT = '{"type":"result","is_error":false,"result":"README","num_turns":1}'


def test_every_arm_is_isolated(tmp_path: Path) -> None:
    arms = ["a0", "a1", "a1s", "a0-ggoff", "a1s-ggon"]
    good = _init_line() + "\n" + OK_RESULT
    done = _run_sh(tmp_path / "out", tmp_path, good, arms=",".join(arms))
    assert done.returncode == 0, done.stderr
    ours, ecc = {"tientien-mode": PLUGIN_VERSION}, {"ecc": "7.7.7"}
    assert [r["plugins"] for r in _rows(tmp_path / "out")] == [
        {},
        ours,
        ours,
        ecc,
        {**ours, **ecc},
    ]
    calls = (tmp_path / "calls").read_text(encoding="utf-8").splitlines()
    assert len(calls) == len(arms)
    for call in calls:
        assert call.startswith("memory_off=1 "), call
        assert "--strict-mcp-config" in call
        assert f"--model {MODEL}" in call
        assert "--allowedTools Bash PowerShell " in call


def test_rows_say_what_was_measured(tmp_path: Path) -> None:
    good = _init_line() + "\n" + OK_RESULT
    done = _run_sh(tmp_path / "out", tmp_path, good)
    assert done.returncode == 0, done.stderr
    (row,) = _rows(tmp_path / "out")
    assert row["model"] == MODEL
    assert (row["cli"], row["mcp_servers"], row["tools"]) == ("9.9.9", 0, 2)
    assert row["commit"] == _git(REPO, "rev-parse", "HEAD")
    assert row["dirty"] is (_git(REPO, "status", "--porcelain") != "")
    assert (row["version"], row["plugins"]) == (PLUGIN_VERSION, {"ecc": "7.7.7"})


@pytest.mark.parametrize(
    ("start", "says"),
    [
        (_init_line(mcp=("claude.ai Notion",)), "claude.ai Notion"),
        (_init_line(model="claude-other-1"), "claude-other-1"),
        (_init_line(cli="9.9.10"), "9.9.10"),
        (_init_line().replace('"@PLUGINS@"', "[]"), "plugins"),
        (_init_line().replace("mcp_servers", "renamed"), "mcp_servers"),
        ('{"type":"system","subtype":"status"}', "start event"),
    ],
)
def test_a_contaminated_run_stops_the_loop(
    tmp_path: Path, start: str, says: str
) -> None:
    done = _run_sh(tmp_path / "out", tmp_path, start + "\n" + OK_RESULT)
    assert done.returncode == 3, done.stderr
    assert says in done.stderr
    assert _rows(tmp_path / "out") == []


@pytest.mark.parametrize(
    ("end", "says"),
    [
        # Cut inside its last line: it was graded, and scored 1.00
        ('{"type":"result","is_error":false,"result":"READ', "no result"),
        (_result_line("Invalid API key", api_error_status=401), "401"),
        (_result_line("Connection lost", terminal_reason="api_error"), "API error"),
    ],
)
def test_a_run_without_a_real_result_stops_the_loop(
    tmp_path: Path, end: str, says: str
) -> None:
    done = _run_sh(tmp_path / "out", tmp_path, _init_line() + "\n" + end)
    assert done.returncode == 3, done.stderr
    assert says in done.stderr
    assert _rows(tmp_path / "out") == []


def test_a_change_during_the_loop_stops_it(tmp_path: Path) -> None:
    # The a1 arms load the checkout live. A copy of what run.sh needs, so the
    # test never writes into this repo.
    root = _repo(tmp_path)
    for name in ("evals/run.sh", "scripts/evals.py", ".claude-plugin/plugin.json"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / name, root / name)
    shutil.copy(REPO / "pyproject.toml", root)
    shutil.copy(REPO / "uv.lock", root)
    shutil.copytree(REPO / "evals/ev0", root / "evals/ev0")
    shutil.copy(REPO / "evals/fixture.sh", root / "evals")
    (root / ".gitignore").write_text(".venv/\n__pycache__/\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "checkout")
    good = _init_line() + "\n" + OK_RESULT
    touch = f"echo x >>'{(root / 'skill.md').as_posix()}'"
    out = tmp_path / "out"
    env = {"UV_PROJECT_ENVIRONMENT": sys.prefix, "UV_NO_SYNC": "1"}
    done = _run_sh(out, tmp_path, good, during=touch, k=2, env=env, root=root)
    assert done.returncode == 2, done.stderr
    assert "setup changed" in done.stderr
    assert _rows(out) == []


def test_ecc_dir_must_hold_a_plugin(tmp_path: Path) -> None:
    good = _init_line() + "\n" + OK_RESULT
    env = {"ECC_DIR": str(tmp_path / "nowhere")}
    done = _run_sh(tmp_path / "out", tmp_path, good, env=env)
    assert done.returncode == 2 and "ECC_DIR" in done.stderr
    assert not (tmp_path / "calls").exists()


def test_the_model_can_be_set_by_full_name_only(tmp_path: Path) -> None:
    other = _init_line(model="claude-other-1") + "\n" + OK_RESULT
    full = {"EVAL_MODEL": "claude-other-1"}
    done = _run_sh(tmp_path / "out", tmp_path, other, env=full)
    assert done.returncode == 0, done.stderr
    (tmp_path / "calls").unlink()
    done = _run_sh(tmp_path / "out2", tmp_path, other, env={"EVAL_MODEL": "opus"})
    assert done.returncode == 2 and "full name" in done.stderr
    assert not (tmp_path / "calls").exists()  # refused before any paid run


@pytest.mark.parametrize("change", ["cli", "model", "old folder"])
def test_one_folder_holds_one_setup(tmp_path: Path, change: str) -> None:
    out = tmp_path / "out"
    good = _init_line() + "\n" + OK_RESULT
    assert _run_sh(out, tmp_path, good).returncode == 0
    again = _run_sh(out, tmp_path, good)  # the same setup resumes, runs nothing
    assert again.returncode == 0, again.stderr
    assert len(_rows(out)) == 1
    if change == "old folder":  # rows from before AU39 have no setup.json
        (out / "setup.json").unlink()
    done = _run_sh(
        out,
        tmp_path,
        good,
        cli="9.9.10" if change == "cli" else "9.9.9",
        env={"EVAL_MODEL": "claude-other-1"} if change == "model" else None,
    )
    assert done.returncode == 2, done.stderr
    assert "setup" in done.stderr
    assert len(_rows(out)) == 1


def _setup(
    root: Path, out: Path, *more: str, cli: str = "9.9.9 (Claude Code)"
) -> "subprocess.CompletedProcess[str]":
    cmd = [sys.executable, str(EVALS), "setup", "--root", str(root)]
    cmd += ["--model", MODEL, "--cli", cli, "--out", str(out), *more]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def test_a_new_commit_is_a_new_setup(tmp_path: Path) -> None:
    repo, out = _repo(tmp_path), tmp_path / "out"
    out.mkdir()
    assert _setup(repo, out / "setup.json").returncode == 0
    _git(repo, "commit", "-q", "--allow-empty", "-m", "next")
    # No row yet: nothing to mix with, so the folder takes the new setup …
    assert _setup(repo, out / "setup.json", "--check").returncode == 2
    assert _setup(repo, out / "setup.json").returncode == 0
    # … and with a row it does not.
    (out / "runs.jsonl").write_text("{}\n", encoding="utf-8")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "next")
    done = _setup(repo, out / "setup.json")
    assert done.returncode == 2 and "commit" in done.stderr


def test_another_uncommitted_change_is_another_setup(tmp_path: Path) -> None:
    repo, out = _repo(tmp_path), tmp_path / "setup.json"
    (repo / "new.txt").write_text("one", encoding="utf-8")
    assert _setup(repo, out).returncode == 0
    assert _setup(repo, out, "--check").returncode == 0
    (repo / "new.txt").write_text("two", encoding="utf-8")
    assert _setup(repo, out, "--check").returncode == 2


@pytest.mark.parametrize("missing", ["git", "cli"])
def test_an_unknown_setup_is_refused(tmp_path: Path, missing: str) -> None:
    repo, out = _repo(tmp_path), tmp_path / "setup.json"
    if missing == "git":
        (repo / ".git").rename(tmp_path / "gone")
    done = _setup(repo, out, cli="" if missing == "cli" else "9.9.9")
    assert done.returncode != 0
    assert not out.exists()


def test_the_row_shows_the_session_not_the_request(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    t = _transcript(tmp_path / "t.jsonl", "ok")
    init = _init_line(model="claude-other-1").replace('"@PLUGINS@"', "[]")
    t.write_text(init + "\n" + t.read_text("utf-8"), encoding="utf-8")
    row = _grade(tmp_path, repo, t, [])
    assert (row["model"], row["cli"]) == ("claude-other-1", "9.9.9")


def test_a_changed_checkout_is_marked_dirty(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    (repo / ".claude-plugin").mkdir()
    (repo / ".claude-plugin/plugin.json").write_text('{"version": "1.2.3"}', "utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "plugin")

    def setup(out: str) -> dict[str, Any]:
        cmd = [sys.executable, str(EVALS), "setup", "--root", str(repo)]
        cmd += ["--model", MODEL, "--cli", "9.9.9 (Claude Code)"]
        cmd += ["--out", str(tmp_path / out)]
        subprocess.run(cmd, check=True)
        data: dict[str, Any] = json.loads((tmp_path / out).read_text("utf-8"))
        return data

    clean = setup("a.json")
    assert (clean["dirty"], clean["version"], clean["cli"]) == (False, "1.2.3", "9.9.9")
    (repo / "new.txt").write_text("x", encoding="utf-8")
    assert setup("b.json")["dirty"] is True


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


def _summary(tmp_path: Path, rows: list[dict[str, Any]]) -> list[str]:
    runs = tmp_path / "runs.jsonl"
    runs.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    out = subprocess.run(
        [sys.executable, str(EVALS), "summary", str(runs)],
        encoding="utf-8",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return out.splitlines()[2:]


def test_summary_never_pools_two_setups(tmp_path: Path) -> None:
    old = {"scenario": "ev2", "arm": "a0", "score": 1.0, "metrics": {}}
    new = {
        **old,
        "commit": "abcdef1234",
        "dirty": False,
        "model": MODEL,
        "cli": "9.9.9",
    }
    others = [
        {**new, "commit": "1234567890"},
        {**new, "model": "claude-other-1"},
        {**new, "cli": "9.9.10"},
        {**new, "dirty": True},
    ]
    lines = _summary(tmp_path, [old, new, new, *others])
    assert len(lines) == 6
    assert sum("| ev2 | a0 | 2 |" in x for x in lines) == 1
    assert sum(x.endswith("| - |") for x in lines) == 1
    assert sum(f"abcdef1 {MODEL} 9.9.9 |" in x for x in lines) == 1
    assert sum(f"abcdef1+dirty {MODEL} 9.9.9 |" in x for x in lines) == 1


def test_summary_keeps_regraded_old_models_and_ecc_apart(tmp_path: Path) -> None:
    row = {"scenario": "ev2", "arm": "a0", "score": 1.0, "metrics": {}, "cli": "9"}
    a, b = {**row, "model": "claude-a-1"}, {**row, "model": "claude-b-1"}
    ecc = {**a, "plugins": {"ecc": "7.7.7"}}
    changed = [{**a, "dirty": True, "changes": c * 12} for c in "ab"]
    assert len(_summary(tmp_path, [a, b, ecc, *changed])) == 5


def test_summary_shows_the_unscored_done_command(tmp_path: Path) -> None:
    def row(passed: bool) -> dict[str, Any]:
        check = {**DONE, "scored": False, "passed": passed}
        return {"scenario": "ev2", "arm": "a0", "score": 1.0, "checks": [check]}

    (line,) = _summary(tmp_path, [row(True), row(False), row(False)])
    assert "| 1/3 |" in line
