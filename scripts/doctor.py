# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""tt-doctor: this repo's checks over the skill it ships (dev tooling, R54).

A user's project is checked by the shipped `scripts/tt_check.sh`; this file
checks the shipped files themselves, run by scripts/check.sh and CI:

1. The router SKILL.md stays <= 100 lines.
2. Every path the skill files name in backticks exists (`.tientien/...`
   paths only when the checked root has a profile).
3. Portable files (router, worker, core, fallbacks, roles, references,
   playbooks) name no project term from the profile and no brick name
   from catalog/bricks.yaml: those live in the profile, the catalog or
   adapters/.
4. Every `cap:<id>` the files name is a capability in the catalog, and
   every catalog candidate names a declared brick.
5. SPEC R40, over every shipped text file: no default branch name; no one
   user's consent or home folder; a host's terms only in that host's
   adapter (`adapters/hosts/<host>.md`, or `adapters/second-model/<p>.md`
   for a runtime whose provider is p, R34); no second-model candidate with
   `start: model` (R18).
6. SPEC R54: nothing shipped needs a language runtime (no `.py` files).

Usage: doctor.py [repo_root] [--skill DIR]. Exit 1 and list problems on
failure; exit 2 with one line when a file cannot be read.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from common import ScriptError, load_profile, load_yaml, run_main

ROUTER_MAX_LINES = 100
SKILL_REF = re.compile(
    r"`((?:core|playbooks|references|fallbacks|hooks|scripts|adapters|catalog|templates)"
    r"/[\w./-]+\.(?:md|py|sh|yaml))`"
)
CAP_REF = re.compile(r"`cap:([\w-]+)`")
ROOT_REF = re.compile(r"`(\.tientien/[\w./-]+)`")
# R40: a branch name written as the default branch (R8 reads it from git)
DEFAULT_BRANCH = re.compile(
    r"`(?:main|master)`|--base (?:main|master)\b"
    r"|\b(?:branch|from|into|onto|to|on) (?:main|master)\b(?! thread)"
)
# R40, P2: one user's consent, or one machine's home folder, in a shipped file
ONE_USER = re.compile(
    r"\b(?:the )?user (?:has )?(?:approved|consented|agreed|allowed)\b"
    r"|\bapproved sending\b"
    r"|\b[A-Za-z]:[\\/]Users[\\/]\w|/home/[a-z]\w*/|/Users/[A-Z]\w*/",
    re.IGNORECASE,
)


def portable_files(skill: Path) -> list[Path]:
    return [
        skill / "SKILL.md",
        skill / "worker.md",
        *sorted((skill / "core").glob("*.md")),
        *sorted((skill / "fallbacks").glob("*/SKILL.md")),
        *sorted((skill / "roles").glob("*.md")),
        *sorted((skill / "references").glob("*.md")),
        *sorted((skill / "playbooks").glob("*.md")),
    ]


def shipped_texts(skill: Path) -> list[Path]:
    """Every text file a user receives that states rules: docs and YAML."""
    return sorted(p for p in skill.rglob("*") if p.suffix in (".md", ".yaml"))


def adapter_hosts(skill: Path, doc: Path, catalog: dict[str, Any]) -> set[str]:
    """Hosts whose terms `doc` may use (SPEC R34): its own host for
    adapters/hosts/<host>.md; for adapters/second-model/<provider>.md, every
    runtime (named like its host) whose provider is that one."""
    parent = doc.parent.relative_to(skill).as_posix()
    if parent == "adapters/hosts":
        return {doc.stem}
    if parent == "adapters/second-model":
        runtimes: dict[str, dict[str, Any]] = catalog.get("runtimes") or {}
        return {n for n, r in runtimes.items() if (r or {}).get("provider") == doc.stem}
    return set()


def read_catalog(skill: Path) -> dict[str, Any]:
    path = skill / "catalog" / "bricks.yaml"
    catalog = load_yaml(path) if path.is_file() else None
    if catalog is None:
        return {}
    if not isinstance(catalog, dict):
        raise ScriptError(f"{path.as_posix()}: the catalog must be a mapping")
    return catalog


def catalog_problems(skill: Path, catalog: dict[str, Any]) -> list[str]:
    """Engine and host names stay in catalog/ and adapters/ (checks 3, 4, 5)."""
    bricks: dict[str, dict[str, Any]] = catalog.get("bricks") or {}
    hosts: dict[str, list[str]] = catalog.get("hosts") or {}
    caps: dict[str, list[dict[str, str]]] = catalog.get("capabilities") or {}
    problems = []
    for cap, candidates in caps.items():
        for c in candidates or []:
            brick = c.get("brick")
            if brick not in bricks:
                problems.append(f"catalog: `{cap}` names unknown brick `{brick}`")
            elif (bricks[brick] or {}).get("second_model") and c.get(
                "start"
            ) == "model":
                problems.append(
                    f"catalog: `{cap}` starts second-model brick `{brick}` with "
                    "`start: model`; use `user` or `ask` (SPEC R18)"
                )
    names = [n for b in bricks.values() for n in (b or {}).get("names") or []]
    for doc in portable_files(skill):
        if not doc.is_file():
            continue
        text = doc.read_text(encoding="utf-8")
        name = doc.relative_to(skill).as_posix()
        problems += [
            f"{name}: brick name `{n}` in a portable file (use `cap:<id>`)"
            for n in names
            if n in text
        ]
    for doc in sorted(skill.rglob("*.md")):
        text = doc.read_text(encoding="utf-8")
        name = doc.relative_to(skill).as_posix()
        own = adapter_hosts(skill, doc, catalog)
        problems += [
            f"{name}: host term `{t}` outside the `{host}` adapter (SPEC R40)"
            for host, terms in hosts.items()
            if host not in own
            for t in terms or []
            if t in text
        ]
        problems += [
            f"{name}: unknown capability `{cap}`"
            for cap in CAP_REF.findall(text)
            if cap not in caps
        ]
    return problems


def leak_problems(skill: Path) -> list[str]:
    """R40: no default branch, no one user's consent or home folder (check 5)."""
    problems = []
    for doc in shipped_texts(skill):
        name = doc.relative_to(skill).as_posix()
        for number, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            if found := DEFAULT_BRANCH.search(line):
                problems.append(
                    f"{name}:{number}: default branch written as"
                    f" `{found.group(0).strip('`')}`;"
                    " read it from git (SPEC R8)"
                )
            if found := ONE_USER.search(line):
                problems.append(
                    f"{name}:{number}: one user's consent or machine "
                    f"`{found.group(0)}`; it belongs in the profile (SPEC P2, R35)"
                )
    return problems


def check(root: Path, skill: Path) -> list[str]:
    problems: list[str] = []
    router = skill / "SKILL.md"
    if not router.is_file():
        return [f"missing router {router}"]
    lines = len(router.read_text(encoding="utf-8").splitlines())
    if lines > ROUTER_MAX_LINES:
        problems.append(f"SKILL.md has {lines} lines > {ROUTER_MAX_LINES}")
    if not (skill / "worker.md").is_file():
        problems.append("missing `worker.md` (every subagent kickoff reads it)")
    problems += [
        f"{p.relative_to(skill).as_posix()}: shipped Python file; user-run"
        " scripts are POSIX sh (SPEC R54)"
        for p in sorted(skill.rglob("*.py"))
    ]

    has_profile = (root / ".tientien" / "profile.yaml").is_file()
    for doc in sorted(skill.rglob("*.md")):
        text = doc.read_text(encoding="utf-8")
        name = doc.relative_to(skill).as_posix()
        for ref in SKILL_REF.findall(text):
            if not (skill / ref).exists():
                problems.append(f"{name}: names missing `{ref}`")
        for ref in ROOT_REF.findall(text) if has_profile else []:
            if not (root / ref).exists():
                problems.append(f"{name}: names missing `{ref}`")

    catalog = read_catalog(skill)
    problems += catalog_problems(skill, catalog)
    problems += leak_problems(skill)

    if not has_profile:
        return problems
    terms = load_profile(root).get("project_terms") or []
    for doc in portable_files(skill):
        if not doc.is_file():
            continue
        text = doc.read_text(encoding="utf-8")
        for term in terms if isinstance(terms, list) else []:
            if str(term) in text:
                name = doc.relative_to(skill).as_posix()
                problems.append(f"{name}: project term `{term}` in a portable file")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the shipped skill.")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    default_skill = Path(__file__).resolve().parents[1] / "skills" / "tientien-mode"
    parser.add_argument("--skill", type=Path, default=default_skill)
    args = parser.parse_args()
    problems = check(args.root.resolve(), args.skill.resolve())
    for problem in problems:
        print(f"tt-doctor: {problem}")
    if not problems:
        print("tt-doctor: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(run_main("tt-doctor", main))
