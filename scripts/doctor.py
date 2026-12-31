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
4. Every `cap:<id>` the files name is a capability or helper in the
   catalog; the catalog's shape holds (SPEC R9, R10): known keys, `kind`,
   `start`, `hosts`, `when` keys and values, chains, declared bricks;
   every capability names a fallback file that exists and has a
   `## Done check` (R33). Each pack's entry is complete: `source`,
   `names`, `plugin` for a plugin, `gates`, all of repository / commit /
   install / adds or none (R32), and it serves something.
5. SPEC R40, over every shipped text file: no default branch name; no one
   user's consent or home folder; a host's terms only in that host's
   adapter (`adapters/hosts/<host>.md`, or `adapters/second-model/<p>.md`
   for a runtime whose provider is p, R34); no second-model candidate with
   `start: model` (R18).
6. SPEC R54: nothing shipped needs a language runtime (no `.py` files).
7. SPEC R2, R47: `references/work-types.md` has a row for every situation
   S1-S21 and every work type W1-W8.
8. Only the router is named `SKILL.md`: a host offers every file of that name
   as a skill, below the router too (D33, D46).
9. The skills beside the router that the plugin manifest lists hold to 2, 3, 5
   and 6 as well, carry their folder's name, and end in a `## Done check`.

Usage: doctor.py [repo_root] [--skill DIR]. Exit 1 and list problems on
failure; exit 2 with one line when a file cannot be read.
"""

import argparse
import json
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
        *sorted((skill / "fallbacks").glob("*/FALLBACK.md")),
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


CANDIDATE_KEYS = {
    "brick",
    "kind",
    "use",
    "start",
    "hosts",
    "when",
    "chain",
    "after",
    "covers",
    "notes",
}
CAPABILITY_KEYS = {"fallback", "runs", "candidates"}
KINDS = {"skill", "agent", "command"}
STARTS = {"model", "user", "ask"}
# SPEC R10: `when` keys and the values the router can match them against
WHEN = {
    "stack": None,
    "flag": {"change", "preserving"},
    "action": {"save", "resume"},
    "mode": {"solo", "team"},
}
# A pack's entry (engines as data, SPEC section 5.2, R31, R32)
BRICK_KEYS = {
    "source",
    "plugin",
    "names",
    "gates",
    "profile",
    "second_model",
    "provider",
    "notes",
    "host",
    *("repository", "commit", "install", "adds"),
}
# host: the host's own built-ins (AU24), never installed
SOURCES = {"plugin", "repo", "host"}
RECOMMEND = ("repository", "commit", "install", "adds")
ADDS = {"hooks", "mcp", "packages", "network", "files"}
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")


def brick_problems(
    name: str, b: Any, served: set[str], hosts: dict[str, Any] | None = None
) -> list[str]:
    """One pack's entry: how it is recognised, its gates, and, when it may be
    recommended (R32), its pinned commit, install line and what it adds.
    A `source: host` brick names its host and carries nothing to install."""
    where = f"catalog: brick `{name}`"
    if not isinstance(b, dict):
        return [f"{where} must be a mapping"]
    problems = [f"{where}: unknown key `{k}`" for k in sorted(set(b) - BRICK_KEYS)]
    if b.get("source") not in SOURCES:
        problems.append(f"{where}: `source` must be one of {sorted(SOURCES)}")
    if b.get("source") == "plugin" and not b.get("plugin"):
        problems.append(f"{where}: `source: plugin` needs `plugin` (its manifest name)")
    if b.get("source") == "host":
        if b.get("host") not in (hosts or {}):
            problems.append(f"{where}: `source: host` needs `host` (a key of `hosts`)")
        installed = [k for k in ("plugin", *RECOMMEND) if k in b]
        if installed:
            drop = ", ".join(f"`{k}`" for k in installed)
            problems.append(f"{where}: `source: host` is never installed; drop {drop}")
    elif "host" in b:
        problems.append(f"{where}: `host` is only for `source: host`")
    names = b.get("names")
    if not isinstance(names, list) or not names:
        problems.append(f"{where}: `names` lists how its skills are recognised (R34)")
    gates = b.get("gates")
    if gates is not None and (
        not isinstance(gates, dict) or set(gates) - {"keeps", "replaced"}
    ):
        problems.append(f"{where}: `gates` is {{keeps: [...], replaced: [...]}}")
    present = [k for k in RECOMMEND if k in b]
    if present and len(present) < len(RECOMMEND) and b.get("source") != "host":
        missing = ", ".join(f"`{k}`" for k in RECOMMEND if k not in b)
        problems.append(
            f"{where}: recommendable needs all four; missing {missing} (R32)"
        )
    if "commit" in b and not COMMIT.match(str(b["commit"])):
        problems.append(f"{where}: `commit` must be a pinned hash, not `{b['commit']}`")
    adds = b.get("adds")
    if adds is not None and (
        not isinstance(adds, dict)
        or set(adds) != ADDS
        or not all(isinstance(v, list) for v in adds.values())
    ):
        problems.append(f"{where}: `adds` lists each of {sorted(ADDS)} (R32)")
    if name not in served:
        problems.append(f"{where} serves no capability or helper")
    return problems


def candidate_problems(
    where: str,
    c: Any,
    bricks: dict[str, Any],
    hosts: dict[str, Any],
    caps: frozenset[str] = frozenset(),
) -> list[str]:
    """One candidate's shape (SPEC R10) and its second-model start (R18).
    `after` names one capability and `covers` a list of them (AU6, AU9)."""
    if not isinstance(c, dict):
        return [f"catalog: {where}: a candidate must be a mapping"]
    problems = [
        f"catalog: {where}: unknown key `{k}`" for k in sorted(set(c) - CANDIDATE_KEYS)
    ]
    brick = c.get("brick")
    if brick not in bricks:
        problems.append(f"catalog: {where} names unknown brick `{brick}`")
    elif (bricks[brick] or {}).get("source") == "host":
        own = (bricks[brick] or {}).get("host")
        if c.get("hosts") != [own]:
            problems.append(
                f"catalog: {where} runs only on its brick's host `{own}`: "
                f"`hosts: [{own}]`"
            )
    elif (bricks[brick] or {}).get("second_model") and c.get("start") == "model":
        problems.append(
            f"catalog: {where} starts second-model brick `{brick}` with "
            "`start: model`; use `user` or `ask` (SPEC R18)"
        )
    if c.get("start") not in STARTS:
        problems.append(f"catalog: {where}: `start` must be one of {sorted(STARTS)}")
    steps = c.get("chain")
    if steps is None:
        steps = [c]
    elif not isinstance(steps, list) or not steps or "use" in c:
        problems.append(f"catalog: {where}: `chain` is a non-empty list, without `use`")
        steps = []
    for step in steps:
        if (
            not isinstance(step, dict)
            or step.get("kind") not in KINDS
            or not step.get("use")
        ):
            problems.append(
                f"catalog: {where}: needs `kind` ({'|'.join(sorted(KINDS))}) and `use`"
            )
    on = c.get("hosts")
    if not isinstance(on, list) or not on:
        problems.append(f"catalog: {where}: `hosts` lists where it was checked")
    else:
        problems += [
            f"catalog: {where}: unknown host `{h}`" for h in on if h not in hosts
        ]
    after = c.get("after")
    if after is not None and after not in caps:
        problems.append(f"catalog: {where}: `after` names unknown capability `{after}`")
    covers = c.get("covers")
    if covers is not None and (
        not isinstance(covers, list) or not covers or not set(covers) <= caps
    ):
        problems.append(f"catalog: {where}: `covers` lists known capabilities")
    when = c.get("when") or {}
    if not isinstance(when, dict):
        problems.append(f"catalog: {where}: `when` must be a mapping")
        when = {}
    for key, value in when.items():
        if key not in WHEN:
            problems.append(
                f"catalog: {where}: `when` key `{key}` is not one of {sorted(WHEN)}"
            )
        elif WHEN[key] is not None and value not in (WHEN[key] or set()):
            problems.append(f"catalog: {where}: `when.{key}` cannot be `{value}`")
    return problems


# Phases whose agents only read; in any other phase an agent the model starts
# on its own edits files, so solo may not start it (SPEC R18, AU10).
READ_ONLY_CAPS = {"review", "security-review", "explore", "explain", "decide", "audit"}


def writer_agent_problems(cap: str, candidates: list[Any]) -> list[str]:
    if cap in READ_ONLY_CAPS:
        return []
    problems = []
    for i, c in enumerate(candidates, 1):
        if not isinstance(c, dict) or c.get("start") != "model":
            continue
        if (c.get("when") or {}).get("mode") == "team":
            continue
        chain = c.get("chain")
        steps: list[Any] = chain if isinstance(chain, list) else [c]
        problems += [
            f"catalog: `{cap}` candidate {i} starts agent `{s.get('use')}` outside"
            " team; add `when: {mode: team}` (SPEC R18: solo starts read-only"
            " subagents only)"
            for s in steps
            if isinstance(s, dict) and s.get("kind") == "agent"
        ]
    return problems


def session_problems(candidates: list[Any], bricks: dict[str, Any]) -> list[str]:
    """P7: save and resume keep state in the repo, so no `session` candidate
    comes from a brick whose `adds.files` writes outside it (AU19)."""
    problems = []
    for i, c in enumerate(candidates, 1):
        brick = c.get("brick") if isinstance(c, dict) else None
        adds = (bricks.get(str(brick)) or {}).get("adds")
        files = adds.get("files") if isinstance(adds, dict) else None
        outside = [
            str(f) for f in files or [] if str(f).startswith(("~", "/", "$HOME"))
        ]
        if outside:
            problems.append(
                f"catalog: `session` candidate {i} (brick `{brick}`) keeps state"
                f" outside the repo ({outside[0]}); P7"
            )
    return problems


def capability_ids(catalog: dict[str, Any]) -> set[str]:
    return set(catalog.get("capabilities") or {}) | set(catalog.get("helpers") or {})


def catalog_problems(skill: Path, catalog: dict[str, Any]) -> list[str]:
    """The catalog's shape (SPEC R9, R10, R33); engine and host names stay in
    catalog/ and adapters/ (checks 3, 4, 5)."""
    bricks: dict[str, dict[str, Any]] = catalog.get("bricks") or {}
    hosts: dict[str, list[str]] = catalog.get("hosts") or {}
    caps: dict[str, Any] = catalog.get("capabilities") or {}
    helpers: dict[str, Any] = catalog.get("helpers") or {}
    problems = []
    for cap, entry in caps.items():
        if not isinstance(entry, dict):
            problems.append(f"catalog: capability `{cap}` must be a mapping")
            continue
        problems += [
            f"catalog: capability `{cap}`: unknown key `{k}`"
            for k in sorted(set(entry) - CAPABILITY_KEYS)
        ]
        if entry.get("runs", "first") not in ("first", "all"):
            problems.append(f"catalog: capability `{cap}`: `runs` is `first` or `all`")
        fallback = entry.get("fallback")
        if fallback is None:
            problems.append(f"catalog: capability `{cap}` has no `fallback` (SPEC R33)")
        elif not (skill / str(fallback)).is_file():
            problems.append(
                f"catalog: capability `{cap}`: fallback `{fallback}` does not exist"
            )
        elif "## Done check" not in (skill / str(fallback)).read_text(encoding="utf-8"):
            problems.append(
                f"catalog: capability `{cap}`: fallback `{fallback}` has no"
                " `## Done check` (SPEC R33)"
            )
        candidates = entry.get("candidates")
        if not isinstance(candidates, list):
            problems.append(f"catalog: capability `{cap}`: `candidates` must be a list")
            continue
        for i, c in enumerate(candidates, 1):
            problems += candidate_problems(
                f"`{cap}` candidate {i}", c, bricks, hosts, frozenset(caps)
            )
        problems += writer_agent_problems(cap, candidates)
        if cap == "session":
            problems += session_problems(candidates, bricks)
    for helper, candidates in helpers.items():
        if not isinstance(candidates, list):
            problems.append(f"catalog: helper `{helper}` must be a list")
            continue
        for i, c in enumerate(candidates, 1):
            problems += candidate_problems(
                f"`{helper}` candidate {i}", c, bricks, hosts
            )
    problems += [
        f"catalog: `{h}` is both a capability and a helper"
        for h in sorted(set(caps) & set(helpers))
    ]
    entries = [
        *(
            c
            for e in caps.values()
            if isinstance(e, dict)
            for c in e.get("candidates") or []
        ),
        *(c for cs in helpers.values() if isinstance(cs, list) for c in cs),
    ]
    served = {str(c.get("brick")) for c in entries if isinstance(c, dict)}
    for brick, b in bricks.items():
        problems += brick_problems(brick, b, served, hosts)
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
            if cap not in capability_ids(catalog)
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


SITUATIONS = [f"S{n}" for n in range(1, 22)]
WORK_TYPES = [f"W{n}" for n in range(1, 9)]


def nested_skill_problems(skill: Path) -> list[str]:
    """A host that scans nested folders lists each `SKILL.md` as a skill, which
    the user or the model then starts without the router and its gates (D33, D46)."""
    return [
        f"{doc.relative_to(skill).as_posix()}: offered as a skill of its own;"
        " only the router is named SKILL.md (a fallback: FALLBACK.md)"
        for doc in sorted(skill.rglob("SKILL.md"))
        if doc.parent != skill
    ]


def sibling_problems(skill: Path, terms: list[str]) -> list[str]:
    """The skills shipped beside the router are read on every host and in every
    project too: the same words stay out, and what they name in the router's
    folder exists. `terms`: project terms, brick names, host terms."""
    problems = []
    manifest = skill.parent / ".codex-plugin" / "plugin.json"
    if not manifest.is_file():
        return []  # a copy among the user's own skills
    listed = json.loads(manifest.read_text(encoding="utf-8")).get("skills") or []
    for folder in sorted((skill.parent / str(s)).resolve() for s in listed):
        entry = folder / "SKILL.md"
        if folder == skill:
            continue
        if not entry.is_file():
            problems.append(f"{folder.name}: listed in plugin.json, no SKILL.md")
            continue
        label = folder.name
        text = entry.read_text(encoding="utf-8")
        if f"\nname: {label}\n" not in text:
            problems.append(f"{label}/SKILL.md: its `name` is not `{label}`")
        if "\n## Done check\n" not in text:
            problems.append(f"{label}/SKILL.md: has no `## Done check`")
        problems += [f"{label}/{p}" for p in leak_problems(folder)]
        problems += [f"{label}/{p}" for p in nested_skill_problems(folder)]
        problems += [
            f"{label}/{p.relative_to(folder).as_posix()}: shipped Python file"
            " (SPEC R54)"
            for p in sorted(folder.rglob("*.py"))
        ]
        for doc in sorted(folder.rglob("*.md")):
            text = doc.read_text(encoding="utf-8")
            name = f"{label}/{doc.relative_to(folder).as_posix()}"
            problems += [
                f"{name}: `{t}` in a portable file" for t in terms if t in text
            ]
            problems += [
                f"{name}: names missing `{ref}`"
                for ref in SKILL_REF.findall(text)
                if not (skill / ref).exists() and not (folder / ref).exists()
            ]
    return problems


def work_type_problems(skill: Path) -> list[str]:
    """SPEC R2, R47: every situation and work type has a row (acceptance B1)."""
    doc = skill / "references" / "work-types.md"
    if not doc.is_file():
        return ["missing `references/work-types.md` (SPEC R47)"]
    rows = {
        line.split("|")[1].strip().split(" ")[0]
        for line in doc.read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    }
    return [
        f"references/work-types.md: no row for {x} (SPEC R2, R47)"
        for x in SITUATIONS + WORK_TYPES
        if x not in rows
    ]


# Gitignored (SPEC R24, R37), so a clean checkout never has them.
PRIVATE_PATHS = {
    ".tientien/profile.local.yaml",
    ".tientien/state/",
    ".tientien/state/friction.md",
    ".tientien/state/repeats.md",
}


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
            if ref not in PRIVATE_PATHS and not (root / ref).exists():
                problems.append(f"{name}: names missing `{ref}`")

    catalog = read_catalog(skill)
    problems += catalog_problems(skill, catalog)
    problems += leak_problems(skill)
    problems += work_type_problems(skill)
    problems += nested_skill_problems(skill)
    found = load_profile(root).get("project_terms") if has_profile else []
    terms = found if isinstance(found, list) else []
    bricks = catalog.get("bricks") or {}
    hosts = catalog.get("hosts") or {}
    foreign = [n for b in bricks.values() for n in (b or {}).get("names") or []]
    foreign += [t for of_host in hosts.values() for t in of_host or []]
    problems += sibling_problems(skill, [str(t) for t in [*terms, *foreign]])

    if not has_profile:
        return problems
    for doc in portable_files(skill):
        if not doc.is_file():
            continue
        text = doc.read_text(encoding="utf-8")
        for term in terms:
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
