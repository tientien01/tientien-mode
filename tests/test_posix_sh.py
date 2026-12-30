"""Shell that a newer sh reads and the bash 3.2 of macOS does not. That CI job
failed on a `case` inside `$(...)` (PR 37) which Windows and Linux had passed."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = sorted(
    p
    for folder in ("scripts", "skills", "evals")
    for p in (ROOT / folder).rglob("*.sh")
    if "results" not in p.parts
)
CASE = re.compile(r"(?<![\w-])case\s")


def case_in_substitution(text: str) -> list[int]:
    """Lines where a `case` starts inside `$(...)`. A rough reader: it knows
    quotes, comments and nesting, not heredocs."""
    found: list[int] = []
    nest: list[str] = []
    i, line = 0, 1
    while i < len(text):
        char, quoted = text[i], bool(nest) and nest[-1] == '"'
        if char == "\\":
            line += text[i : i + 2].count("\n")
            i += 2
            continue
        if char == "'" and not quoted:
            end = text.find("'", i + 1)
            end = len(text) if end < 0 else end
            line += text.count("\n", i, end)
            i = end
        elif char == "#" and not quoted and (i == 0 or text[i - 1] in " \t\n"):
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            continue
        elif char == '"':
            if quoted:
                nest.pop()
            else:
                nest.append('"')
        elif text.startswith("$(", i) and not text.startswith("$((", i):
            nest.append("(")
            i += 1
        elif char == ")" and nest and nest[-1] == "(":
            nest.pop()
        elif "(" in nest and not quoted and CASE.match(text, i):
            found.append(line)
        line += char == "\n"
        i += 1
    return found


@pytest.mark.parametrize(
    ("text", "lines"),
    [
        (
            'x=$(ls | while read -r f; do\n  case $f in a) echo "b" ;; esac\ndone)\n',
            [2],
        ),
        ('y="$(\ncase $1 in a) ;; esac)"\n', [2]),
        ("case $1 in a) x=$(ls) ;; esac\n", []),
        ("f() {\n  case $1 in a) ;; esac\n}\nx=$(f)\n", []),
        ("x=$(awk '{ case }' f) # case in\n", []),
    ],
)
def test_the_reader_finds_it(text: str, lines: list[int]) -> None:
    assert case_in_substitution(text) == lines


def test_no_script_hides_a_case_in_a_substitution() -> None:
    assert len(SCRIPTS) > 10
    bad = {
        p.relative_to(ROOT).as_posix(): lines
        for p in SCRIPTS
        if (lines := case_in_substitution(p.read_text(encoding="utf-8")))
    }
    assert bad == {}, "put the `case` in a function"
