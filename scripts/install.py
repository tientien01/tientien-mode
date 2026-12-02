"""install: copy the tientien-mode skill folder for hosts without plugins.

Claude Code installs the plugin itself (README). Codex and Cursor read
Agent Skills folders (`<name>/SKILL.md`), so this copies the skill there:

  codex   default <cwd>/.agents/skills (repo-level; Codex scans it)
  cursor  default ~/.cursor/skills (personal)

Usage: install.py {codex,cursor} [--dest DIR] [--force]. Stdlib only.
"""

import argparse
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "tientien-mode"
DEFAULTS = {
    "codex": Path.cwd() / ".agents" / "skills",
    "cursor": Path.home() / ".cursor" / "skills",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy the tientien-mode skill.")
    parser.add_argument("host", choices=sorted(DEFAULTS))
    parser.add_argument("--dest", type=Path, help="skills folder to copy into")
    parser.add_argument("--force", action="store_true", help="replace a copy")
    args = parser.parse_args()
    target = (args.dest or DEFAULTS[args.host]) / SKILL.name
    if target.exists():
        if not args.force:
            print(f"install: {target} exists; rerun with --force", file=sys.stderr)
            return 1
        shutil.rmtree(target)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(SKILL, target, ignore=ignore)
    print(f"install: tientien-mode -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
