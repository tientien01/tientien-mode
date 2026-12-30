"""check_quick.sh picks the tests that go with a change, and says it is not
the done check."""

import subprocess
from pathlib import Path

from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
DOCS = {"test_doc_links", "test_glossary", "test_spec_enforced", "test_spec_split"}


def _picked(*changed: str) -> tuple[set[str], str]:
    result = subprocess.run(
        [find_sh(), "scripts/check_quick.sh", "--list", *changed],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO,
        check=True,
    )
    return {Path(p).stem for p in result.stdout.split()}, result.stderr


def test_a_script_brings_every_test_that_names_it() -> None:
    picked, _ = _picked("skills/tientien-mode/scripts/tt_resolve.sh")
    assert {"test_tt_resolve", "test_personal_profile"} <= picked
    assert "test_halt_guard_hook" not in picked


def test_the_hook_brings_every_hook_test() -> None:
    picked, _ = _picked("skills/tientien-mode/hooks/scripts/tt_hook.sh")
    assert {p.stem for p in (REPO / "tests").glob("test_*_hook.py")} <= picked


def test_a_doc_brings_the_doc_tests_and_a_test_itself() -> None:
    assert _picked("docs/plans/x.md")[0] >= DOCS
    # AGENTS.md is a sample file in many tests: they do not go with ours.
    assert _picked("AGENTS.md")[0] == DOCS
    assert _picked("tests/test_install.py")[0] == {"test_install"}


def test_shared_or_unknown_files_ask_for_the_full_check() -> None:
    unknown = "some/" + "new" + ".thing"  # whole, this file would name it
    for changed in ("tests/conftest.py", "pyproject.toml", unknown):
        picked, said = _picked(changed)
        assert picked == set(), changed
        assert changed in said and "scripts/check.sh" in said
