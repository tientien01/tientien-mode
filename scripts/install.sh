#!/bin/sh
# install: copy the tientien-mode skill folders for hosts without plugins.
# POSIX sh (SPEC R54): no Python, Node or uv needed.
#
# Claude Code installs the plugin itself (README). Codex and Cursor read
# Agent Skills folders (`<name>/SKILL.md`), so this copies the router and the
# skills beside it there:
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
SKILLS="$here/../skills"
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
[ -f "$SKILLS/tientien-mode/SKILL.md" ] || die "no skill at $SKILLS"
if [ -z "$DEST" ]; then
  case $HOST in
    codex) DEST="$(pwd)/.agents/skills" ;;
    cursor) DEST="$HOME/.cursor/skills" ;;
  esac
fi
DEST=$(printf '%s' "$DEST" | tr '\\' '/')

# Look at all of them before the first is replaced.
real() { (CDPATH='' cd "$1" 2>/dev/null && pwd -P); }
[ "$(real "$DEST")" != "$(real "$SKILLS")" ] || die "$DEST is where they come from"
for skill in "$SKILLS"/*/SKILL.md; do
  name=$(basename "$(dirname "$skill")")
  [ -e "$DEST/$name" ] || continue
  [ -n "$FORCE" ] || die "$DEST/$name exists; rerun with --force" 1
  # Every skill of ours names the router; another one of that name is the user's.
  grep -q tientien-mode "$DEST/$name/SKILL.md" 2>/dev/null ||
    die "$DEST/$name is not from tientien-mode; move it away first" 1
done
for skill in "$SKILLS"/*/SKILL.md; do
  name=$(basename "$(dirname "$skill")")
  TARGET="$DEST/$name"
  # The old copy goes only when the new one is complete.
  NEW="$DEST/.$name.new"
  rm -rf "$NEW" && mkdir -p "$NEW" || die "cannot create $NEW"
  cp -Rp "$SKILLS/$name/." "$NEW" || die "copy failed into $NEW"
  find "$NEW" -type d -name __pycache__ -prune -exec rm -rf {} + || die "cannot clean $NEW"
  find "$NEW" -type f -name '*.pyc' -exec rm -f {} + || die "cannot clean $NEW"
  rm -rf "$TARGET" || die "cannot remove $TARGET"
  mv "$NEW" "$TARGET" || die "cannot move $NEW to $TARGET"
  printf '%s: %s -> %s\n' "$ME" "$name" "$TARGET"
done
# The report skill was named milestone-report until 0.9.0; the old one asks for a file that is gone.
# Ours is known by its own sentence and holds one file; anything else is the user's.
OLD="$DEST/milestone-report"
if [ -d "$OLD" ]; then
  if [ -n "$FORCE" ] && [ "$(ls -A "$OLD")" = SKILL.md ] &&
    grep -qF 'Start from `templates/milestone-report.md` in the folder of tientien-mode' "$OLD/SKILL.md"; then
    rm -rf "$OLD" || die "cannot remove $OLD"
    printf '%s: removed %s, it is work-report now\n' "$ME" "$OLD"
  else
    printf '%s: note: %s stays; tientien-mode uses work-report\n' "$ME" "$OLD"
  fi
fi
[ "$HOST" != codex ] ||
  printf '%s: no hooks this way, so nothing stops a push; the Codex plugin has them (README). Use one of the two, not both.\n' "$ME"
