#!/bin/sh
# install: copy the tientien-mode skill folder for hosts without plugins.
# POSIX sh (SPEC R54): no Python, Node or uv needed.
#
# Claude Code installs the plugin itself (README). Codex and Cursor read
# Agent Skills folders (`<name>/SKILL.md`), so this copies the skill there:
#
#   codex   default <current folder>/.agents/skills (repo-level; Codex scans it)
#   cursor  default ~/.cursor/skills (personal)
#
# Usage: sh install.sh {codex|cursor} [--dest DIR] [--force]

ME=install
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit "${2:-2}"
}

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
SKILL="$here/../skills/tientien-mode"
HOST=""
DEST=""
FORCE=""
while [ $# -gt 0 ]; do
  case $1 in
    codex | cursor) HOST=$1 ;;
    --dest) DEST=${2:?--dest needs a folder} && shift ;;
    --force) FORCE=1 ;;
    *) die "unknown argument \`$1\` (usage: install.sh {codex|cursor} [--dest DIR] [--force])" ;;
  esac
  shift
done
[ -n "$HOST" ] || die "usage: install.sh {codex|cursor} [--dest DIR] [--force]"
[ -f "$SKILL/SKILL.md" ] || die "no skill at $SKILL"
if [ -z "$DEST" ]; then
  case $HOST in
    codex) DEST="$(pwd)/.agents/skills" ;;
    cursor) DEST="$HOME/.cursor/skills" ;;
  esac
fi
TARGET="$(printf '%s' "$DEST" | tr '\\' '/')/tientien-mode"

if [ -e "$TARGET" ]; then
  [ -n "$FORCE" ] || die "$TARGET exists; rerun with --force" 1
  rm -rf "$TARGET" || die "cannot remove $TARGET"
fi
mkdir -p "$TARGET" || die "cannot create $TARGET"
(cd "$SKILL" && find . -type d -name __pycache__ -prune -o -type f ! -name '*.pyc' -print) |
  while IFS= read -r rel; do
    mkdir -p "$TARGET/$(dirname "$rel")" && cp -p "$SKILL/$rel" "$TARGET/$rel" || exit 1
  done || die "copy failed into $TARGET"
printf '%s: tientien-mode -> %s\n' "$ME" "$TARGET"
