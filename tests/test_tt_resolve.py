"""tt_resolve.sh: the catalog resolved for one profile and host (SPEC R10,
P18; plan catalog-v2 CV1, CV2). Each case pairs what resolves with what is
dropped and why, so the script proves both directions (R28)."""

import subprocess
from pathlib import Path

import pytest
from conftest import find_sh

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/tientien-mode"
RESOLVE = SKILL / "scripts/tt_resolve.sh"

CATALOG = """\
# A trimmed catalog in the shipped shape.
bricks:
  alpha:
    source: plugin
    install: /plugin install alpha
  beta:
    source: repo
capabilities:
  clarify:
    fallback: fallbacks/clarify/FALLBACK.md
    candidates:
      - {brick: alpha, kind: skill, use: "alpha:clarify", start: model, hosts: [h1]}
      - {brick: beta, kind: skill, use: "beta-clarify", start: model, hosts: [h1], notes: "brick: gamma, use: \\"x\\""}
  specify:
    fallback: fallbacks/specify/FALLBACK.md
    candidates:
      - {brick: beta, kind: skill, use: "beta-specify", start: model, hosts: [h1]}
  implement:
    fallback: fallbacks/implement/FALLBACK.md
    candidates:
      - {brick: alpha, kind: skill, use: "alpha:tdd", start: model, hosts: [h1], when: {flag: change}}
      - {brick: beta, start: model, hosts: [h1], chain: [{kind: skill, use: "beta-impl"}, {kind: skill, use: "beta-converge"}]}
  review:
    fallback: fallbacks/review/FALLBACK.md
    runs: all
    candidates:
      - {brick: alpha, kind: agent, use: "alpha:py", start: model, hosts: [h1], when: {stack: python}}
      - {brick: alpha, kind: agent, use: "alpha:code", start: model, hosts: [h1]}
      - {brick: alpha, kind: agent, use: "alpha:far", start: model, hosts: [h2]}
  session:
    fallback: fallbacks/session/FALLBACK.md
    candidates:
      - {brick: alpha, kind: skill, use: "alpha:team-save", start: model, hosts: [h1], when: {mode: team}}
  explain:
    fallback: fallbacks/explain/FALLBACK.md
    candidates: []

helpers:
  lookup:
    - {brick: alpha, kind: agent, use: "alpha:lookup", start: model, hosts: [h1]}
"""


def _resolve(
    tmp: Path, profile: str, *args: str, catalog: str = CATALOG, mode: str = ""
) -> subprocess.CompletedProcess[str]:
    (tmp / ".tientien" / "state").mkdir(parents=True, exist_ok=True)
    (tmp / ".tientien" / "profile.yaml").write_text(
        "schema: 1\ndone: x\n" + profile, encoding="utf-8"
    )
    if mode:
        (tmp / ".tientien" / "state" / "mode").write_text(mode + "\n", "utf-8")
    cat = tmp / "catalog.yaml"
    cat.write_text(catalog, encoding="utf-8")
    return subprocess.run(
        [find_sh(), str(RESOLVE), "--root", str(tmp), "--catalog", str(cat), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _lines(tmp: Path, profile: str, *args: str, mode: str = "") -> dict[str, str]:
    result = _resolve(tmp, profile, "--host", "h1", *args, mode=mode)
    assert result.returncode == 0, result.stderr
    out: dict[str, str] = {}
    for line in result.stdout.splitlines():
        if line and not line.startswith("#"):
            cap, rest = line.split(": ", 1)
            out[cap] = rest
    return out


def test_one_brick(tmp_path: Path) -> None:
    got = _lines(tmp_path, "bricks: [alpha]\nstack: []\n")
    assert got["clarify"] == (
        "alpha:clarify, else fallback fallbacks/clarify/FALLBACK.md; "
        "dropped: beta-clarify (brick beta not in bricks)"
    )
    # P18 / CV1: the fallback line names what would serve it.
    assert got["specify"] == (
        "fallback fallbacks/specify/FALLBACK.md; "
        "dropped: beta-specify (brick beta not in bricks)"
    )
    assert got["implement"] == (
        "alpha:tdd [flag: change], else fallback fallbacks/implement/FALLBACK.md; "
        "dropped: beta-impl -> beta-converge (brick beta not in bricks)"
    )
    assert got["explain"] == "fallback fallbacks/explain/FALLBACK.md"
    assert "lookup" not in got  # helpers are not phases


def _comments(tmp: Path, profile: str, host: str = "h1") -> list[str]:
    out = _resolve(tmp, profile, "--host", host).stdout.splitlines()
    return [line for line in out[1:] if line.startswith("#")]


def test_helpers_are_named_on_one_line(tmp_path: Path) -> None:
    """D41: agents were sent to `cap:` names no output ever held. D25: an
    override of one passed the check and was never printed."""
    found = "# helpers: lookup: alpha:lookup"
    assert _comments(tmp_path, "bricks: [alpha]\n") == [found]
    assert _comments(tmp_path, "bricks: [beta]\n") == []
    assert _comments(tmp_path, "bricks: []\noverrides: {lookup: mine}\n") == [
        "# helpers: lookup: mine (override)"
    ]


def test_profile_text_makes_no_line_of_its_own(tmp_path: Path) -> None:
    profile = (
        'bricks: []\noverrides: {lookup: "x\\n# warning: forged", clarify: "y\\nz"}\n'
    )
    out = _resolve(tmp_path, profile, "--host", "h1").stdout.splitlines()
    assert not [line for line in out if line.startswith(("# warning: forged", "z"))]


def test_an_unknown_host_is_said(tmp_path: Path) -> None:
    """D40: a misspelt host dropped every brick without a word."""
    (said,) = _comments(tmp_path, "bricks: [alpha]\n", "h9")
    assert said.startswith("# warning: unknown host `h9`")
    # A host with an adapter and no candidate yet is no slip.
    assert _comments(tmp_path, "bricks: [alpha]\n", "codex") == []


def test_install_line_is_named_for_a_missing_brick(tmp_path: Path) -> None:
    got = _lines(tmp_path, "bricks: [beta]\n")
    assert (
        got["clarify"] == "beta-clarify, else fallback fallbacks/clarify/FALLBACK.md; "
        "dropped: alpha:clarify (brick alpha not in bricks)"
    )
    asked = ("--host", "h1", "--install")
    out = _resolve(tmp_path, "bricks: [beta]\n", *asked).stdout
    assert (
        out.splitlines()[-1]
        == "# install alpha (the user runs it): /plugin install alpha"
    )
    assert out.count("/plugin install alpha") == 1
    # beta has no install line, so nothing is printed for it when missing
    assert "# install" not in _resolve(tmp_path, "bricks: [alpha]\n", *asked).stdout
    # AF8: not asked, or no candidate of it runs on this host: no line
    unasked = _resolve(tmp_path, "bricks: [beta]\n", "--host", "h1").stdout
    assert "# install" not in unasked
    other = _resolve(tmp_path, "bricks: [beta]\n", "--host", "h3", "--install")
    assert "# install" not in other.stdout


def test_first_brick_in_the_profile_wins(tmp_path: Path) -> None:
    got = _lines(tmp_path, "bricks: [beta, alpha]\n")
    assert got["clarify"] == (
        "beta-clarify, else fallback fallbacks/clarify/FALLBACK.md; "
        "dropped: alpha:clarify (brick alpha listed after beta)"
    )
    assert got["implement"] == (
        "beta-impl -> beta-converge, else fallback fallbacks/implement/FALLBACK.md; "
        "dropped: alpha:tdd (brick alpha listed after beta)"
    )


def test_no_bricks(tmp_path: Path) -> None:
    got = _lines(tmp_path, "bricks: []\n")
    assert got["clarify"].startswith(
        "fallback fallbacks/clarify/FALLBACK.md; dropped: "
    )
    assert got["review"].startswith("fallback fallbacks/review/FALLBACK.md; dropped: ")


@pytest.mark.parametrize(
    ("stack", "review"),
    [
        (
            "stack: [python]\n",
            (
                "all of alpha:py, alpha:code, else fallback fallbacks/review/FALLBACK.md; "
                "dropped: alpha:far (not on h1)"
            ),
        ),
        (
            "",  # init found no stack: the stack reviewer never resolves
            (
                "all of alpha:code, else fallback fallbacks/review/FALLBACK.md; "
                "dropped: alpha:py (needs stack python), "
                "alpha:far (not on h1)"
            ),
        ),
    ],
)
def test_review_runs_every_match(tmp_path: Path, stack: str, review: str) -> None:
    assert _lines(tmp_path, "bricks: [alpha]\n" + stack)["review"] == review


def test_mode_from_the_state_file_beats_the_profile(tmp_path: Path) -> None:
    profile = "bricks: [alpha]\nmode: solo\n"
    solo = _lines(tmp_path, profile)
    assert solo["session"] == (
        "fallback fallbacks/session/FALLBACK.md; dropped: alpha:team-save (needs mode team)"
    )
    assert _lines(tmp_path, profile, mode="team")["session"] == (
        "alpha:team-save, else fallback fallbacks/session/FALLBACK.md"
    )


def test_override_wins(tmp_path: Path) -> None:
    got = _lines(tmp_path, "bricks: [alpha]\noverrides: {specify: my-spec}\n")
    assert got["specify"] == (
        "my-spec (override), else fallback fallbacks/specify/FALLBACK.md; "
        "dropped: beta-specify (brick beta not in bricks)"
    )


def test_header_names_what_the_agent_still_checks(tmp_path: Path) -> None:
    out = _resolve(tmp_path, "bricks: [alpha]\n", "--host", "h1").stdout
    assert out.splitlines()[0].startswith("# host h1, mode solo, bricks alpha")
    assert "listed in this session" in out.splitlines()[0]


@pytest.mark.parametrize(
    ("args", "profile"),
    [((), "bricks: []\n"), (("--host", "h1"), None)],
    ids=["no-host", "no-profile"],
)
def test_usage_errors(
    tmp_path: Path, args: tuple[str, ...], profile: str | None
) -> None:
    if profile is None:
        cat = tmp_path / "catalog.yaml"
        cat.write_text(CATALOG, encoding="utf-8")
        result = subprocess.run(
            [
                find_sh(),
                str(RESOLVE),
                "--root",
                str(tmp_path),
                "--catalog",
                str(cat),
                *args,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    else:
        result = _resolve(tmp_path, profile, *args)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.startswith("tt-resolve: ")


def test_the_shipped_catalog_resolves(tmp_path: Path) -> None:
    """The real catalog parses: every capability gets a line."""
    (tmp_path / ".tientien").mkdir()
    (tmp_path / ".tientien" / "profile.yaml").write_text(
        "schema: 1\ndone: x\nbricks: [ecc]\nstack: [python]\n", encoding="utf-8"
    )
    result = subprocess.run(
        [
            find_sh(),
            str(RESOLVE),
            "--root",
            str(tmp_path),
            "--host",
            "claude-code",
            "--install",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    caps = [
        ln.split(":", 1)[0]
        for ln in result.stdout.splitlines()[1:]
        if not ln.startswith("#")
    ]
    shipped = (SKILL / "catalog/bricks.yaml").read_text(encoding="utf-8")
    section = shipped.split("\ncapabilities:\n", 1)[1].split("\nhelpers:\n", 1)[0]
    expected = [
        ln.strip().rstrip(":")
        for ln in section.splitlines()
        if ln.startswith("  ") and not ln.startswith("   ") and ln.strip().endswith(":")
    ]
    assert caps == expected
    lines = dict(
        ln.split(": ", 1)
        for ln in result.stdout.splitlines()[1:]
        if not ln.startswith("#")
    )
    assert lines["review"].startswith("all of ecc:python-reviewer, ecc:code-reviewer")
    assert lines["specify"].startswith(
        "fallback fallbacks/specify/FALLBACK.md; dropped: "
    )
    assert "# install spec-kit (the user runs it): uvx " in result.stdout


ORDERED = """\
bricks:
  alpha:
    source: plugin
  beta:
    source: repo
capabilities:
  clarify:
    fallback: fallbacks/clarify/FALLBACK.md
    candidates:
      - {brick: zeta, kind: skill, use: "z", start: model, hosts: [h1]}
      - {brick: beta, kind: skill, use: "beta-ask", start: model, hosts: [h1], after: specify}
      - {brick: alpha, kind: skill, use: "alpha:brainstorm", start: model, hosts: [h1], covers: [specify]}
"""


@pytest.mark.parametrize(
    ("bricks", "clarify"),
    [
        (
            "[beta, alpha]",
            (
                "beta-ask [after: specify], alpha:brainstorm [covers: specify], "
                "else fallback fallbacks/clarify/FALLBACK.md; "
                "dropped: z (brick zeta not in bricks)"
            ),
        ),
        (
            "[beta]",
            (
                "beta-ask [after: specify], else fallback fallbacks/clarify/FALLBACK.md; "
                "dropped: z (brick zeta not in bricks), "
                "alpha:brainstorm (brick alpha not in bricks)"
            ),
        ),
    ],
)
def test_after_and_covers(tmp_path: Path, bricks: str, clarify: str) -> None:
    """AU6: a candidate that needs a phase first is conditional, so what
    serves before that phase ran is named too; AU9: coverage is shown."""
    result = _resolve(tmp_path, f"bricks: {bricks}\n", "--host", "h1", catalog=ORDERED)
    assert result.stdout.splitlines()[1] == "clarify: " + clarify


def test_the_map_a_pack_example_prints_what_the_doc_says(tmp_path: Path) -> None:
    doc = (REPO / "docs/map-a-pack.md").read_text(encoding="utf-8")
    example = doc.split("```yaml\n", 1)[1].split("```", 1)[0]
    result = _resolve(
        tmp_path,
        "bricks: [acme]\nstack: [go]\n",
        "--host",
        "claude-code",
        catalog=example,
    )
    for line in result.stdout.splitlines()[1:]:
        assert f"`{line}`" in doc, line


# AU24 (plan au24-strategy.md ST-A1-A4): the host's built-ins as a brick
# the profile lists; they resolve last, only on that host.
HOST_CATALOG = (
    CATALOG.replace(
        "  beta:\n    source: repo\n",
        "  beta:\n    source: repo\n  h1:\n    source: host\n    host: h1\n",
    )
    .replace(
        '      - {brick: alpha, kind: agent, use: "alpha:far", start: model, hosts: [h2]}\n',
        '      - {brick: alpha, kind: agent, use: "alpha:far", start: model, hosts: [h2]}\n'
        '      - {brick: h1, kind: skill, use: "code-review", start: model, hosts: [h1]}\n',
    )
    .replace(
        '      - {brick: beta, kind: skill, use: "beta-specify", start: model, hosts: [h1]}\n',
        '      - {brick: beta, kind: skill, use: "beta-specify", start: model, hosts: [h1]}\n'
        '      - {brick: h1, kind: agent, use: "Explore", start: model, hosts: [h1]}\n',
    )
)


def _host_lines(tmp: Path, profile: str, host: str = "h1") -> dict[str, str]:
    result = _resolve(tmp, profile, "--host", host, catalog=HOST_CATALOG)
    assert result.returncode == 0, result.stderr
    return dict(
        line.split(": ", 1)
        for line in result.stdout.splitlines()
        if line and not line.startswith("#")
    )


def test_host_brick_serves_before_the_fallback(tmp_path: Path) -> None:
    got = _host_lines(tmp_path, "bricks: [h1]\n")
    assert got["review"] == (
        "all of code-review, else fallback fallbacks/review/FALLBACK.md; "
        "dropped: alpha:py (brick alpha not in bricks), "
        "alpha:code (brick alpha not in bricks), alpha:far (brick alpha not in bricks)"
    )
    assert got["specify"] == (
        "Explore, else fallback fallbacks/specify/FALLBACK.md; "
        "dropped: beta-specify (brick beta not in bricks)"
    )


def test_host_brick_comes_after_a_pack(tmp_path: Path) -> None:
    got = _host_lines(tmp_path, "bricks: [alpha, beta, h1]\n")
    assert got["review"] == (
        "all of alpha:code, code-review, else fallback fallbacks/review/FALLBACK.md; "
        "dropped: alpha:py (needs stack python), "
        "alpha:far (not on h1)"
    )
    assert (
        got["specify"] == "beta-specify, else fallback fallbacks/specify/FALLBACK.md; "
        "dropped: Explore (brick h1 listed after beta)"
    )


def test_host_brick_on_another_host_falls_back(tmp_path: Path) -> None:
    got = _host_lines(tmp_path, "bricks: [h1]\n", host="h2")
    assert got["specify"].startswith(
        "fallback fallbacks/specify/FALLBACK.md; dropped: "
    )
    assert "Explore (not on h2)" in got["specify"]


def test_host_brick_absent_changes_nothing(tmp_path: Path) -> None:
    plain = _resolve(tmp_path, "bricks: []\n", "--host", "h1").stdout
    with_host = _resolve(
        tmp_path, "bricks: []\n", "--host", "h1", catalog=HOST_CATALOG
    ).stdout
    for dropped in ("code-review", "Explore"):
        with_host = with_host.replace(f", {dropped} (brick h1 not in bricks)", "")
    assert with_host == plain


def test_root_is_required(tmp_path: Path) -> None:
    """D20: without --root the script stops with a reason, never a guess."""
    cat = tmp_path / "catalog.yaml"
    cat.write_text(CATALOG, encoding="utf-8")
    result = subprocess.run(
        [find_sh(), str(RESOLVE), "--host", "h1", "--catalog", str(cat)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 2
    assert result.stdout == ""
    assert "--root is required" in result.stderr


# AF8: an override obeys the rules a catalog candidate obeys.
SECOND = CATALOG.replace(
    "capabilities:\n",
    "  other-model:\n    source: plugin\n"
    '    names: ["other:", "/other:"]\n'
    "    second_model: true\n    provider: acme # who gets the diffs\n"
    "runtimes:\n  rt:\n    provider: acme\n"
    "capabilities:\n",
    1,
)


def _overridden(tmp: Path, profile: str) -> dict[str, str]:
    result = _resolve(tmp, profile, "--host", "h1", catalog=SECOND)
    assert result.returncode == 0, result.stderr
    return dict(
        line.split(": ", 1)
        for line in result.stdout.splitlines()
        if not line.startswith("#")
    )


@pytest.mark.parametrize(
    "use", ["other:rescue", "/other:review --base=x", "rt:m1", "rt"]
)
def test_a_second_model_override_needs_consent(tmp_path: Path, use: str) -> None:
    profile = f"bricks: [alpha]\noverrides:\n  clarify: '{use}'\n"
    refused = _overridden(tmp_path, profile)
    assert refused["clarify"] == (
        "alpha:clarify, else fallback fallbacks/clarify/FALLBACK.md; "
        f"dropped: {use} (override; acme not in data_consent), "
        "beta-clarify (brick beta not in bricks)"
    )
    # with consent the user still starts it (R18), so what serves until then
    # is named too
    allowed = _overridden(tmp_path, profile + "data_consent: [acme]\n")
    assert allowed["clarify"] == (
        f"{use} [second model, start: user] (override), alpha:clarify, "
        "else fallback fallbacks/clarify/FALLBACK.md; "
        "dropped: beta-clarify (brick beta not in bricks)"
    )


@pytest.mark.parametrize("use", ["another:rescue", "rtx", "my-other:x"])
def test_a_name_that_only_looks_like_a_second_model_wins(
    tmp_path: Path, use: str
) -> None:
    got = _overridden(tmp_path, f"bricks: [alpha]\noverrides: {{clarify: '{use}'}}\n")
    assert got["clarify"].startswith(f"{use} (override), else fallback ")


def test_an_override_names_every_reviewer_it_replaces(tmp_path: Path) -> None:
    profile = "bricks: [alpha]\nstack: [python]\noverrides: {review: my-reviewer}\n"
    assert _lines(tmp_path, profile)["review"] == (
        "my-reviewer (override), else fallback fallbacks/review/FALLBACK.md; "
        "dropped: alpha:py (overridden), alpha:code (overridden), "
        "alpha:far (not on h1)"
    )


@pytest.mark.parametrize("value", ["[a, b]", "[a]", "[]"])
def test_a_list_override_is_refused(tmp_path: Path, value: str) -> None:
    profile = f"bricks: [alpha]\noverrides:\n  review: {value}\n"
    result = _resolve(tmp_path, profile, "--host", "h1")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "`overrides.review` must be one skill or agent, not a list" in result.stderr


def test_every_shipped_winner_names_its_fallback(tmp_path: Path) -> None:
    catalog = (SKILL / "catalog/bricks.yaml").read_text(encoding="utf-8")
    profile = "bricks: [ecc, claude-code]\nstack: [python]\n"
    out = _resolve(tmp_path, profile, "--host", "claude-code", catalog=catalog).stdout
    for line in out.splitlines():
        if line.startswith("#"):
            continue
        fallback = line.split("fallback ", 1)[1].split(";")[0]
        assert (SKILL / fallback).is_file(), line
