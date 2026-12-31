"""tt-doctor (dev tooling) passes on this repo and on a clean fixture, and fails
on planted breaks. A user's project checks live in test_tt_check.py."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import run_here

REPO = Path(__file__).resolve().parents[1]
DOCTOR = REPO / "scripts/doctor.py"
sys.path.insert(0, str(REPO / "scripts"))

import doctor
from common import run_main

PROFILE = """\
language: {chat: vi, files: en}
authority: [AGENTS.md]
done: make check
plans: plans
bricks: []
project_terms: [acme]
"""
CATALOG = """\
bricks:
  ecc: {source: repo, names: ["ecc:"]}
  codex: {source: repo, names: ["codex:", "/codex:"], second_model: true}
hosts:
  claude-code: ["isolation:"]
  codex: ["codex exec"]
runtimes:
  codex: {provider: openai}
capabilities:
  explore:
    fallback: fallbacks/explore/FALLBACK.md
    candidates:
      - {brick: ecc, kind: agent, use: "ecc:code-explorer", start: model, hosts: [claude-code]}
      - {brick: codex, kind: command, use: "/codex:review", start: user, hosts: [claude-code]}
helpers:
"""
# appended to CATALOG: one helper with one candidate (fields as in the catalog)
HELPER = "  {name}:\n    - {{{fields}, kind: agent, hosts: [claude-code]}}\n"


def _helper(name: str, fields: str) -> str:
    return CATALOG + HELPER.format(name=name, fields=fields)


WORK_TYPES = "".join(
    f"| {x} | row |\n"
    for x in [f"S{n}" for n in range(1, 22)] + [f"W{n}" for n in range(1, 9)]
)


def _run(
    root: Path, skill: Path | None = None, new_python: bool = False
) -> subprocess.CompletedProcess[str]:
    args = [str(DOCTOR), str(root)]
    if skill:
        args += ["--skill", str(skill)]
    if not new_python:
        return run_here(lambda: run_main("tt-doctor", doctor.main), args)
    return subprocess.run(
        [sys.executable, *args],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _fixture(tmp: Path) -> tuple[Path, Path]:
    skill = tmp / "skill"
    _write(skill / "SKILL.md", "Read `core/principles.md`; route `cap:explore`.\n")
    _write(skill / "worker.md", "Brief.\n")
    _write(skill / "core" / "principles.md", "Log to `.tientien/state/f.md`.\n")
    _write(skill / "catalog" / "bricks.yaml", CATALOG)
    _write(
        skill / "fallbacks" / "explore" / "FALLBACK.md",
        "Read.\n\n## Done check\n\nCited.\n",
    )
    _write(skill / "references" / "work-types.md", WORK_TYPES)
    _write(tmp / ".tientien" / "state" / "f.md", "")
    _write(tmp / ".tientien" / "profile.yaml", PROFILE)
    return tmp, skill


def test_this_repo_is_healthy() -> None:
    result = _run(REPO)
    assert result.returncode == 0, result.stdout + result.stderr


def test_private_paths_need_not_exist(tmp_path: Path) -> None:
    """R24, R37: git ignores them, so a clean checkout has none; any other
    name in the state folder is still a slip (`test_planted_break_fails`)."""
    root, skill = _fixture(tmp_path)
    names = "`.tientien/state/`, `.tientien/state/friction.md`"
    _write(skill / "core/principles.md", f"{names}, `.tientien/profile.local.yaml`\n")
    (root / ".tientien/state/f.md").unlink()
    (root / ".tientien/state").rmdir()
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


def test_clean_fixture_passes(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(
        skill / "adapters" / "hosts" / "claude-code.md", "Use isolation: worktree.\n"
    )
    result = _run(root, skill, new_python=True)
    assert result.returncode == 0, result.stdout


def test_no_profile_still_checks_the_skill(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    (root / ".tientien/profile.yaml").unlink()
    assert _run(root, skill).returncode == 0  # `.tientien/` refs not checked
    _write(skill / "core" / "principles.md", "Push to `main`.\n")
    result = _run(root, skill)
    assert result.returncode == 1
    assert "SPEC R8" in result.stdout


@pytest.mark.parametrize(
    ("break_it", "message"),
    [
        (lambda r, s: (s / "SKILL.md").write_text("x\n" * 101), "101 lines"),
        (lambda r, s: (s / "core" / "principles.md").unlink(), "core/principles.md"),
        (lambda r, s: (r / ".tientien/state/f.md").unlink(), ".tientien/state/f.md"),
        (lambda r, s: (s / "worker.md").write_text("Run acme."), "term `acme`"),
        (lambda r, s: (s / "worker.md").unlink(), "missing `worker.md`"),
        (lambda r, s: _write(s / "scripts" / "x.py", ""), "SPEC R54"),
    ],
)
def test_planted_break_fails(
    tmp_path: Path, break_it: Callable[[Path, Path], object], message: str
) -> None:
    root, skill = _fixture(tmp_path)
    break_it(root, skill)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


@pytest.mark.parametrize(
    ("rel", "text", "message"),
    [
        ("core/principles.md", "Use `ecc:orch-x`.\n", "brick name `ecc:`"),
        ("playbooks/ship.md", "Type /codex:review.\n", "brick name `/codex:`"),
        ("references/agents.md", "Set isolation: worktree.\n", "host term"),
        ("SKILL.md", "Route `cap:nope`.\n", "unknown capability `nope`"),
        (
            "catalog/bricks.yaml",
            _helper("plan", "brick: zzz, use: z, start: model"),
            "unknown brick `zzz`",
        ),
    ],
)
def test_engine_leak_fails(tmp_path: Path, rel: str, text: str, message: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


SESSION_CAP = """\
  session:
    fallback: fallbacks/session/FALLBACK.md
    candidates:
      - {brick: ecc, kind: command, use: "ecc:save-session", start: model, hosts: [claude-code]}
"""
ECC_ADDS = (
    '  ecc: {{source: repo, names: ["ecc:"], repository: r, commit: abc1234,'
    " install: i, adds: {{hooks: [], mcp: [], packages: [], network: [],"
    " files: [{files}]}}}}\n"
)


@pytest.mark.parametrize(
    ("files", "fails"),
    [
        ("~/.claude/session-data/", True),  # ECC's save-session (2026-12-22)
        ("", False),  # a brick that writes nothing outside the repo
    ],
)
def test_session_candidate_keeps_state_in_repo(
    tmp_path: Path, files: str, fails: bool
) -> None:
    """AU19, P7: resume reads the plan, not a vendor's session folder."""
    root, skill = _fixture(tmp_path)
    catalog = CATALOG.replace(
        '  ecc: {source: repo, names: ["ecc:"]}\n', ECC_ADDS.format(files=files)
    ).replace("helpers:\n", SESSION_CAP + "helpers:\n")
    _write(skill / "catalog" / "bricks.yaml", catalog)
    _write(
        skill / "fallbacks" / "session" / "FALLBACK.md",
        "Save.\n\n## Done check\n\nOk.\n",
    )
    result = _run(root, skill)
    assert (result.returncode == 1) is fails, result.stdout
    assert ("keeps state outside the repo" in result.stdout) is fails


def test_capability_without_catalog_fails(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    (skill / "catalog" / "bricks.yaml").unlink()
    result = _run(root, skill)
    assert result.returncode == 1
    assert "unknown capability `explore`" in result.stdout


# SPEC R40: each check has a positive proof (a correct case passes) and a
# negative proof (the past mistake fails with a message naming the rule).


@pytest.mark.parametrize(
    ("rel", "text"),
    [
        ("core/autonomy.md", "The Lead runs in the main thread.\n"),
        ("core/autonomy.md", "Never commit on the default branch; read it from git.\n"),
        ("adapters/hosts/claude-code.md", "Use isolation: worktree.\n"),  # own host
        # a runtime's terms in its provider's second-model adapter (R34)
        ("adapters/second-model/openai.md", "Never a bare codex exec.\n"),
        ("references/agents.md", "Ask the user before sending diffs.\n"),
    ],
)
def test_r40_correct_text_passes(tmp_path: Path, rel: str, text: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("rel", "text", "message"),
    [  # each line is a real past mistake from the 2026-12-10 review (D1, D4)
        ("core/autonomy.md", "Never commit to `main`; branch first.\n", "SPEC R8"),
        (
            "catalog/bricks.yaml",
            _helper(
                "review", 'brick: codex, use: "/codex:review --base main", start: user'
            ),
            "default branch written as `--base main`",
        ),
        ("playbooks/ship.md", "6. On a new branch from master: move it.\n", "SPEC R8"),
        (
            "adapters/second-model/openai.md",
            "The user approved sending this repo's diffs to OpenAI.\n",
            "one user's consent",
        ),
        ("references/windows.md", "Logs live in C:\\Users\\tien\\logs.\n", "SPEC P2"),
        (
            "adapters/second-model/openai.md",
            "Set isolation: worktree.\n",
            "outside the `claude-code`",
        ),
        # R34: a flat adapters/<host>.md is no longer any host's adapter
        ("adapters/codex.md", "Run codex exec.\n", "outside the `codex`"),
        (
            "catalog/bricks.yaml",
            _helper("rescue", 'brick: codex, use: "codex:r", start: model'),
            "SPEC R18",
        ),
    ],
)
def test_r40_past_mistake_fails(
    tmp_path: Path, rel: str, text: str, message: str
) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / rel, text)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


def test_second_model_with_start_ask_passes(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(
        skill / "catalog" / "bricks.yaml",
        _helper("rescue", 'brick: codex, use: "codex:r", start: ask'),
    )
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


def test_invalid_catalog_yaml_is_one_line(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", "bricks: [unclosed\n")
    result = _run(root, skill)
    assert result.returncode == 2
    assert result.stderr.startswith("tt-doctor: ")
    assert "invalid YAML line" in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1


# SPEC R9, R10, R33: the catalog's shape. Positive proof: this repo's catalog
# and the fixture pass (above). Negative proofs: each past or likely mistake.
SHAPE = CATALOG.replace("helpers:\n", "")


def _cap(body: str) -> str:
    return SHAPE.replace("helpers:", "") + "  review:\n" + body + "helpers:\n"


@pytest.mark.parametrize(
    ("catalog", "message"),
    [
        (  # D11: a reviewer picked by position, not by stack
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: model,"
                " hosts: [claude-code], when: {language: go}}\n"
            ),
            "`when` key `language`",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: model,"
                " hosts: [claude-code], when: {flag: rewrite}}\n"
            ),
            "`when.flag` cannot be `rewrite`",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: plugin, use: r, start: model, hosts: [claude-code]}\n"
            ),
            "needs `kind`",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: model}\n"
            ),
            "`hosts` lists where it was checked",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: model, hosts: [vscode]}\n"
            ),
            "unknown host `vscode`",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: now, hosts: [claude-code]}\n"
            ),
            "`start` must be one of",
        ),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, use: r, start: model, hosts: [claude-code],"
                " chain: [{kind: agent, use: a}]}\n"
            ),
            "`chain` is a non-empty list, without `use`",
        ),
        (
            _cap("    fallback: fallbacks/nope/FALLBACK.md\n    candidates: []\n"),
            "fallback `fallbacks/nope/FALLBACK.md` does not exist",
        ),
        (_cap("    runs: some\n    candidates: []\n"), "`runs` is `first` or `all`"),
        (_cap("    - {brick: ecc}\n"), "capability `review` must be a mapping"),
        (_cap("    candidates: []\n    cost: 3\n"), "unknown key `cost`"),
        (
            _cap("    candidates: []\n"),
            "capability `review` has no `fallback` (SPEC R33)",
        ),
    ],
)
def test_catalog_shape_mistake_fails(
    tmp_path: Path, catalog: str, message: str
) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", catalog)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        (", after: specify", ""),
        (", covers: [review]", ""),
        (", after: nope", "`after` names unknown capability `nope`"),
        (", covers: [nope]", "`covers` lists known capabilities"),
        (", covers: []", "`covers` lists known capabilities"),
    ],
)
def test_catalog_after_and_covers(tmp_path: Path, extra: str, message: str) -> None:
    """AU6, AU9: phase order and coverage name real capabilities."""
    root, skill = _fixture(tmp_path)
    _write(
        skill / "fallbacks" / "review" / "FALLBACK.md", "Review.\n## Done check\nok\n"
    )
    _write(
        skill / "fallbacks" / "specify" / "FALLBACK.md", "Spec.\n## Done check\nok\n"
    )
    body = (
        "    fallback: fallbacks/review/FALLBACK.md\n    candidates:\n"
        "      - {brick: ecc, kind: agent, use: g, start: model, hosts: [claude-code]"
        + extra
        + "}\n  specify:\n    fallback: fallbacks/specify/FALLBACK.md\n    candidates: []\n"
    )
    _write(skill / "catalog" / "bricks.yaml", _cap(body))
    result = _run(root, skill)
    if message:
        assert result.returncode == 1
        assert message in result.stdout
    else:
        assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("cap", "candidate", "message"),
    [
        (  # AU10: a writer agent that solo could start
            "document",
            "{brick: ecc, kind: agent, use: w, start: model, hosts: [claude-code]}",
            "`document` candidate 1 starts agent `w` outside team",
        ),
        (
            "document",
            (
                "{brick: ecc, start: model, hosts: [claude-code],"
                " chain: [{kind: skill, use: a}, {kind: agent, use: w}]}"
            ),
            "`document` candidate 1 starts agent `w` outside team",
        ),
        (
            "document",
            (
                "{brick: ecc, kind: agent, use: w, start: model, hosts: [claude-code],"
                " when: {mode: team}}"
            ),
            "",
        ),
        (
            "document",
            "{brick: ecc, kind: skill, use: s, start: model, hosts: [claude-code]}",
            "",
        ),
        (
            "document",
            "{brick: ecc, kind: agent, use: w, start: user, hosts: [claude-code]}",
            "",
        ),
        (  # read-only phases may start agents in solo (R18, D4 of modes-v2)
            "review",
            "{brick: ecc, kind: agent, use: r, start: model, hosts: [claude-code]}",
            "",
        ),
    ],
)
def test_writer_agent_is_team_only(
    tmp_path: Path, cap: str, candidate: str, message: str
) -> None:
    """SPEC R18: in solo only read-only subagents start on their own."""
    root, skill = _fixture(tmp_path)
    _write(skill / "fallbacks" / cap / "FALLBACK.md", "Do.\n## Done check\nok\n")
    body = (
        f"  {cap}:\n    fallback: fallbacks/{cap}/FALLBACK.md\n"
        f"    candidates:\n      - {candidate}\n"
    )
    _write(skill / "catalog" / "bricks.yaml", SHAPE + body + "helpers:\n")
    result = _run(root, skill)
    if message:
        assert result.returncode == 1
        assert message in result.stdout
    else:
        assert result.returncode == 0, result.stdout


def test_catalog_chain_and_when_pass(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(
        skill / "fallbacks" / "review" / "FALLBACK.md", "Review.\n## Done check\nok\n"
    )
    body = (
        "    fallback: fallbacks/review/FALLBACK.md\n    runs: all\n    candidates:\n"
        "      - {brick: ecc, kind: agent, use: g, start: model, hosts: [claude-code],"
        " when: {stack: go}}\n"
        "      - {brick: ecc, start: model, hosts: [claude-code, codex],"
        " chain: [{kind: skill, use: a}, {kind: agent, use: b}]}\n"
    )
    _write(skill / "catalog" / "bricks.yaml", _cap(body))
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


# Engines as data (v0.4, SPEC section 5.2, R32): a pack's entry is complete.
PACK = '  newpack: {{source: plugin, plugin: newpack, names: ["np:"]{extra}}}\n'
SERVE = '      - {brick: newpack, kind: skill, use: "np:plan", start: model, hosts: [claude-code]}\n'
PINNED = (
    ', repository: https://example.org/np, commit: 0123abc, install: "add np",'
    " adds: {hooks: [], mcp: [], packages: [], network: [], files: []}"
)


def _pack(extra: str = "", serves: bool = True) -> str:
    text = CATALOG.replace("hosts:\n", PACK.format(extra=extra) + "hosts:\n", 1)
    if serves:
        text = text.replace(
            "start: model, hosts: [claude-code]}\n",
            "start: model, hosts: [claude-code]}\n" + SERVE,
            1,
        )
    return text


def test_new_pack_as_data_passes(tmp_path: Path) -> None:
    """C3: a pack added as catalog data only, recommendable, needs no code."""
    root, skill = _fixture(tmp_path)
    _write(
        skill / "catalog" / "bricks.yaml",
        _pack(PINNED + ", gates: {keeps: [design], replaced: [commit]}"),
    )
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("catalog", "message"),
    [
        (
            CATALOG.replace('{source: repo, names: ["ecc:"]}', '{names: ["ecc:"]}'),
            "brick `ecc`: `source` must be one of",
        ),
        (_pack().replace("plugin: newpack, ", ""), "`source: plugin` needs `plugin`"),
        (
            _pack().replace('names: ["np:"]', "names: []"),
            "`names` lists how its skills are recognised",
        ),
        (
            _pack(", gates: {kept: [design]}"),
            "`gates` is {keeps: [...], replaced: [...]}",
        ),
        (
            _pack(", commit: 0123abc"),
            "recommendable needs all four; missing `repository`, `install`, `adds`",
        ),
        (
            _pack(PINNED.replace("0123abc", "main")),
            "`commit` must be a pinned hash, not `main`",
        ),
        (
            _pack(PINNED.replace("files: [], ", "").replace(", files: []", "")),
            "`adds` lists each of",
        ),
        (_pack(", cost: 3"), "brick `newpack`: unknown key `cost`"),
        (_pack(serves=False), "brick `newpack` serves no capability or helper"),
        (
            _cap(
                "    candidates:\n      - {brick: ecc, kind: agent, use: r, start: model,"
                " hosts: [claude-code], when: {mode: pair}}\n"
            ),
            "`when.mode` cannot be `pair`",
        ),
    ],
)
def test_pack_entry_mistake_fails(tmp_path: Path, catalog: str, message: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", catalog)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout


def test_the_router_is_the_only_skill_shipped() -> None:
    """D33, D46: a host lists every SKILL.md, so `plan` or `review` stood in its
    menu beside the router, without its gates."""
    skill = REPO / "skills/tientien-mode"
    assert list(skill.rglob("SKILL.md")) == [skill / "SKILL.md"]
    text = (skill / "agents/openai.yaml").read_text(encoding="utf-8")
    assert text.endswith("policy:\n  allow_implicit_invocation: false\n")


@pytest.mark.parametrize("where", ["fallbacks/explore", "playbooks/deep/er"])
def test_a_second_skill_file_fails(tmp_path: Path, where: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / where / "SKILL.md", "Do.\n\n## Done check\n\nOk.\n")
    result = _run(root, skill)
    assert result.returncode == 1
    assert f"{where}/SKILL.md: offered as a skill of its own" in result.stdout


@pytest.mark.parametrize(
    ("old", "new", "says"),
    [
        ("Write.", "Write.", ""),
        ("name: report", "name: other", "its `name` is not `report`"),
        ("## Done check", "## End", "has no `## Done check`"),
        ("`core/principles.md`", "`core/gone.md`", "names missing `core/gone.md`"),
        ("Write.", "Use isolation: worktree.", "`isolation:` in a portable"),
        ("Write.", "Start from `main`.", "default branch written as"),
    ],
)
def test_a_skill_beside_the_router_is_checked(
    tmp_path: Path, old: str, new: str, says: str
) -> None:
    root, skill = _fixture(tmp_path)
    good = (
        "---\nname: report\ndescription: x\n---\n\nWrite. See `core/principles.md`.\n"
        "\n## Done check\n\nOk.\n"
    )
    assert old in good
    _write(tmp_path / "report/SKILL.md", good.replace(old, new))
    assert _run(root, skill).returncode == 0  # somebody's own skill, not shipped
    _write(
        tmp_path / ".codex-plugin/plugin.json", '{"skills": ["./skill", "./report"]}'
    )
    result = _run(root, skill)
    assert result.returncode == (1 if says else 0), result.stdout
    assert says in result.stdout


def test_fallback_without_done_check_fails(tmp_path: Path) -> None:
    """SPEC R33: a fallback is a file with steps and its own done check."""
    root, skill = _fixture(tmp_path)
    _write(skill / "fallbacks" / "explore" / "FALLBACK.md", "Read the code.\n")
    result = _run(root, skill)
    assert result.returncode == 1
    assert "has no `## Done check`" in result.stdout


def test_missing_situation_row_fails(tmp_path: Path) -> None:
    """SPEC R2, R47 (acceptance B1): S1-S21 and W1-W8 each have a row."""
    root, skill = _fixture(tmp_path)
    _write(
        skill / "references" / "work-types.md", WORK_TYPES.replace("| S17 |", "| SX |")
    )
    result = _run(root, skill)
    assert result.returncode == 1
    assert "no row for S17" in result.stdout


# AU24 (plan au24-strategy.md ST-A5): the host itself as a brick. Never
# installed, so no plugin or R32 fields; its candidates run on that host only.
HOST_BRICK = '  claude-code: {{source: host, host: claude-code, names: ["code-review"]{extra}}}\n'
HOST_SERVE = (
    '      - {{brick: claude-code, kind: skill, use: "code-review", start: model,'
    " hosts: [{on}]}}\n"
)


def _host_brick(extra: str = "", on: str = "claude-code") -> str:
    text = CATALOG.replace("hosts:\n", HOST_BRICK.format(extra=extra) + "hosts:\n", 1)
    return text.replace(
        "start: user, hosts: [claude-code]}\n",
        "start: user, hosts: [claude-code]}\n" + HOST_SERVE.format(on=on),
        1,
    )


def test_host_brick_passes(tmp_path: Path) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", _host_brick())
    result = _run(root, skill)
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("catalog", "message"),
    [
        (
            _host_brick().replace("host: claude-code, ", ""),
            "`source: host` needs `host` (a key of `hosts`)",
        ),
        (
            _host_brick().replace("host: claude-code, ", "host: vim, "),
            "`source: host` needs `host` (a key of `hosts`)",
        ),
        (
            _host_brick(", plugin: x"),
            "`source: host` is never installed; drop `plugin`",
        ),
        (
            _host_brick(PINNED),
            "`source: host` is never installed; drop `repository`, `commit`, `install`, `adds`",
        ),
        (
            _host_brick(on="claude-code, codex"),
            "runs only on its brick's host `claude-code`",
        ),
        (
            _pack(", host: claude-code"),
            "brick `newpack`: `host` is only for `source: host`",
        ),
    ],
)
def test_host_brick_mistake_fails(tmp_path: Path, catalog: str, message: str) -> None:
    root, skill = _fixture(tmp_path)
    _write(skill / "catalog" / "bricks.yaml", catalog)
    result = _run(root, skill)
    assert result.returncode == 1
    assert message in result.stdout
