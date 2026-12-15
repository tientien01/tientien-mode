# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""tt-doctor: check tientien-mode's invariants for one project.

1. The router SKILL.md stays <= 100 lines.
2. Every path the tientien-mode files name in backticks exists.
3. The profile is valid YAML, has its required keys, and its paths exist;
   `hooks`, `context_window`, `context_budget` and `data_consent` are
   well formed; a role on a second model needs that provider's consent.
4. Portable files (router, worker, core, skills, roles, references,
   playbooks) name no project term and no brick name from
   catalog/bricks.yaml: those live in the profile, the catalog or adapters/.
5. Hook commands in .claude/settings.json point at existing scripts.
6. Every `cap:<id>` the files name is a capability in the catalog, and
   every catalog candidate names a declared brick.
7. SPEC R40, over every shipped text file: no default branch name; no one
   user's consent or home folder; a host's terms only in that host's
   adapter; no second-model candidate with `start: model` (R18).

Notes (printed, never a failure): no POSIX `sh` for the hooks (R36).

Usage: doctor.py [repo_root] [--skill DIR]. Exit 1 and list problems on
failure; exit 2 with one line when a file cannot be read.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from common import (
    GIT_BASH_HELP,
    ScriptError,
    find_sh,
    load_json,
    load_profile,
    load_yaml,
    run_main,
)

ROUTER_MAX_LINES = 100
SKILL_REF = re.compile(
    r"`((?:core|playbooks|references|fallbacks|hooks|scripts|adapters|catalog|templates)"
    r"/[\w./-]+\.(?:md|py|sh|yaml))`"
)
CAP_REF = re.compile(r"`cap:([\w-]+)`")
ROOT_REF = re.compile(r"`(\.tientien/[\w./-]+)`")
PROJECT_DIR = r"\$\{?CLAUDE_PROJECT_DIR\}?/"
# quoted path (may hold spaces) or bare path; both `$VAR` and `${VAR}` forms
HOOK_PATH = re.compile(rf'"{PROJECT_DIR}([^"]+)"|{PROJECT_DIR}(\S+)')
HOOK_UNREADABLE = re.compile(r"[\s#'\"]")  # `plans` stays one token for tt_hook.sh
# `workflow` and `templates` are optional: AGENTS.md and the skill's templates/
REQUIRED = (
    "done",
    "authority",
    "plans",
    "language",
    "bricks",
    "project_terms",
)
HOOKS = ("session_state", "context_budget")  # subcommands of hooks/scripts/tt_hook.sh
HOOK_STATES = ("on", "off", True, False)  # YAML reads a bare on/off as a boolean
TOKENS = re.compile(r"^[0-9][0-9_,]*[kKmM]?$")  # what tt_hook.sh's `count` reads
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


def adapter_host(skill: Path, doc: Path) -> str | None:
    """The host whose adapter `doc` is (adapters/<host>.md, adapters/hosts/<host>.md)."""
    parent = doc.parent.relative_to(skill).as_posix()
    return doc.stem if parent in ("adapters", "adapters/hosts") else None


def read_catalog(skill: Path) -> dict[str, Any]:
    path = skill / "catalog" / "bricks.yaml"
    catalog = load_yaml(path) if path.is_file() else None
    if catalog is None:
        return {}
    if not isinstance(catalog, dict):
        raise ScriptError(f"{path.as_posix()}: the catalog must be a mapping")
    return catalog


def catalog_problems(skill: Path, catalog: dict[str, Any]) -> list[str]:
    """Engine and host names stay in catalog/ and adapters/ (checks 4, 6, 7)."""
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
        own = adapter_host(skill, doc)
        problems += [
            f"{name}: host term `{t}` outside the `{host}` adapter (SPEC R40)"
            for host, terms in hosts.items()
            if host != own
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
    """R40: no default branch, no one user's consent or home folder (check 7)."""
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


def profile_problems(
    root: Path, profile: dict[str, Any], catalog: dict[str, Any]
) -> list[str]:
    problems = [f"profile: missing `{key}`" for key in REQUIRED if key not in profile]
    for key, kind in (
        ("authority", list),
        ("project_terms", list),
        ("templates", dict),
        ("data_consent", list),
        ("hooks", dict),
        ("roles", dict),
    ):
        if key in profile and not isinstance(profile[key], kind):
            problems.append(f"profile: `{key}` must be a {kind.__name__}")
            profile[key] = kind()
    templates = profile.get("templates", {})
    if "templates" in profile and "plan" not in templates:
        problems.append("profile: missing `templates.plan`")
    language = profile.get("language")
    if "language" in profile and not (
        isinstance(language, dict) and language.get("chat") and language.get("files")
    ):
        problems.append("profile: `language` needs `chat` and `files`")
    plans = str(profile.get("plans", ""))
    if HOOK_UNREADABLE.search(plans):
        problems.append(f"profile: session hook cannot read `plans: {plans}`")
    elif plans and (root / plans).is_file():
        problems.append("profile: `plans` must be a directory")
    paths = [*profile.get("authority", []), *templates.values()]
    paths += [profile[k] for k in ("plans", "decisions", "workflow") if k in profile]
    problems += [
        f"profile: path not found `{p}`" for p in paths if not (root / str(p)).exists()
    ]

    for hook, state in (profile.get("hooks") or {}).items():
        if hook not in HOOKS:
            problems.append(
                f"profile: unknown hook `{hook}` (known: {', '.join(HOOKS)})"
            )
        elif state not in HOOK_STATES:
            problems.append(f"profile: hook `{hook}` must be on or off, not `{state}`")
    for key in ("context_window", "context_budget"):
        if key in profile and not TOKENS.match(str(profile[key])):
            problems.append(
                f"profile: `{key}` must be a token count like 200000 or 1m,"
                f" not `{profile[key]}`"
            )

    # R35: a role on a second model sends diffs to that provider
    consent = {str(p) for p in profile.get("data_consent") or []}
    providers = {
        name: str(b.get("provider") or name)
        for name, b in (catalog.get("bricks") or {}).items()
        if isinstance(b, dict) and b.get("second_model")
    }
    for role, entries in (profile.get("roles") or {}).items():
        for entry in entries if isinstance(entries, list) else [entries]:
            vendor = re.split(r"[-:@]", str(entry), maxsplit=1)[0]
            if vendor in providers and providers[vendor] not in consent:
                problems.append(
                    f"profile: role `{role}` runs on `{vendor}`, but"
                    f" `{providers[vendor]}` is not in `data_consent` (SPEC R35)"
                )
    return problems


def settings_problems(root: Path) -> list[str]:
    settings = root / ".claude" / "settings.json"
    if not settings.is_file():
        return []
    try:
        config = load_json(settings)
    except ScriptError as err:
        return [f"settings.json: {str(err).split(': ', 1)[1]}"]
    hooks = config.get("hooks", {}) if isinstance(config, dict) else {}
    commands = [
        hook.get("command", "")
        for groups in hooks.values()
        for group in groups
        for hook in group.get("hooks", [])
    ]
    refs = [a or b for a, b in HOOK_PATH.findall("\n".join(commands))]
    return [
        f"settings.json: hook script not found `{ref}`"
        for ref in refs
        if not (root / ref).is_file()
    ]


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
        return [*problems, "missing .tientien/profile.yaml (run init)"]
    profile = load_profile(root)
    problems += profile_problems(root, profile, catalog)
    for doc in portable_files(skill):
        if not doc.is_file():
            continue
        text = doc.read_text(encoding="utf-8")
        for term in profile.get("project_terms", []):
            if term in text:
                name = doc.relative_to(skill).as_posix()
                problems.append(f"{name}: project term `{term}` in a portable file")
    problems += settings_problems(root)
    return problems


def notes() -> list[str]:
    return [] if find_sh() else [f"no POSIX sh, so hooks do not run: {GIT_BASH_HELP}"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check tientien-mode invariants.")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--skill", type=Path, default=Path(__file__).parents[1])
    args = parser.parse_args()
    problems = check(args.root.resolve(), args.skill.resolve())
    for note in notes():
        print(f"tt-doctor: note: {note}")
    for problem in problems:
        print(f"tt-doctor: {problem}")
    if not problems:
        print("tt-doctor: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(run_main("tt-doctor", main))
