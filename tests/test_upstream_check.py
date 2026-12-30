"""upstream_check.py: catalog pins against upstream (catalog-v2 CV9). The
GitHub API is replaced by a dict, so no network is used."""

import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import upstream_check as uc

CATALOG = """\
bricks:
  alpha:
    source: plugin
    names: ["alpha:"]
    repository: https://github.com/o/alpha
    commit: 1111111aaaa
  beta:
    source: repo
    names: ["beta-"]
    repository: https://github.com/o/beta.git
    commit: 2222222bbbb
  local:
    source: repo
capabilities:
  plan:
    fallback: fallbacks/plan/FALLBACK.md
    candidates:
      - {brick: alpha, kind: command, use: "alpha:plan", start: model, hosts: [h]}
      - {brick: beta, kind: skill, use: "beta-plan", start: model, hosts: [h]}
  review:
    fallback: fallbacks/review/FALLBACK.md
    candidates:
      - {brick: alpha, kind: agent, use: "alpha:gone", start: model, hosts: [h]}
      - {brick: alpha, start: model, hosts: [h], chain: [{kind: skill, use: "alpha:plan"}, {kind: agent, use: "alpha:reviewer"}]}
helpers:
  lookup:
    - {brick: alpha, kind: command, use: "/alpha:lookup --deep", start: user, hosts: [h]}
"""


def _api(trees: dict[str, list[str]]) -> Any:
    def api(path: str) -> Any:
        repo = path.split("/")[1] + "/" + path.split("/")[2]
        if path.endswith("/commits/HEAD"):
            return {"sha": "ffffffff" + repo}
        if path.endswith("/releases/latest"):
            return {"tag_name": "v9"}
        if "/compare/" in path:
            return {"ahead_by": 3}
        return {"tree": [{"type": "blob", "path": p} for p in trees[repo]]}

    return api


def test_short_name_needs_the_prefix() -> None:
    assert uc.short_name("alpha:plan", ["alpha:"]) == "plan"
    assert uc.short_name("/alpha:lookup --deep", ["alpha:"]) is None
    assert uc.short_name("beta-plan", ["beta-"]) is None  # no `:` prefix


def test_repo_of() -> None:
    assert uc.repo_of("https://github.com/o/beta.git") == "o/beta"
    assert uc.repo_of("https://gitlab.com/o/x") is None


def test_uses_cover_chains_and_helpers() -> None:
    catalog = {
        "capabilities": {
            "r": {"candidates": [{"brick": "a", "chain": [{"use": "x"}, {"use": "y"}]}]}
        },
        "helpers": {"h": [{"brick": "a", "use": "z"}, {"brick": "b", "use": "w"}]},
    }
    assert uc.uses_of(catalog, "a") == ["x", "y", "z"]


def test_names_found_pass_and_a_lost_name_fails(tmp_path: Path) -> None:
    path = tmp_path / "bricks.yaml"
    path.write_text(CATALOG, encoding="utf-8")
    trees = {
        "o/alpha": ["skills/plan/SKILL.md", "agents/reviewer.md", "README.md"],
        "o/beta": ["templates/commands/plan.md"],
    }
    lines, code = uc.run(path, _api(trees))
    assert code == 1
    assert lines[0] == (
        "alpha: pin 1111111, latest release v9, head fffffff (3 commits past the pin); "
        "3 names checked, 1 without a prefix not checked; missing at head: alpha:gone"
    )
    assert lines[1].startswith("beta: pin 2222222, latest release v9")
    assert "missing" not in lines[1]
    assert len(lines) == 2  # a brick without a pin is skipped
    trees["o/alpha"].append("agents/gone.md")
    assert uc.run(path, _api(trees))[1] == 0
