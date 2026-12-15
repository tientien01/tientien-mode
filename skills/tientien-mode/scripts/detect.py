"""detect: what playbooks/init.md needs to propose a profile. Stdlib only.

Prints JSON: whether the repo is empty, has a profile, SPEC-like files,
AGENTS.md; the stacks found; done-command candidates (best first); test
globs; agent CLIs on PATH (a second runtime makes team mode possible);
whether POSIX `sh` exists for the hooks (SPEC R36); the default branch
read from git (SPEC R8). A file it cannot read is skipped with one line on
stderr, never a traceback.

Usage: detect.py [repo_root]
"""

import json
import re
import shutil
import sys
from pathlib import Path

from common import (
    GIT_BASH_HELP,
    ScriptError,
    default_branch,
    find_sh,
    load_json,
    run_main,
)

RUNTIMES = ("claude", "codex", "cursor-agent", "gemini")
SPECS = ("SPEC.md", "spec.md", "docs/SPEC.md", "PRD.md", "docs/PRD.md")
MAKE_CHECK = re.compile(r"^check\s*:", re.MULTILINE)


def stacks(root: Path) -> list[str]:
    found = []
    if (root / "pyproject.toml").is_file():
        found.append("python-uv" if (root / "uv.lock").is_file() else "python")
    if (root / "package.json").is_file():
        found.append("node")
    if (root / "Cargo.toml").is_file():
        found.append("rust")
    if (root / "go.mod").is_file():
        found.append("go")
    return found


def done_candidates(root: Path, found: list[str]) -> list[str]:
    out = []
    if (root / "scripts" / "check.sh").is_file():
        out.append("bash scripts/check.sh")
    makefile = root / "Makefile"
    if makefile.is_file() and MAKE_CHECK.search(makefile.read_text(errors="replace")):
        out.append("make check")
    if "python-uv" in found:
        out.append("uv run pytest")
    elif "python" in found:
        out.append("python -m pytest")
    if "node" in found:
        try:
            package = load_json(root / "package.json")
        except ScriptError as err:
            print(f"detect: {err}; skipped", file=sys.stderr)
            package = {}
        scripts = package.get("scripts") if isinstance(package, dict) else None
        if isinstance(scripts, dict) and "test" in scripts:
            out.append("npm test")
    if "rust" in found:
        out.append("cargo test")
    if "go" in found:
        out.append("go test ./...")
    return out


def detect(root: Path) -> dict[str, object]:
    entries = [p for p in root.iterdir() if p.name != ".git"] if root.is_dir() else []
    found = stacks(root)
    specs: dict[str, str] = {}  # keyed lower-case: SPEC.md is spec.md on Windows
    for name in SPECS:
        if (root / name).is_file():
            specs.setdefault(name.lower(), name)
    sh = find_sh() is not None
    return {
        "empty": not entries,
        "profile": (root / ".tientien" / "profile.yaml").is_file(),
        "specs": list(specs.values()),
        "agents_md": (root / "AGENTS.md").is_file(),
        "stacks": found,
        "done_candidates": done_candidates(root, found),
        "tests": ["tests/*"] if (root / "tests").is_dir() else [],
        "runtimes": [r for r in RUNTIMES if shutil.which(r)],
        "sh": sh,
        "sh_help": None if sh else GIT_BASH_HELP,
        "default_branch": default_branch(root) if root.is_dir() else None,
    }


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(json.dumps(detect(root), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(run_main("detect", main))
