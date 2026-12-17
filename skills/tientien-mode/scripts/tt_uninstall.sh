#!/bin/sh
# tt-uninstall: remove what tientien-mode wrote into a project (SPEC R37).
# POSIX sh with awk, sed and grep (R54).
#
#   sh tt_uninstall.sh [--root DIR] [--skill DIR] [--apply]
#
# Without --apply it is a dry run: it lists what it would remove and writes
# nothing. What it removes, from scaffold/manifest.txt:
#   block  the TIENTIEN:BEGIN/END block, markers included; text outside it is
#          the user's and stays; a file left empty is removed
#   line   lines that name .tientien (the user's other lines, `.env*`
#          included, stay: removing them could expose secrets)
#   .tientien/  the profile and state folder
# `create` files (READMEs, placeholders) and stack files (check script,
# tests) are listed as kept: they may hold the user's text. A broken marker
# pair stops the run with one line (exit 2) and changes nothing. A second
# run after --apply finds nothing to remove.

ME=tt-uninstall
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
ROOT=.
SKILL="$here/.."
APPLY=""
while [ $# -gt 0 ]; do
  case $1 in
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --apply) APPLY=1 ;;
    *) die "unknown argument \`$1\` (usage: tt_uninstall.sh [--root DIR] [--apply])" ;;
  esac
  shift
done
ROOT=$(printf '%s' "$ROOT" | tr '\\' '/')
SKILL=$(printf '%s' "$SKILL" | tr '\\' '/')
MANIFEST="$SKILL/scaffold/manifest.txt"
[ -f "$MANIFEST" ] || die "no scaffold manifest in $SKILL/scaffold"

markers() {
  awk '/<!-- TIENTIEN:BEGIN -->/ { b++; if (!bl) bl = NR }
    /<!-- TIENTIEN:END -->/ { e++; if (!el) el = NR }
    END { if (b + e == 0) print "none"; else if (b != 1 || e != 1 || bl > el) print "broken"; else print "ok" }' "$1"
}

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
PLAN="$TMP/plan"
: >"$PLAN"
n=0

# Pass 1: decide every action; write nothing.
while read -r kind src dst; do
  case $kind in '' | '#'*) continue ;; esac
  target="$ROOT/$dst"
  case $kind in
    block)
      [ -f "$target" ] || continue
      case $(markers "$target") in
        none) continue ;;
        broken) die "$dst: needs exactly one TIENTIEN:BEGIN before one TIENTIEN:END; fix it by hand, nothing was removed" ;;
      esac
      n=$((n + 1))
      awk '/<!-- TIENTIEN:BEGIN -->/ { on = 1 } !on { print } /<!-- TIENTIEN:END -->/ { on = 0 }' "$target" >"$TMP/$n"
      if tr -d ' \t\r\n' <"$TMP/$n" | grep -q .; then
        printf 'unblock %s %s\n' "$n" "$dst" >>"$PLAN"
      else
        printf 'delete %s %s\n' "$n" "$dst" >>"$PLAN"
      fi
      ;;
    line)
      [ -f "$target" ] || continue
      tr -d '\r' <"$target" | grep -F '.tientien' >/dev/null || continue
      n=$((n + 1))
      tr -d '\r' <"$target" | grep -vF '.tientien' >"$TMP/$n"
      printf 'unline %s %s\n' "$n" "$dst" >>"$PLAN"
      ;;
    create) printf 'keep - %s\n' "$dst" >>"$PLAN" ;;
  esac
done <"$MANIFEST"
[ -d "$ROOT/.tientien" ] && printf 'rmdir - .tientien/\n' >>"$PLAN"

if ! grep -qv '^keep ' "$PLAN"; then
  printf '%s: nothing to remove\n' "$ME"
  exit 0
fi

# Report, then (with --apply) act.
while read -r action id dst; do
  case $action in
    unblock) printf 'remove block  %s (text outside the markers stays)\n' "$dst" ;;
    delete) printf 'remove file   %s (it held only the block)\n' "$dst" ;;
    unline) printf 'remove lines  %s: %s\n' "$dst" "$(tr -d '\r' <"$ROOT/$dst" | grep -F '.tientien' | tr '\n' ' ' | sed 's/ $//')" ;;
    rmdir) printf 'remove folder %s (profile and state)\n' "$dst" ;;
    keep) [ -e "$ROOT/$dst" ] && printf 'keep          %s (may hold your text)\n' "$dst" ;;
  esac
done <"$PLAN"

if [ -z "$APPLY" ]; then
  printf '%s: dry run; nothing removed. Run again with --apply after your yes.\n' "$ME"
  exit 0
fi

while read -r action id dst; do
  case $action in
    unblock | unline) cat "$TMP/$id" >"$ROOT/$dst" ;;
    delete) rm -f "$ROOT/$dst" ;;
    rmdir) rm -rf "$ROOT/.tientien" ;;
  esac
done <"$PLAN"
printf '%s: removed; the user'"'"'s text outside the markers is kept\n' "$ME"
