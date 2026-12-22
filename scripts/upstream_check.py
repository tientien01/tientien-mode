"""Compare the catalog's pins with upstream (catalog-v2 CV9; SPEC R32).

Dev tooling for this repo only (R54: users never run it). Needs `gh` and
network; not part of `scripts/check.sh`. For every brick with `repository`
and `commit` on GitHub it prints one line: the pin, the latest release, how
many commits the default branch is past the pin, and the catalog uses of
that brick whose skill, agent or command name is missing at the head.

    uv run python scripts/upstream_check.py [--catalog FILE]

Exit 0 when every pin is checked and no name is missing, 1 when a name is
missing at the head, 2 when a call or file fails.
"""

import argparse
import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

from common import ScriptError, load_yaml, run_main

CATALOG = (
    Path(__file__).resolve().parents[1] / "skills/tientien-mode/catalog/bricks.yaml"
)
GITHUB = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")

Api = Callable[[str], Any]


def gh_api(path: str) -> Any:
    out = subprocess.run(
        ["gh", "api", path],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    return json.loads(out)


def repo_of(url: str) -> str | None:
    """`owner/name` of a GitHub URL, else None (other hosts are not checked)."""
    m = GITHUB.match(url or "")
    return f"{m.group(1)}/{m.group(2)}" if m else None


def uses_of(catalog: dict[str, Any], brick: str) -> list[str]:
    """Every `use` of `brick` in capabilities and helpers, chains included."""
    groups = [
        *(
            c.get("candidates") or []
            for c in (catalog.get("capabilities") or {}).values()
        ),
        *((catalog.get("helpers") or {}).values()),
    ]
    found: list[str] = []
    for group in groups:
        for cand in group:
            if cand.get("brick") != brick:
                continue
            for step in cand.get("chain") or [cand]:
                if step.get("use") and step["use"] not in found:
                    found.append(step["use"])
    return found


def short_name(use: str, prefixes: list[str]) -> str | None:
    """The name after the brick's prefix (`ecc:plan` -> `plan`), or None when
    the use carries none of its prefixes (not checked by name)."""
    first = use.split()[0]
    for prefix in prefixes:
        if prefix.endswith(":") and first.startswith(prefix):
            return first[len(prefix) :]
    return None


def missing(names: list[str], paths: list[str]) -> list[str]:
    """Names with no `<name>/SKILL.md` or `<name>.md` anywhere in `paths`."""
    ends = {p.rsplit("/", 2)[-2] for p in paths if p.endswith("/SKILL.md")}
    ends |= {p.rsplit("/", 1)[-1][:-3] for p in paths if p.endswith(".md")}
    return [n for n in names if n not in ends]


def check_brick(
    name: str, brick: dict[str, Any], catalog: dict[str, Any], api: Api
) -> tuple[str, bool]:
    repo = repo_of(str(brick.get("repository", "")))
    pin = str(brick.get("commit", ""))
    if not repo or not pin:
        return f"{name}: not checked (no GitHub repository or commit)", True
    head = api(f"repos/{repo}/commits/HEAD")["sha"]
    try:
        latest = api(f"repos/{repo}/releases/latest").get("tag_name", "none")
    except subprocess.CalledProcessError:
        latest = "none"
    ahead = api(f"repos/{repo}/compare/{pin}...{head}").get("ahead_by", 0)
    tree = api(f"repos/{repo}/git/trees/{head}?recursive=1")
    paths = [t["path"] for t in tree.get("tree", []) if t.get("type") == "blob"]
    uses = uses_of(catalog, name)
    named = [(u, short_name(u, list(brick.get("names") or []))) for u in uses]
    gone = set(missing([n for _, n in named if n], paths))
    lost = [u for u, n in named if n in gone]
    unnamed = sum(1 for _, n in named if n is None)
    line = (
        f"{name}: pin {pin[:7]}, latest release {latest}, head {head[:7]} "
        f"({ahead} commits past the pin); {len(uses) - unnamed} names checked"
    )
    if unnamed:
        line += f", {unnamed} without a prefix not checked"
    if lost:
        line += "; missing at head: " + ", ".join(lost)
    return line, not lost


def run(catalog_path: Path, api: Api = gh_api) -> tuple[list[str], int]:
    catalog = load_yaml(catalog_path)
    if not isinstance(catalog, dict):
        raise ScriptError(f"{catalog_path.as_posix()}: the catalog must be a mapping")
    lines, ok = [], True
    for name, brick in (catalog.get("bricks") or {}).items():
        if not (brick or {}).get("commit"):
            continue
        line, good = check_brick(name, brick, catalog, api)
        lines.append(line)
        ok = ok and good
    return lines, 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compare the catalog pins with upstream."
    )
    parser.add_argument("--catalog", type=Path, default=CATALOG)
    args = parser.parse_args()
    lines, code = run(args.catalog)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    raise SystemExit(run_main("upstream-check", main))
