#!/bin/sh
# tt-uninstall: remove what tientien-mode wrote into a project (SPEC R37).
# POSIX sh with awk, sed and grep (R54).
#
#   sh tt_uninstall.sh [--root DIR] [--skill DIR] [--apply]
#
# Without --apply it is a dry run: it lists what it would remove and writes
# nothing. What it removes, from scaffold/uninstall.txt (every version's rows):
#   block  the TIENTIEN:BEGIN/END block, markers included; text outside it is
#          the user's and stays; a file left empty is removed. A link that
#          ends outside the project is left alone, here and below
#   line   lines that name .tientien (the user's other lines, `.env*`
#          included, stay: removing them could expose secrets)
#   .tientien/  the profile and state folder
# and the tt-* role files gen_roles.sh generated (known by their header).
# Everything else the scaffold wrote is listed as kept: `create` files
# (READMEs, placeholders), every stack's files (check script, tests), which
# may hold the user's text, and the other appended lines. A broken marker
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
MANIFEST="$SKILL/scaffold/uninstall.txt"
[ -f "$MANIFEST" ] || die "no uninstall list in $SKILL/scaffold"

# The folders the scaffold used; a profile that does not parse means the
# default ones, never a stop.
if ! norm=$(sh "$here/tt_check.sh" profile --root "$ROOT" 2>/dev/null); then
  norm=
  [ ! -f "$ROOT/.tientien/profile.yaml" ] ||
    printf 'note: .tientien/profile.yaml does not parse; the default folders are assumed for what is kept\n'
fi
folder() {
  v=$(printf '%s\n' "$norm" | sed -n "s/^$1=//p" | sed -n 1p)
  printf '%s' "${v:-$2}"
}
PLANS=$(folder plans docs/plans/active)
DECISIONS=$(folder decisions docs/decisions)

markers() {
  awk '{ i = index($0, "<!-- TIENTIEN:BEGIN -->"); j = index($0, "<!-- TIENTIEN:END -->") }
    i { b++; if (!bl) bl = NR }
    j { e++; if (!el) el = NR }
    i && j && j < i { e = 9 } # one line, the wrong way round
    END { if (b + e == 0) print "none"; else if (b != 1 || e != 1 || bl > el) print "broken"; else print "ok" }' "$1"
}

NL='
'
CR=$(printf '\r')
BOM=$(printf '\357\273\277')
# Line $1 of the file $2 with its line end, then an x: `$(...)` drops a last
# new line.
raw_line() { tail -n +"$1" "$2" | head -n 1 && printf x; }

# The file $1 without the block, every other byte as it was (D37). A block at
# the end takes the one line end before it along: tt_scaffold.sh put it there.
# (Text a user wrote right above a block with no blank line looks the same: its
# last line end goes too.)
without_block() {
  b=$(awk '/<!-- TIENTIEN:BEGIN -->/ { print NR; exit }' "$1")
  e=$(awk '/<!-- TIENTIEN:END -->/ { print NR; exit }' "$1")
  first=$(raw_line "$b" "$1")
  first=${first%%'<!-- TIENTIEN:BEGIN -->'*}
  last=$(raw_line "$e" "$1")
  last=${last#*'<!-- TIENTIEN:END -->'}
  last=${last%x}
  # The marker line goes whole when it held no text of the user's (D29).
  case ${first#"$BOM"}$last in "$NL" | "$CR$NL") last= ;; esac
  : >"$TMP/top"
  [ "$b" -eq 1 ] || head -n $((b - 1)) "$1" >"$TMP/top"
  tail -n +$((e + 1)) "$1" >"$TMP/tail"
  if [ -z "$first$last" ] && [ -s "$TMP/top" ] && [ ! -s "$TMP/tail" ]; then
    size=$(wc -c <"$TMP/top")
    case $(tail -c 2 "$TMP/top" && printf x) in *"$CR$NL"x) size=$((size - 2)) ;; *"$NL"x) size=$((size - 1)) ;; esac
    if [ "$size" -gt 0 ]; then head -c "$size" "$TMP/top"; fi
  else
    cat "$TMP/top"
    printf '%s' "$first$last"
    cat "$TMP/tail"
  fi
}

# True when the link $1 ends inside the project. In doubt, no: writing through
# it would change a file that is not the project's (D26).
ends_inside() {
  at=$1 hops=0
  while [ -L "$at" ]; do
    hops=$((hops + 1))
    [ "$hops" -le 40 ] && to=$(readlink "$at") || return 1
    case $to in /* | [A-Za-z]:*) at=$to ;; *) at=${at%/*}/$to ;; esac
  done
  real=$(cd -P "${at%/*}/" 2>/dev/null && pwd -P) && base=$(cd -P "$ROOT" && pwd -P) || return 1
  case $real/ in "${base%/}"/*) ;; *) return 1 ;; esac
}

# True when $1, a path below $ROOT, or a folder it is in is a link that ends
# outside the project. No process starts when nothing on the way is a link.
outside() {
  p=$1
  while [ "$p" != "$ROOT" ]; do
    [ ! -L "$p" ] || { ! ends_inside "$1"; return; }
    case $p in */*) p=${p%/*} ;; *) return 1 ;; esac
  done
  return 1
}

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
PLAN="$TMP/plan"
: >"$PLAN"
n=0

# Pass 1: decide every action; write nothing.
while read -r kind src dst; do
  case $kind in '' | '#'*) continue ;; esac
  case $dst in
    '{{plans}}'*) dst=$PLANS${dst#'{{plans}}'} ;;
    '{{plans_parent}}'*) dst=$(dirname "$PLANS")${dst#'{{plans_parent}}'} ;;
    '{{decisions}}'*) dst=$DECISIONS${dst#'{{decisions}}'} ;;
  esac
  target="$ROOT/$dst"
  if [ "$kind" != create ] && [ -f "$target" ] && grep -q -e 'TIENTIEN:BEGIN' -e '[.]tientien' "$target" && outside "$target"; then
    printf 'outside - %s\n' "$dst" >>"$PLAN"
    continue
  fi
  case $kind in
    block)
      [ -f "$target" ] || continue
      case $(markers "$target") in
        none) continue ;;
        broken) die "$dst: needs exactly one TIENTIEN:BEGIN before one TIENTIEN:END; fix it by hand, nothing was removed" ;;
      esac
      n=$((n + 1))
      without_block "$target" >"$TMP/$n"
      if [ -s "$TMP/$n" ]; then
        printf 'unblock %s %s\n' "$n" "$dst" >>"$PLAN"
      else
        printf 'delete %s %s\n' "$n" "$dst" >>"$PLAN"
      fi
      ;;
    line)
      [ -f "$target" ] || continue
      # the appended lines that stay, to name them
      tr -d '\r' <"$target" >"$TMP/now"
      tr -d '\r' <"$SKILL/scaffold/$src" | grep -vF '.tientien' | grep -xF -f "$TMP/now" >"$TMP/stay" &&
        printf 'lines %s %s\n' "$(tr '\n' ',' <"$TMP/stay" | sed 's/,$//; s/ /~/g')" "$dst" >>"$PLAN"
      grep -F '.tientien' "$TMP/now" >/dev/null || continue
      n=$((n + 1))
      # `read`, not sed or grep: on Windows those turn CRLF into LF (D37)
      while IFS= read -r text; do
        case $text in *.tientien*) ;; *) printf '%s\n' "$text" ;; esac
      done <"$target" >"$TMP/$n"
      case $text in *.tientien*) ;; *) printf '%s' "$text" >>"$TMP/$n" ;; esac # no last new line
      printf 'unline %s %s\n' "$n" "$dst" >>"$PLAN"
      ;;
    create) [ -e "$target" ] && printf 'keep - %s\n' "$dst" >>"$PLAN" ;;
  esac
done <"$MANIFEST"
# Which stack was applied is not recorded: name every stack's files found.
cat "$SKILL"/scaffold/stacks/*/manifest.txt | awk '$1 == "create" && !seen[$3]++ { print $3 }' >"$TMP/stack"
while read -r dst; do
  [ -e "$ROOT/$dst" ] && printf 'keep - %s\n' "$dst" >>"$PLAN"
done <"$TMP/stack"
for file in "$ROOT"/.claude/agents/tt-*.md "$ROOT"/.codex/agents/tt-*.toml; do
  [ -f "$file" ] && grep -q 'Generated by tientien-mode scripts/gen_roles.sh' "$file" && ! outside "$file" &&
    printf 'role - %s\n' "${file#"$ROOT"/}" >>"$PLAN"
done
[ -d "$ROOT/.tientien" ] && printf 'rmdir - .tientien/\n' >>"$PLAN"

sed -n 's/^outside - //p' "$PLAN" | while IFS= read -r dst; do
  printf 'keep          %s (a link to a file outside the project; take our lines out there yourself)\n' "$dst"
done
if ! grep -qvE '^(keep|lines|outside) ' "$PLAN"; then
  printf '%s: nothing to remove\n' "$ME"
  exit 0
fi

# Report, then (with --apply) act.
while read -r action id dst; do
  case $action in
    unblock) printf 'remove block  %s (text outside the markers stays)\n' "$dst" ;;
    delete) printf 'remove file   %s (it held only the block)\n' "$dst" ;;
    unline) printf 'remove lines  %s: %s\n' "$dst" "$(tr -d '\r' <"$ROOT/$dst" | grep -F '.tientien' | tr '\n' ' ' | sed 's/ $//')" ;;
    rmdir)
      printf 'remove folder %s (profile and state)\n' "$dst"
      [ ! -f "$ROOT/.tientien/profile.local.yaml" ] ||
        printf 'remove file   .tientien/profile.local.yaml (your personal settings; git has no copy)\n'
      ;;
    role) printf 'remove file   %s (generated role file)\n' "$dst" ;;
    keep) printf 'keep          %s (may hold your text)\n' "$dst" ;;
    lines) printf 'keep          %s (your lines, and: %s)\n' "$dst" "$(printf '%s' "$id" | sed 's/,/, /g; s/~/ /g')" ;;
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
    role)
      rm -f "$ROOT/$dst"
      dir=$(dirname "$ROOT/$dst") # the folders too, once empty
      rmdir "$dir" 2>/dev/null && rmdir "$(dirname "$dir")" 2>/dev/null
      ;;
    rmdir) rm -rf "$ROOT/.tientien" ;;
  esac
done <"$PLAN"
printf '%s: removed; the user'"'"'s text outside the markers is kept\n' "$ME"
