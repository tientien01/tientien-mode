"""tt_report: a report shows the code as it is, and a way to check it (SPEC R22).

Report 001 named four lines of a script; a day later all four held other code.
"""

import os
import subprocess
from pathlib import Path

import pytest
from conftest import find_sh

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/tientien-mode/scripts/tt_report.sh"
CODE = "one() {\n  echo 1\n}\ntwo() {\n  echo 2\n}\n"
GOOD = """# 001: Two works

## 1. Two

What it prints:

[a.sh, line 4](../../src/a.sh#L4)

```sh
two() {
  echo 2
```

Check it, 1 second:

```sh
sh src/a.sh
```
"""


def _git(root: Path, *args: str) -> None:
    who = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"]
    subprocess.run(["git", *who, *args], cwd=root, check=True, capture_output=True)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    root = tmp_path / "a repo"
    (root / "src").mkdir(parents=True)
    (root / "docs/reports").mkdir(parents=True)
    (root / "src/a.sh").write_bytes(CODE.encode())
    _git(root, "init", "-q", "-b", "feat/x")
    return root


def _report(root: Path, body: str, *args: str) -> tuple[int, str]:
    if body:
        (root / "docs/reports/001.md").write_bytes(body.encode("utf-8"))
    result = subprocess.run(
        [find_sh(), str(SCRIPT), *args, "docs/reports/001.md"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ},
        check=False,
    )
    return result.returncode, result.stdout + result.stderr


def test_a_report_that_matches_passes(root: Path) -> None:
    code, out = _report(root, GOOD)
    assert (code, out) == (0, "tt-report: ok (docs/reports/001.md: 1 piece, 1 link)\n")
    crlf = GOOD.replace("\n", "\r\n")
    assert _report(root, crlf)[0] == 0


@pytest.mark.parametrize(
    ("old", "new", "says"),
    [
        ("  echo 2\n", "  echo 3\n", "001.md:9: not what ../../src/a.sh:4 holds"),
        ("#L4)", "#L1)", "001.md:9: not what ../../src/a.sh:1 holds"),
        ("#L4)", "#L99)", "001.md:7: ../../src/a.sh has 6 lines, not 99"),
        ("#L4)", "#L4-L6)", "001.md:9: shows 2 lines, the link names 3"),
        ("a.sh#L4)", "b.sh#L4)", "001.md:7: no file ../../src/b.sh"),
        ("What it prints:", "See [b](b.md).", "001.md:5: no file b.md"),
        ("\n```sh\nsh src/a.sh\n```\n", "", "001.md:3: shows code and no check"),
        ("Check it, 1 second:", "Check it:", "001.md:16: a command without its time"),
        ("#L4)", '#L4 "t")', "001.md:7: a link not read here"),
        ("](../../src/a.sh#L4)", "](<../../src/a.sh#L4>)", "a link not read here"),
        ("../../src/a.sh#L4)", "D:/nowhere/a.sh#L4)", "no file D:/nowhere/a.sh"),
        ("#L4)", "#L4C1-L5C3)", "a line not read here: #L4C1-L5C3"),
        ("[a.sh, line 4](../../src/a.sh#L4)\n\n```sh", "```python", "without a link"),
        ("What it prints:", "> ```sh\n> no\n> ```", "inside a quote"),
        ("\nsh src/a.sh\n```\n", "\nsh src/a.sh\n", "a code block is not closed"),
    ],
)
def test_a_wrong_report_fails(root: Path, old: str, new: str, says: str) -> None:
    assert GOOD.count(old) == 1
    code, out = _report(root, GOOD.replace(old, new))
    assert code == 1, out
    assert says in out


def test_a_part_may_say_why_it_has_no_check(root: Path) -> None:
    command = "\nCheck it, 1 second:\n\n```sh\nsh src/a.sh\n```\n"
    assert command in GOOD
    why = "\n<!-- no check: a rule for the agent -->\n"
    assert _report(root, GOOD.replace(command, why))[0] == 0
    empty = "\n<!-- no check: -->\n"
    assert _report(root, GOOD.replace(command, empty))[0] == 1


def test_later_work_does_not_make_an_old_report_wrong(root: Path) -> None:
    (root / "docs/reports/001.md").write_bytes(GOOD.encode())
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "one")
    (root / "src/a.sh").write_bytes(b"# moved\n" + CODE.encode())
    code, out = _report(root, "")
    assert code == 0, out
    assert "001.md:9: ../../src/a.sh has changed since; as it was: git show " in out
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "two")
    assert _report(root, "")[0] == 0

    # The user accepts it, a typo is repaired, it gets another name: still right.
    typo = GOOD.replace("What it prints", "What it shows")
    assert _report(root, typo)[0] == 0
    assert _report(root, typo, "--at", "HEAD~1")[0] == 0
    assert _report(root, typo, "--at", "HEAD")[0] == 1
    _git(root, "commit", "-q", "-am", "accepted")
    assert _report(root, "")[0] == 0
    assert _report(root, GOOD.replace("echo 2", "echo 3"))[0] == 1
    assert _report(root, typo, "--at", "nowhere")[0] == 2


def test_what_a_reader_cannot_open_is_noted(root: Path) -> None:
    body = GOOD.replace("What it prints:", "As D34 asked, see src/a.sh:4.\n")
    code, out = _report(root, body)
    assert code == 0, out
    assert "note: docs/reports/001.md:5: D34 without a link" in out
    assert "note: docs/reports/001.md:5: src/a.sh:4 is no link" in out
    linked = GOOD.replace("What it prints:", "[The defect](../../src/a.sh), D34.")
    assert "note" not in _report(root, linked)[1]


def test_right_forms_are_not_refused(root: Path) -> None:
    (root / "src/a.sh").write_bytes(CODE.rstrip("\n").encode())  # no last newline
    last = GOOD.replace("#L4)", "#L6)").replace("two() {\n  echo 2\n", "}\n")
    assert _report(root, last)[0] == 0
    listed = "- ```text\n  in a list\n  ```\n\n[x](https://e.org/a_(b)) [r](../..)\n"
    code, out = _report(root, last.replace("What it prints:", listed))
    assert code == 0, out
    assert _report(root, last.replace("sh\n}", "sh\nfor"))[0] == 1
    (root / "src/a.sh").write_bytes(b"for\r\n")  # an r at the end is no CR
    letter = GOOD.replace("#L4)", "#L1)").replace("two() {\n  echo 2\n", "for\n")
    assert _report(root, letter)[0] == 0


def test_bad_input(root: Path) -> None:
    assert _report(root, "")[0] == 2  # no such file
    assert _report(root, GOOD, "--what")[0] == 2
    assert _report(root, GOOD, "--at", "")[0] == 2


def test_the_trial_report_holds() -> None:
    shallow = subprocess.run(
        ["git", "rev-parse", "--is-shallow-repository"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if shallow.stdout.strip() != "false":
        pytest.skip("needs the history")
    report = "docs/milestones/005-mat-mang-va-chia-viec.md"
    result = subprocess.run(
        [find_sh(), str(SCRIPT), report],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
