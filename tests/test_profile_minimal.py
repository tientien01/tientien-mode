"""A profile needs `done` and `authority` only (SPEC R37; plan profile-minimal).

Each misspelling is paired with a word that must stay silent, so the
suggestions prove both directions (R28)."""

import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import find_sh

RunHook = Callable[..., str]  # the `run_hook` fixture in conftest.py
REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/tientien-mode"
SCRIPTS = SKILL / "scripts"
TWO = "done: make check\nauthority: [AGENTS.md]\n"
TEMPLATE = (SKILL / "templates/profile.yaml").read_text(encoding="utf-8")


def _project(tmp: Path, profile: str) -> Path:
    (tmp / ".tientien/state").mkdir(parents=True)
    (tmp / ".tientien/profile.yaml").write_text(profile, encoding="utf-8")
    (tmp / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    return tmp


def _sh(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _check(root: Path) -> subprocess.CompletedProcess[str]:
    return _sh("tt_check.sh", "--root", str(root))


def _warnings(root: Path) -> list[str]:
    result = _check(root)
    assert result.returncode == 0, result.stdout + result.stderr
    return [x for x in result.stdout.splitlines() if "warning:" in x]


# --- PM1: two keys are enough ---


def test_two_keys_pass(tmp_path: Path) -> None:
    result = _check(_project(tmp_path, TWO))
    assert (result.returncode, result.stdout) == (0, "tt-check: ok\n")


@pytest.mark.parametrize("missing", ["done", "authority"])
def test_each_required_key_is_required(tmp_path: Path, missing: str) -> None:
    lines = [x for x in TWO.splitlines() if not x.startswith(missing)]
    result = _check(_project(tmp_path, "\n".join(lines) + "\n"))
    assert result.returncode == 1
    assert f"missing `{missing}`" in result.stdout


def test_half_a_language_passes_and_a_word_does_not(tmp_path: Path) -> None:
    root = _project(tmp_path, TWO + "language: {chat: vi}\n")
    assert _warnings(root) == []
    (root / ".tientien/profile.yaml").write_text(TWO + "language: vi\n", "utf-8")
    assert "`language` must be a mapping" in _check(root).stdout


@pytest.mark.parametrize(
    "command",
    [
        ("tt_resolve.sh", "--host", "claude-code"),
        ("tt_scaffold.sh", "--stack", "node"),
        ("tt_uninstall.sh",),
        ("gen_roles.sh",),
    ],
)
def test_every_script_runs_on_two_keys(
    tmp_path: Path, command: tuple[str, ...]
) -> None:
    root = _project(tmp_path, TWO)
    result = _sh(*command, "--root", str(root))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stderr == ""


@pytest.mark.parametrize("level", ["senior", "junor"])
def test_an_old_explain_level_gets_one_note_and_passes(
    tmp_path: Path, level: str
) -> None:
    """R23: an old profile keeps working; the line has no effect."""
    root = _project(tmp_path, TWO + f"explain_level: {level}\n")
    (note,) = _warnings(root)
    assert "`explain_level` is no longer used" in note
    assert "delete" in note
    assert _sh("tt_check.sh", "--root", str(root)).returncode == 0


# --- PM4, PM5: a warning with the likely word ---


@pytest.mark.parametrize(
    ("line", "wrong", "right"),
    [
        ("data_consnt: [openai]", "data_consnt", "data_consent"),
        ("contex_window: 1m", "contex_window", "context_window"),
        ("role: {lead: claude}", "role", "roles"),
        ("data-consent: []", "data-consent", "data_consent"),
        ("Mode: solo", "Mode", "mode"),
        ("mode: tema", "tema", "team"),
        ("data_consent: [opena]", "opena", "openai"),
        ("roles: {led: claude}", "led", "lead"),
        ("roles:\n  reviewer: cluade-x@high", "cluade", "claude"),
        ("stack: [pyton]", "pyton", "python"),
        ("language: {chatt: vi}", "chatt", "chat"),
        ("templates: {plan: AGENTS.md, decison: AGENTS.md}", "decison", "decision"),
    ],
)
def test_a_misspelling_names_the_likely_word(
    tmp_path: Path, line: str, wrong: str, right: str
) -> None:
    root = _project(tmp_path, TWO + line + "\n")
    found = _warnings(root)
    assert len(found) == 1, found
    assert f"`{wrong}`" in found[0]
    assert f"did you mean `{right}`?" in found[0]
    # PM6: the resolver says it too, on stdout, before the phases
    resolved = _sh("tt_resolve.sh", "--host", "claude-code", "--root", str(root))
    assert resolved.returncode == 0, resolved.stderr
    head = resolved.stdout.split("\nclarify:")[0]
    assert f"did you mean `{right}`?" in head


@pytest.mark.parametrize("line", ["zebra: 1", "note: x", "name: demo", "lint: ruff"])
def test_an_unrelated_key_gets_no_suggestion(tmp_path: Path, line: str) -> None:
    found = _warnings(_project(tmp_path, TWO + line + "\n"))
    assert len(found) == 1 and "unknown key" in found[0]
    assert "did you mean" not in found[0]


@pytest.mark.parametrize(
    "line",
    [
        "stack: [ruby, c, php, dart, javascript, kotlin]",  # an open set
        "language: {chat: vn, files: en}",  # free text
        "project_terms: [acme]",  # this repo's own key
        "mode:",
        "roles:\n  lead: claude\n  builder: [codex-x@low, claude]\ndata_consent: [openai]",
    ],
)
def test_a_legal_line_is_silent(tmp_path: Path, line: str) -> None:
    assert _warnings(_project(tmp_path, TWO + line + "\n")) == []


@pytest.mark.parametrize(
    ("line", "right"),
    [
        ("hooks: {session_sate: off}", "session_state"),
        ("bricks: [supperpowers]", "superpowers"),
        ("overrides: {reviw: x}", "review"),
    ],
)
def test_a_problem_stays_a_problem_and_gains_the_word(
    tmp_path: Path, line: str, right: str
) -> None:
    result = _check(_project(tmp_path, TWO + line + "\n"))
    assert result.returncode == 1
    assert f"did you mean `{right}`?" in result.stdout


def test_a_misspelt_consent_is_no_consent(tmp_path: Path) -> None:
    root = _project(tmp_path, TWO + "data_consnt: [openai]\nroles: {reviewer: codex}\n")
    result = _check(root)
    assert result.returncode == 1
    assert "`openai` is not in `data_consent`" in result.stdout


# --- PM2, PM3: one table of keys, a short template ---


def test_the_table_and_the_check_know_the_same_keys() -> None:
    table = (SKILL / "references/profile.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| `([a-z_]+)` \|", table, re.MULTILINE)
    source = (SCRIPTS / "tt_check.sh").read_text(encoding="utf-8")
    known = re.search(r'^KEYS="([^"]+)"', source, re.MULTILINE)
    assert known and rows
    assert sorted(rows) == sorted(known.group(1).split())


def test_the_template_is_short_and_points_to_the_table() -> None:
    lines = TEMPLATE.splitlines()
    assert len(lines) <= 10
    assert {x.split(":")[0] for x in lines if x[:1].isalpha()} == {"done", "authority"}
    assert "references/profile.md" in TEMPLATE


# --- PM7, PM8, PM9: no project check ---


@pytest.mark.parametrize(
    "done", ["done:", 'done: ""', "done: # none yet", "done: <one command>"]
)
def test_no_check_command_is_legal_and_said(
    tmp_path: Path, run_hook: RunHook, done: str
) -> None:
    root = _project(tmp_path, done + "\nauthority: [AGENTS.md]\n")
    result = _check(root)
    assert result.returncode == 0, result.stdout
    assert "note: no project check" in result.stdout
    assert "no project check" in run_hook("session-state", {"cwd": str(root)})


def test_a_check_command_is_not_reported_missing(
    tmp_path: Path, run_hook: RunHook
) -> None:
    root = _project(tmp_path, TWO)
    out = json.loads(run_hook("session-state", {"cwd": str(root)}))
    context = out["hookSpecificOutput"]["additionalContext"]
    assert "no project check" not in context + _check(root).stdout


@pytest.mark.parametrize("tail", ["", "\n"])
def test_the_scaffold_adds_an_absent_done_line(tmp_path: Path, tail: str) -> None:
    root = _project(tmp_path, "authority: [AGENTS.md]\nroles:\n  lead: claude" + tail)
    result = _sh("tt_scaffold.sh", "--root", str(root), "--stack", "node", "--apply")
    assert result.returncode == 0, result.stderr
    text = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    assert text.splitlines().count("done: bash scripts/check.sh") == 1
    again = _sh("tt_scaffold.sh", "--root", str(root), "--stack", "node", "--apply")
    assert "set profile done" not in again.stdout
