"""tt_check.sh: a user's project checks in POSIX sh (SPEC R15, R35, R54)."""

import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/tientien-mode"
CHECK = SKILL / "scripts/tt_check.sh"

PROFILE = """\
schema: 1
language: {chat: vi, files: en}
authority: [AGENTS.md]
done: make check  # the done command
plans: plans
workflow: AGENTS.md
templates: {plan: AGENTS.md}
bricks: []
project_terms: [acme]
"""
SETTINGS = (
    '{"hooks": {"Stop": [{"hooks": [{"type": "command",'
    ' "command": "sh \\"$CLAUDE_PROJECT_DIR/h.sh\\""}]}]}}'
)


def _run(root: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_sh(), str(CHECK), *args, "--root", str(root), "--skill", str(SKILL)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, **env},
        check=False,
    )


def _profile(root: Path, old: str, new: str) -> None:
    path = root / ".tientien" / "profile.yaml"
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new), encoding="utf-8")


def _fixture(tmp: Path) -> Path:
    (tmp / ".tientien").mkdir()
    (tmp / ".tientien" / "profile.yaml").write_text(PROFILE, encoding="utf-8")
    (tmp / "AGENTS.md").write_text("", encoding="utf-8")
    (tmp / "plans").mkdir()
    (tmp / ".claude").mkdir()
    (tmp / ".claude" / "settings.json").write_text(SETTINGS, encoding="utf-8")
    (tmp / "h.sh").write_text("", encoding="utf-8")
    return tmp


def _spaced_plans(root: Path) -> None:
    (root / "my plans").mkdir()
    _profile(root, "plans: plans", 'plans: "my plans"')


def test_clean_fixture_passes(tmp_path: Path) -> None:
    result = _run(_fixture(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == "tt-check: ok\n"


def test_shipped_template_on_a_fresh_project_passes(tmp_path: Path) -> None:
    """What init writes: the shipped profile template, AGENTS.md, plan folders."""
    template = (SKILL / "templates/profile.yaml").read_text(encoding="utf-8")
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien/profile.yaml").write_text(template, encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (tmp_path / "docs/plans/active").mkdir(parents=True)
    (tmp_path / "docs/decisions").mkdir()
    result = _run(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr


def test_this_repo_profile_passes() -> None:
    result = _run(REPO)
    assert result.returncode == 0, result.stdout + result.stderr


def _top_keys(text: str) -> set[str]:
    """Uncommented top-level keys of a profile."""
    return {
        line.split(":", 1)[0]
        for line in text.splitlines()
        if line and line[0].isalpha() and ":" in line
    }


TEMPLATE_TEXT = (SKILL / "templates/profile.yaml").read_text(encoding="utf-8")
REPO_PROFILE_TEXT = (REPO / ".tientien/profile.yaml").read_text(encoding="utf-8")


def test_template_carries_no_dev_only_key() -> None:
    """profile-v2 PV1: `project_terms` is read only by this repo's doctor.py,
    so it stays in this repo's profile and out of what users get."""
    assert "project_terms" not in _top_keys(TEMPLATE_TEXT)
    assert "project_terms" in _top_keys(REPO_PROFILE_TEXT)


def test_this_repo_profile_uses_known_keys_and_words() -> None:
    """The dogfood profile holds nothing the check does not know (PV7)."""
    result = _run(REPO, "warnings")
    assert (result.returncode, result.stdout) == (0, ""), result.stderr


def test_top_keys_ignore_comments_and_nesting() -> None:
    text = "schema: 1\n# stack: []\nhooks:\n  session_state: on\n"
    assert _top_keys(text) == {"schema", "hooks"}


def test_block_style_profile_passes(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    (root / ".tientien/profile.yaml").write_text(
        "schema: 1\nlanguage:\n  chat: vi\n  files: en\nauthority:\n  - AGENTS.md\n"
        "done: 'make check'\nplans: \"plans\"\n"
        "hooks:\n  session_state: off # quiet\n  context_budget: on\n"
        "  halt_guard: on\n  friction: off\n"
        "context_window: 1m\ncontext_budget: 400_000\n"
        "size_tiers: {small: 2, large: 8}\n"
        "stack: [python, go]\noverrides:\n  review: my-reviewer\n  docs-lookup: d\n"
        "bricks: [ecc, codex-plugin]\n"
        "data_consent: [openai]\nroles:\n  reviewer: 'codex:gpt-x@high'\n"
        "  builder: [codex, claude]\n",
        encoding="utf-8",
    )
    result = _run(root)
    assert result.returncode == 0, result.stdout + result.stderr


def test_profile_subcommand_normalizes(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    _profile(root, "bricks: []", "bricks: []\nroles:\n  builder: [codex, claude]")
    out = _run(root, "profile").stdout.splitlines()
    assert "language.chat=vi" in out
    assert "authority[]=AGENTS.md" in out
    assert "done=make check" in out  # trailing comment dropped
    assert "bricks=[]" in out
    assert "roles.builder[]=codex" in out
    assert "@roles=map" in out


@pytest.mark.parametrize(
    ("break_it", "message"),
    [
        (lambda r: (r / "AGENTS.md").unlink(), "path not found `AGENTS.md`"),
        (
            lambda r: (r / ".tientien/profile.yaml").write_text("plans: plans\n"),
            "missing `done`",
        ),
        (lambda r: (r / "h.sh").unlink(), "hook script not found `h.sh`"),
        (
            lambda r: _profile(r, "templates: {plan: AGENTS.md}", "templates: {}"),
            "missing `templates.plan`",
        ),
        (
            lambda r: _profile(r, "authority: [AGENTS.md]", "authority:"),
            "`authority` must be a list",
        ),
        (
            lambda r: _profile(r, "language: {chat: vi, files: en}", "language: vi"),
            "`language` must be a mapping",
        ),
        (
            lambda r: _profile(r, "plans: plans", "plans: AGENTS.md"),
            "`plans` must be a directory",
        ),
        (
            lambda r: (r / ".claude/settings.json").write_text(
                SETTINGS.replace(
                    "$CLAUDE_PROJECT_DIR/h.sh", "${CLAUDE_PROJECT_DIR}/x.sh"
                )
            ),
            "hook script not found `x.sh`",
        ),
        (
            lambda r: _profile(
                r, "bricks: []", "bricks: []\nhooks: {session_sate: off}"
            ),
            "unknown hook",
        ),
        (
            lambda r: _profile(
                r, "bricks: []", "bricks: []\nhooks: {session_state: maybe}"
            ),
            "on or off",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\ncontext_window: lots"),
            "token count",
        ),
        (
            lambda r: _profile(
                r, "bricks: []", "bricks: []\nsize_tiers: {small: 10, large: 3}"
            ),
            "must be below",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\nsize_tiers: {small: x}"),
            "whole numbers",
        ),
        (  # AB3: any other shape would leave the rules out of AGENTS.md unsaid
            lambda r: _profile(r, "bricks: []", "bricks: []\ntooling: Use uv"),
            "`tooling` must be a list",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\ndata_consent: openai"),
            "`data_consent` must be a list",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\nroles: {reviewer: codex}"),
            "`openai` is not in `data_consent`",
        ),
        (  # SPEC R34: the review plugin's brick was renamed
            lambda r: _profile(r, "bricks: []", "bricks: [ecc, codex]"),
            "brick `codex` is now `codex-plugin`",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: [superpowerz]"),
            "brick `superpowerz` is not in catalog/bricks.yaml",
        ),
        (  # SPEC R9: capability ids renamed to phases
            lambda r: _profile(
                r, "bricks: []", "bricks: []\noverrides: {add-feature: x}"
            ),
            "`overrides.add-feature` is now `overrides.implement`",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\noverrides: {nope: x}"),
            "`overrides.nope` is not a capability",
        ),
        (  # AF8, SPEC R35: an override sends diffs out like a role does
            lambda r: _profile(
                r,
                "bricks: []",
                "bricks: []\noverrides:\n  review: 'codex:codex-rescue'",
            ),
            (
                "`overrides.review` runs on a second model, but `openai` is not in "
                "`data_consent`"
            ),
        ),
        (
            lambda r: _profile(
                r, "bricks: []", "bricks: []\noverrides:\n  review: [a, b]"
            ),
            "`overrides.review` must be one skill or agent, not a list",
        ),
        (
            lambda r: _profile(r, "bricks: []", "bricks: []\nstack: python"),
            "`stack` must be a list",
        ),
        (
            lambda r: (r / "AGENTS.md").write_text(
                "<!-- TIENTIEN:BEGIN -->\nx\n"
                "<!-- TIENTIEN:BEGIN -->\n<!-- TIENTIEN:END -->\n"
            ),
            "exactly one TIENTIEN:BEGIN",
        ),
        (
            lambda r: (r / "AGENTS.md").write_text(
                "<!-- TIENTIEN:END -->\nx\n<!-- TIENTIEN:BEGIN -->\n"
            ),
            "END comes before",
        ),
    ],
)
def test_planted_break_fails(
    tmp_path: Path, break_it: Callable[[Path], object], message: str
) -> None:
    root = _fixture(tmp_path)
    break_it(root)
    result = _run(root)
    assert result.returncode == 1, result.stdout + result.stderr
    assert message in result.stdout


# SPEC R37 (C5): the profile's schema version and its upgrade line.
@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        (
            "schema: 1",
            "schema: 2",
            "`schema: 2` is newer than this tientien-mode knows (1)",
        ),
        ("schema: 1", "schema: one", "`schema` must be a whole number"),
    ],
)
def test_schema_problem_names_the_upgrade(
    tmp_path: Path, old: str, new: str, message: str
) -> None:
    root = _fixture(tmp_path)
    before = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    _profile(root, old, new)
    after = (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    result = _run(root)
    assert result.returncode == 1
    lines = [x for x in result.stdout.splitlines() if "schema" in x]
    assert len(lines) == 1 and message in lines[0], result.stdout
    assert (
        before != after == (root / ".tientien/profile.yaml").read_text(encoding="utf-8")
    )


def test_markers_in_order_pass(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    (root / "AGENTS.md").write_text(
        "mine\n<!-- TIENTIEN:BEGIN -->\nx\n<!-- TIENTIEN:END -->\nmine\n"
    )
    assert _run(root).returncode == 0


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("done: [unclosed\n", "must close on the same line"),
        ("roles:\n  reviewer:\n    model: x\n", "deeper than one level"),
        ("  - stray\n", "no key above it"),
        ("- a\n- b\n", "expected `key: value`"),
    ],
)
def test_outside_the_yaml_subset_is_one_line(
    tmp_path: Path, text: str, message: str
) -> None:
    root = _fixture(tmp_path)
    (root / ".tientien/profile.yaml").write_text(text, encoding="utf-8")
    result = _run(root)
    assert result.returncode == 2
    assert result.stderr.startswith("tt-check: .tientien/profile.yaml line ")
    assert message in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1


# AF1: a slip anywhere in the file stops the check and names its line. Before,
# only a slip above the first valid key did; a later one dropped the rest.
@pytest.mark.parametrize(
    ("slip", "line", "message"),
    [
        ("overrides: {review: [a, b]}", 9, "`review` holds a list or map"),
        ("overrides: {review: [a]}", 9, "`review` holds a list or map"),
        ("a stray line", 9, "expected `key: value`"),
        ("hooks: {session_state: off", 9, "must close on the same line"),
        ("hooks:\n  session_state:\n    x: off", 10, "deeper than one level"),
        ("hooks: {off}", 9, "has no key"),
        ("tests:\n  - a\n  b: c", 11, "mixes list items and keys"),
    ],
)
@pytest.mark.parametrize("command", [(), ("profile",)], ids=["check", "profile"])
def test_a_slip_after_valid_keys_stops_with_its_line(
    tmp_path: Path, command: tuple[str, ...], slip: str, line: int, message: str
) -> None:
    root = _fixture(tmp_path)
    _profile(root, "bricks: []", f"bricks: []\n{slip}\nroles: {{reviewer: codex}}")
    result = _run(root, *command)
    assert result.returncode == 2, result.stdout
    assert result.stdout == ""
    start = f"tt-check: .tientien/profile.yaml line {line}: "
    assert result.stderr.startswith(start), result.stderr
    assert message in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1


# AB8 of agents-block-rules.md: a comma inside quotes stays inside its item.
@pytest.mark.parametrize(
    ("line", "expected"),
    [
        (
            """x: ["Use pnpm, never npm", 'a, b' , c]""",
            ["x[]=Use pnpm, never npm", "x[]=a, b", "x[]=c"],
        ),
        ("""x: {a: "x, y", 'b': 'p, q', c: z}""", ["x.a=x, y", "x.b=p, q", "x.c=z"]),
        # a quote opens only at the start of an item or a map value
        ("x: [Don't use npm, use pnpm]", ["x[]=Don't use npm", "x[]=use pnpm"]),
        ("x: {a: don't, b: z}", ["x.a=don't", "x.b=z"]),
        ("x: [a, b] # it's, fine", ["x[]=a", "x[]=b"]),
        ("x: [] # none, yet", ["x=[]"]),
    ],
)
def test_a_comma_splits_only_outside_quotes(
    tmp_path: Path, line: str, expected: list[str]
) -> None:
    root = _fixture(tmp_path)
    _profile(root, "bricks: []", line)
    result = _run(root, "profile")
    assert result.returncode == 0, result.stderr
    out = result.stdout.splitlines()
    assert [found for found in out if found.startswith("x")] == expected


def test_block_list_at_column_0_is_read(tmp_path: Path) -> None:
    """Valid YAML that editors and formatters write."""
    root = _fixture(tmp_path)
    _profile(root, "authority: [AGENTS.md]", "authority:\n- AGENTS.md\n- h.sh # x")
    assert _run(root).returncode == 0
    out = _run(root, "profile").stdout.splitlines()
    assert "@authority=list" in out
    assert [x for x in out if x.startswith("authority[]=")] == [
        "authority[]=AGENTS.md",
        "authority[]=h.sh",
    ]


def test_a_consented_second_model_override_passes(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    override = "bricks: []\noverrides: {review: '/codex:review --base=x'}"
    _profile(root, "bricks: []", override + "\ndata_consent: [openai]")
    result = _run(root)
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_clone_of_a_correct_setup_passes(tmp_path: Path) -> None:
    """AF6: git keeps no empty folder, so a clone lacks plans and decisions."""
    origin = tmp_path / "origin"
    origin.mkdir()
    _fixture(origin)
    _profile(origin, "plans: plans", "plans: plans\ndecisions: docs/decisions")
    (origin / "docs/decisions").mkdir(parents=True)
    assert _run(origin).stdout == "tt-check: ok\n"
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(origin)]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "setup"]):
        subprocess.run([*git, *args], check=True, capture_output=True)
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True)
    result = _run(clone)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = result.stdout.splitlines()
    assert lines[-1] == "tt-check: ok"
    assert [x.split("`")[1] for x in lines[:-1]] == ["plans", "docs/decisions"]
    assert all(x.startswith("tt-check: note: no folder ") for x in lines[:-1])


def test_a_missing_workflow_file_still_fails(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    _profile(root, "workflow: AGENTS.md", "workflow: docs/WORKFLOW.md")
    result = _run(root)
    assert result.returncode == 1
    assert "path not found `docs/WORKFLOW.md`" in result.stdout


def test_init_writes_the_personal_mode_file() -> None:
    """AF6: the router greets a person without it as a new teammate (S13)."""
    init = (SKILL / "playbooks/init.md").read_text(encoding="utf-8")
    write_step = init.split("\n3. ", 1)[1].split("\n4. ", 1)[0]
    assert "`mode` file" in write_step


def test_no_profile(tmp_path: Path) -> None:
    result = _run(tmp_path)
    assert result.returncode == 1
    assert "missing .tientien/profile.yaml (run init)" in result.stdout


def test_an_open_quote_in_a_flow_list_is_an_error(tmp_path: Path) -> None:
    """Read on, it would join two items into one without a word."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien/profile.yaml").write_text(
        'done: x\nauthority: ["A.md, B.md]\n', encoding="utf-8"
    )
    result = _run(tmp_path, "profile")
    assert result.returncode == 2
    assert "line 2: a quote is not closed" in result.stderr


def test_a_missing_temporary_folder_hides_no_problem(tmp_path: Path) -> None:
    """D23: the check wrote what it found to a file there, and said `ok`."""
    root = _fixture(tmp_path)
    (root / "h.sh").unlink()
    result = _run(root, TMPDIR="/no/such/folder")
    assert result.returncode == 1, result.stdout
    assert "settings.json: hook script not found `h.sh`" in result.stdout
    assert result.stderr == ""


def _read(root: Path, line: str) -> subprocess.CompletedProcess[str]:
    (root / ".tientien").mkdir(exist_ok=True)
    text = f"authority: []\n{line}\n"
    (root / ".tientien/profile.yaml").write_text(text, encoding="utf-8")
    return _run(root, "profile")


# D28: read as YAML reads them.
@pytest.mark.parametrize(
    ("line", "items"),
    [
        ("tooling: ['Don''t use npm, use pnpm']", ["Don't use npm, use pnpm"]),
        ("tooling: [Don't use npm] # rule", ["Don't use npm"]),
        ('tooling: ["say \\"a, b\\"", c]', ['say "a, b"', "c"]),
        ("tooling: ['a # b'] # c", ["a # b"]),
    ],
)
def test_quotes_are_read_as_yaml_reads_them(
    tmp_path: Path, line: str, items: list[str]
) -> None:
    lines = _read(tmp_path, line).stdout.splitlines()
    assert [
        x[len("tooling[]=") :] for x in lines if x.startswith("tooling[]=")
    ] == items


# D42: each of these passed, or stopped with a shell error.
@pytest.mark.parametrize(
    ("line", "says"),
    [
        ("done:make check", "`done:` needs a space after the colon"),
        ("done: a\ndone: b", "`done` is there twice"),
        ("roles:\n  lead: claude\n  lead: codex", "`roles.lead` is there twice"),
        ("roles: {lead: claude, lead: codex}", "`roles.lead` is there twice"),
        ("tooling: ['open, x]", "a quote is not closed"),
    ],
)
def test_a_slip_in_the_profile_is_named(tmp_path: Path, line: str, says: str) -> None:
    result = _read(tmp_path, line)
    assert result.returncode == 2
    assert says in result.stderr


def test_a_plans_folder_with_a_space_is_read(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    _spaced_plans(root)
    (root / "my plans/p.md").write_text(
        "# Execution Plan: spaced\n\n## Progress\n\n- [ ] one\n", encoding="utf-8"
    )
    assert _run(root).returncode == 0
    hook = subprocess.run(
        [find_sh(), str(SKILL / "hooks/scripts/tt_hook.sh"), "session-state"],
        cwd=root,
        input="{}",
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)},
        check=False,
    )
    assert "my plans/p.md" in hook.stdout, hook.stdout + hook.stderr


def test_one_size_tier_alone_keeps_the_default_of_the_other(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    _profile(root, "bricks: []", "bricks: []\nsize_tiers: {small: 4}")
    result = _run(root)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stderr == ""


def test_the_host_itself_needs_no_consent(tmp_path: Path) -> None:
    """A user with Codex alone was told to consent to their own host."""
    root = _fixture(tmp_path)
    roles = "bricks: []\nroles: {lead: codex, builder: codex}"
    _profile(root, "bricks: []", roles)
    result = _run(root)
    assert result.returncode == 0, result.stdout + result.stderr
    _profile(root, "builder: codex", "builder: claude")
    result = _run(root)
    assert "`anthropic` is not in `data_consent`" in result.stdout
