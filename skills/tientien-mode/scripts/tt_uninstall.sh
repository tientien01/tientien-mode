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

# R is $1 with every `\` as `/`. Lookups leave their answer in R and start no
# process: on Windows each one costs 20 to 40 ms.
slashes() {
  R=$1
  while :; do
    case $R in *\\*) R=${R%%\\*}/${R#*\\} ;; *) return 0 ;; esac
  done
}
slashes "$0"
case $R in */*) here=${R%/*} ;; *) here=. ;; esac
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
slashes "$ROOT"
ROOT=$R
slashes "$SKILL"
SKILL=$R
MANIFEST="$SKILL/scaffold/uninstall.txt"
[ -f "$MANIFEST" ] || die "no uninstall list in $SKILL/scaffold"

# The folders the scaffold used; a profile that does not parse means the
# default ones, never a stop.
if ! norm=$(sh "$here/tt_check.sh" profile --root "$ROOT" 2>/dev/null); then
  norm=
  [ ! -f "$ROOT/.tientien/profile.yaml" ] ||
    printf 'note: .tientien/profile.yaml does not parse; the default folders are assumed for what is kept\n'
fi
NL='
'
folder() { # in R
  R=
  case $NL$norm$NL in *"$NL$1="*) R=$NL$norm$NL && R=${R#*"$NL$1="} && R=${R%%"$NL"*} ;; esac
  R=${R:-$2}
}
folder plans docs/plans/active
PLANS=$R
folder decisions docs/decisions
DECISIONS=$R

markers() {
  # as bytes: the awk of macOS gives up at a file that is not UTF-8
  LC_ALL=C awk '{ i = index($0, "<!-- TIENTIEN:BEGIN -->"); j = index($0, "<!-- TIENTIEN:END -->") }
    i { b++; if (!bl) bl = NR }
    j { e++; if (!el) el = NR }
    i && j && j < i { e = 9 } # one line, the wrong way round
    END { if (b + e == 0) print "none"; else if (b != 1 || e != 1 || bl > el) print "broken"; else print "ok" }' "$1"
}

CR=$(printf '\r')
BOM=$(printf '\357\273\277')
# In R: line $1 of the file $2 with its line end.
raw_line() {
  at_line=0
  while IFS= read -r R; do
    at_line=$((at_line + 1))
    [ "$at_line" -lt "$1" ] || { R=$R$NL && return; }
  done <"$2" # else R is a last line without a new line
}

# The file $1 without the block, every other byte as it was (D37). A block at
# the end takes the one line end before it along: tt_scaffold.sh put it there.
# (Text a user wrote right above a block with no blank line looks the same: its
# last line end goes too.)
without_block() {
  b=$(LC_ALL=C awk '/<!-- TIENTIEN:BEGIN -->/ { b = NR } /<!-- TIENTIEN:END -->/ { print b " " NR; exit }' "$1")
  e=${b#* } b=${b% *}
  raw_line "$b" "$1"
  first=${R%%'<!-- TIENTIEN:BEGIN -->'*}
  raw_line "$e" "$1"
  last=${R#*'<!-- TIENTIEN:END -->'}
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
    '{{plans_parent}}'*)
      case $PLANS in
        */ | *//* | /*) parent=$(dirname "$PLANS") ;;
        */*) parent=${PLANS%/*} ;;
        *) parent=. ;;
      esac
      dst=$parent${dst#'{{plans_parent}}'}
      ;;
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
        ok) ;;
        *) die "$dst: cannot read it, nothing was removed" ;;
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
      stay=$(LC_ALL=C awk '{ gsub(/\r/, ""); ours = index($0, ".tientien") }
        part == "now" { now[$0] = 1; if (ours) named = "named"; next }
        !ours && ($0 in now) { gsub(/ /, "~"); list = n++ ? list "," $0 : $0 }
        END { print named " " n + 0 " " list }' part=now "$target" part=src "$SKILL/scaffold/$src")
      case $stay in *' 0 '*) ;; *) printf 'lines %s %s\n' "${stay#* * }" "$dst" >>"$PLAN" ;; esac
      case $stay in named*) ;; *) continue ;; esac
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
awk '$1 == "create" && !seen[$3]++ { print $3 }' "$SKILL"/scaffold/stacks/*/manifest.txt >"$TMP/stack"
while read -r dst; do
  [ -e "$ROOT/$dst" ] && printf 'keep - %s\n' "$dst" >>"$PLAN"
done <"$TMP/stack"
set --
for file in "$ROOT"/.claude/agents/tt-*.md "$ROOT"/.codex/agents/tt-*.toml; do
  [ ! -f "$file" ] || outside "$file" || set -- "$@" "$file"
done
if [ $# -gt 0 ]; then
  grep -l 'Generated by tientien-mode scripts/gen_roles.sh' "$@" >"$TMP/roles"
  while IFS= read -r file; do
    printf 'role - %s\n' "${file#"$ROOT"/}" >>"$PLAN"
  done <"$TMP/roles"
fi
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
    unline) printf 'remove lines  %s: %s\n' "$dst" "$(LC_ALL=C awk '{ gsub(/\r/, "") } index($0, ".tientien") { printf "%s%s", (n++ ? " " : ""), $0 }' "$ROOT/$dst")" ;;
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

set -- # the generated role files
while read -r action id dst; do
  case $action in
    unblock | unline) cat "$TMP/$id" >"$ROOT/$dst" ;;
    delete) rm -f "$ROOT/$dst" ;;
    role) set -- "$@" "$ROOT/$dst" ;;
    rmdir) rm -rf "$ROOT/.tientien" ;;
  esac
done <"$PLAN"
if [ $# -gt 0 ]; then
  rm -f "$@"
  for dir in .claude .codex; do # the folders too, once empty
    case $* in *"$ROOT/$dir/agents/"*) rmdir "$ROOT/$dir/agents" 2>/dev/null && rmdir "$ROOT/$dir" 2>/dev/null ;; esac
  done
fi
printf '%s: removed; the user'"'"'s text outside the markers is kept\n' "$ME"
