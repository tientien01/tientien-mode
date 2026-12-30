#!/bin/sh
# tt-scaffold: write the base scaffold and a stack adapter into a project
# (SPEC R15, R16). POSIX sh with awk, sed and grep (R54).
#
#   sh tt_scaffold.sh [--root DIR] [--skill DIR] [--stack NAME] [--apply]
#
# Without --apply it is a dry run: it prints what it would do and writes
# nothing. Entries come from scaffold/manifest.txt; with --stack, for a new
# project, also from scaffold/new-project.txt and
# scaffold/stacks/<stack>/manifest.txt:
#   create  write the file only when it is missing; an existing file is kept
#   block   keep one TIENTIEN:BEGIN/END block; text outside it is the user's
#           (a CLAUDE.md that is a link to AGENTS.md or already imports it
#           is left alone: a block there would replace or repeat the rules;
#           so is a link that ends outside the project)
#   import  as block, but only in a file that exists
#   line    append each line the file lacks
#   done    the stack's done command; written to the profile when it is empty
#           (no stack: `done` stays as it is, and the block says so)
# Values ({{project}}, {{done}}, {{authority}}, ...) come from the profile.
# Every target is checked before anything is written: a broken marker pair, or
# a marker inside a profile value, stops the run with one line (exit 2) and
# changes nothing. Running --apply
# twice changes nothing the second time.

ME=tt-scaffold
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
STACK=""
APPLY=""
while [ $# -gt 0 ]; do
  case $1 in
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --stack) STACK=${2:?--stack needs a name} && shift ;;
    --apply) APPLY=1 ;;
    *) die "unknown argument \`$1\` (usage: tt_scaffold.sh [--root DIR] [--stack NAME] [--apply])" ;;
  esac
  shift
done
slashes "$ROOT"
ROOT=$R
slashes "$SKILL"
SKILL=$R
BASE="$SKILL/scaffold"
STACK_DIR="$BASE/stacks/$STACK"
[ -f "$BASE/manifest.txt" ] || die "no scaffold manifest in $BASE"
[ -z "$STACK" ] || [ -f "$STACK_DIR/manifest.txt" ] || die "unknown stack \`$STACK\` (known: $(ls "$BASE/stacks" | tr '\n' ' '))"
[ -f "$ROOT/.tientien/profile.yaml" ] || die "no .tientien/profile.yaml in $ROOT (run init first)"

P=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
# Lookups as in tt_check.sh: the answer is in R, no process starts.
NL='
'
get() {
  R=
  case $NL$P$NL in
    *"$NL$1="*)
      R=$NL$P$NL
      R=${R#*"$NL$1="}
      R=${R%%"$NL"*}
      ;;
  esac
}

marked= authority= tools= comma= dot=
while IFS= read -r line; do
  # A marker inside a value would end the block early (D27).
  case $line in *'<!-- TIENTIEN:BEGIN -->'* | *'<!-- TIENTIEN:END -->'*) [ -n "$marked" ] || marked=${line%%=*} ;; esac
  case $line in
    "authority[]="*) authority="$authority$comma\`${line#*=}\`" comma=', ' ;;
    "tooling[]="*) line=${line#*=} && tools="$tools$dot${line%.}" dot='. ' ;;
  esac
done <<EOF
$P
EOF
marked=${marked%"[]"}
[ -z "$marked" ] || die ".tientien/profile.yaml: \`$marked\` holds a TIENTIEN marker; take it out, nothing was written"

stack_done=""
[ -z "$STACK" ] || stack_done=$(awk '$1 == "done" { sub(/^done[ \t]+/, ""); print; exit }' "$STACK_DIR/manifest.txt")
get done
profile_done=$R
case $profile_done in '<'*) profile_done="" ;; esac # the template's placeholder
get project
project=$R
case $project in '' | '<name>') project=$(cd "$ROOT" && pwd -P) && project=${project##*/} ;; esac
get plans
plans=$R
get decisions
decisions=$R
default_authority='`AGENTS.md`'
TT_PROJECT=$project
TT_SLUG= # only a new project's files name it
[ -z "$STACK" ] || TT_SLUG=$(printf '%s' "$project" | tr 'A-Z' 'a-z' | sed 's/[^a-z0-9]\{1,\}/-/g; s/^-//; s/-$//')
TT_DONE=${profile_done:-$stack_done}
if [ -n "$TT_DONE" ]; then
  TT_RULES="- Done command: \`$TT_DONE\`. Run it before every commit; show its result lines.
- It fails or did not run: say \`not done\` and why."
else
  TT_RULES='- Done command: none yet; run what proves the change and say `no project check` in reports.'
fi
[ -z "$tools" ] || TT_RULES="$TT_RULES
- Tools: $tools."
TT_PLANS=${plans:-docs/plans/active}
TT_DECISIONS=${decisions:-docs/decisions}
TT_AUTHORITY=${authority:-$default_authority}
export TT_PROJECT TT_SLUG TT_DONE TT_RULES TT_PLANS TT_DECISIONS TT_AUTHORITY

# Stdin, or the files in "$@", with every {{name}} replaced by
# ENVIRON["TT_NAME"]; after an operand `out=N` it goes to $TT_OUT/N.
render() {
  awk '
    BEGIN {
      n = split("project slug done rules plans decisions authority", names, " ")
      for (i = 1; i <= n; i++) { k = toupper("TT_" names[i]); vals[names[i]] = ENVIRON[k] }
    }
    { sub(/\r$/, "") }
    {
      line = $0
      for (i = 1; i <= n; i++) {
        tag = "{{" names[i] "}}"
        tail = ""
        while ((j = index(line, tag)) > 0) {
          tail = tail substr(line, 1, j - 1) vals[names[i]]
          line = substr(line, j + length(tag))
        }
        line = tail line
      }
      if (out == "") print line; else print line >(ENVIRON["TT_OUT"] "/" out)
    }' "$@"
}

# The user's files are read as bytes (LC_ALL=C): the awk of macOS gives up at
# one that is not UTF-8.
# In MARKS: none, broken or ok, kept for the file asked last.
markers() {
  [ "$marks_of" != "$1" ] || return 0
  marks_of=$1
  MARKS=$(LC_ALL=C awk '{ i = index($0, "<!-- TIENTIEN:BEGIN -->"); j = index($0, "<!-- TIENTIEN:END -->") }
    i { b++; if (!bl) bl = NR }
    j { e++; if (!el) el = NR }
    i && j && j < i { e = 9 } # one line, the wrong way round
    END { if (b + e == 0) print "none"; else if (b != 1 || e != 1 || bl > el) print "broken"; else print "ok" }' "$1")
}
marks_of=

# True when the file imports AGENTS.md (`@AGENTS.md` as a word, outside code
# and outside the TIENTIEN markers). $2: the path from the file's folder to
# the root, as a pattern (an import resolves from the file that holds it).
imports_agents() {
  LC_ALL=C awk -v up="${2:-([.]/)?}" 'BEGIN { want = "(^|[ \t])@" up "AGENTS[.]md([^A-Za-z0-9_/-]|$)" }
    { sub(/\r$/, "") }
    /^[ \t]*```/ { code = !code; next }
    /<!-- TIENTIEN:BEGIN -->/ { ours = 1 }
    !code && !ours && $0 ~ want { found = 1 }
    /<!-- TIENTIEN:END -->/ { ours = 0 }
    END { exit found ? 0 : 1 }' "$1"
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

# In `why`: why this target must not be written, or nothing.
leave_alone() {
  why=
  if [ "$1" != CLAUDE.md ]; then
    :
  elif [ "$ROOT/$1" -ef "$ROOT/AGENTS.md" ]; then
    why="the same file as AGENTS.md"
  elif [ -L "$ROOT/$1" ] && [ ! -e "$ROOT/$1" ]; then
    why="a link"
  elif [ -f "$ROOT/$1" ] && markers "$ROOT/$1" && [ "$MARKS" = none ] && imports_agents "$ROOT/$1"; then
    why="it already imports AGENTS.md"
  fi
  if [ -z "$why" ] && outside "$ROOT/$1"; then why="a link to a file outside the project"; fi
}

BEGIN='<!-- TIENTIEN:BEGIN -->'
END='<!-- TIENTIEN:END -->'
# In R: line $1 of the file $2 with its line end.
raw_line() {
  at_line=0
  while IFS= read -r R; do
    at_line=$((at_line + 1))
    [ "$at_line" -lt "$1" ] || { R=$R$NL && return; }
  done <"$2" # else R is a last line without a new line
}
# The rendered block $1 with line end $2 (as printf reads it), none after the
# last line.
block_text() { awk -v eol="$2" '{ printf "%s%s", (NR > 1 ? eol : ""), $0 }' "$1"; }

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
PLAN="$TMP/plan"
: >"$PLAN"
n=0

# Every source of the manifests, rendered by one awk into $TMP/<n>, numbered
# as pass 1 counts them.
render_all() {
  rows=$#
  count=0
  for manifest in "$@"; do
    while read -r kind src dst; do
      case $kind in '' | '#'* | done) continue ;; esac
      from=${manifest%/*}/$src
      [ -f "$from" ] || break 2 # pass 1 names it
      case $from in /* | ?:*) ;; *) from=./$from ;; esac
      count=$((count + 1))
      : >"$TMP/$count"
      set -- "$@" "out=$count" "$from"
    done <"$manifest"
  done
  shift "$rows"
  [ $# -eq 0 ] || TT_OUT=$TMP render "$@"
}

# Pass 1: render every entry and decide its action; write nothing.
set -- "$BASE/manifest.txt"
[ -z "$STACK" ] || set -- "$@" "$BASE/new-project.txt" "$STACK_DIR/manifest.txt"
render_all "$@"
for manifest in "$@"; do
  dir=${manifest%/*}
  while read -r kind src dst; do
    case $kind in '' | '#'* | done) continue ;; esac
    [ -f "$dir/$src" ] || die "$manifest: no source file $src"
    case $dst in *'{{'*) dst=$(printf '%s\n' "$dst" | render) ;; esac
    n=$((n + 1))
    target="$ROOT/$dst"
    case $kind in
      create)
        if [ -e "$target" ] || [ -L "$target" ]; then action=keep; else action=create; fi
        # the file is new, but a folder above it may be a link
        if [ "$action" = create ] && outside "$target"; then
          action=leave
          echo "its folder is a link to outside the project" >"$TMP/$n.why"
        fi
        ;;
      block | import)
        leave_alone "$dst"
        if [ -n "$why" ]; then
          printf '%s\n' "$why" >"$TMP/$n.why"
          action=leave
        elif [ ! -e "$target" ]; then
          [ "$kind" = block ] || continue
          action=create
        else
          markers "$target"
          case $MARKS in
            none) action=merge ;;
            broken) die "$dst: needs exactly one TIENTIEN:BEGIN before one TIENTIEN:END; fix it by hand, nothing was written" ;;
            ok)
              LC_ALL=C awk '/<!-- TIENTIEN:BEGIN -->/ { on = 1; sub(/^.*<!-- TIENTIEN:BEGIN/, "<!-- TIENTIEN:BEGIN") }
                on { last = sub(/TIENTIEN:END -->.*$/, "TIENTIEN:END -->"); sub(/\r$/, ""); print; if (last) exit }' "$target" >"$TMP/old"
              if cmp -s "$TMP/old" "$TMP/$n"; then action=unchanged; else action=merge; fi
              ;;
            *) die "$dst: cannot read it, nothing was written" ;;
          esac
        fi
        ;;
      line)
        leave_alone "$dst"
        have=$target
        [ -f "$have" ] || have=/dev/null
        LC_ALL=C awk 'part == "have" { gsub(/\r/, ""); have[$0] = 1; next }
          $0 != "" && !($0 in have)' part=have "$have" part=want "$TMP/$n" >"$TMP/$n.add"
        if [ -n "$why" ]; then
          printf '%s\n' "$why" >"$TMP/$n.why"
          action=leave
        elif [ -s "$TMP/$n.add" ]; then
          action=append
        else
          action=unchanged
        fi
        ;;
      *) die "$manifest: unknown kind \`$kind\`" ;;
    esac
    printf '%s %s %s\n' "$n" "$action" "$dst" >>"$PLAN"
  done <"$manifest"
done
set_done=""
[ -n "$profile_done" ] || set_done=$stack_done

# Pass 2: report, and write with --apply.
marks_of=
changed=0
while read -r i action dst; do
  target="$ROOT/$dst"
  case $action in
    keep) printf '%s: keep %s (exists)\n' "$ME" "$dst" ;;
    leave) IFS= read -r why <"$TMP/$i.why" && printf '%s: keep %s (%s)\n' "$ME" "$dst" "$why" ;;
    unchanged) printf '%s: unchanged %s\n' "$ME" "$dst" ;;
    create)
      changed=1
      printf '%s: create %s\n' "$ME" "$dst"
      if [ -n "$APPLY" ]; then
        { [ -d "${target%/*}" ] || mkdir -p "${target%/*}"; } && cp "$TMP/$i" "$target" || die "cannot write $dst"
        case $dst in *.sh) chmod +x "$target" 2>/dev/null ;; esac
      fi
      ;;
    merge)
      changed=1
      printf '%s: merge %s (between the TIENTIEN markers; text outside them kept)\n' "$ME" "$dst"
      if [ -n "$APPLY" ]; then
        CR=$(printf '\r')
        markers "$target"
        if [ "$MARKS" = none ]; then
          # tt_uninstall.sh takes out these bytes and no others (D37)
          eol='\n'
          raw_line 1 "$target"
          case $R in *"$CR$NL") eol='\r\n' ;; esac
          { [ ! -s "$target" ] || printf "$eol"; block_text "$TMP/$i" "$eol"; printf "$eol"; } >>"$target" ||
            die "cannot write $dst"
        else
          # head and tail keep every byte of the lines outside; awk would turn
          # CRLF into LF on Windows and add a missing last newline. On the
          # marker lines, what is before BEGIN or after END is the user's (D29).
          b=$(LC_ALL=C awk '/<!-- TIENTIEN:BEGIN -->/ { b = NR } /<!-- TIENTIEN:END -->/ { print b " " NR; exit }' "$target")
          e=${b#* } b=${b% *}
          raw_line "$b" "$target"
          open=$R
          raw_line "$e" "$target"
          close=${R#*"$END"}
          eol='\n'
          case $open in *"$CR$NL") eol='\r\n' ;; esac
          {
            [ "$b" -eq 1 ] || head -n $((b - 1)) "$target"
            printf '%s' "${open%%"$BEGIN"*}"
            block_text "$TMP/$i" "$eol"
            printf '%s' "$close"
            tail -n +$((e + 1)) "$target"
          } >"$TMP/new" && cp "$TMP/new" "$target" || die "cannot write $dst"
        fi
      fi
      ;;
    append)
      changed=1
      while IFS= read -r want; do printf '%s: append %s: %s\n' "$ME" "$dst" "$want"; done <"$TMP/$i.add"
      if [ -n "$APPLY" ]; then
        if [ -s "$target" ] && [ -n "$(tail -c 1 "$target")" ]; then printf '\n' >>"$target"; fi
        cat "$TMP/$i.add" >>"$target" || die "cannot write $dst"
      fi
      ;;
  esac
done <"$PLAN"
if [ -n "$set_done" ] && outside "$ROOT/.tientien/profile.yaml"; then
  printf '%s: keep profile (a link to a file outside the project); set `done: %s` there yourself\n' "$ME" "$set_done"
elif [ -n "$set_done" ]; then
  changed=1
  printf '%s: set profile done: %s\n' "$ME" "$set_done"
  if [ -n "$APPLY" ]; then
    awk -v d="$set_done" '{ sub(/\r$/, "") } /^done:/ { print "done: " d; seen = 1; next } { print }
      END { if (!seen) print "done: " d }' \
      "$ROOT/.tientien/profile.yaml" >"$TMP/profile" && cp "$TMP/profile" "$ROOT/.tientien/profile.yaml"
  fi
fi

note() { printf '%s: note: %s\n' "$ME" "$1"; }

# With no CLAUDE.md the host reads AGENTS.md itself, but not beside one of
# these files, here or in a folder above, unless it is imported. They may be
# personal or another project's: say it, edit nothing.
hidden_rules() {
  # ~/.claude/CLAUDE.md is the user's own: read beside AGENTS.md, never instead
  if [ -f "$ROOT/.claude/CLAUDE.md" ] && ! [ "$ROOT/.claude" -ef "${HOME:-/}/.claude" ]; then # the team's: a personal import does not cover it
    imports_agents "$ROOT/.claude/CLAUDE.md" '[.][.]/' ||
      note ".claude/CLAUDE.md is read instead of AGENTS.md; add the line \`@../AGENTS.md\` to it"
    return
  fi
  if [ -f "$ROOT/CLAUDE.local.md" ]; then
    imports_agents "$ROOT/CLAUDE.local.md" ||
      note "CLAUDE.local.md is read instead of AGENTS.md; add the line \`@AGENTS.md\` to it"
    return
  fi
  up=$(cd "$ROOT" && pwd -P)
  while up=${up%/*} && [ -n "$up" ]; do # not the filesystem root: the host skips it
    for f in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md; do
      [ -f "$up/$f" ] || continue
      [ "$f" = .claude/CLAUDE.md ] && [ "$up/.claude" -ef "${HOME:-/}/.claude" ] && continue
      note "$up/$f is read instead of AGENTS.md; a CLAUDE.md here with the line \`@AGENTS.md\` fixes it"
      return
    done
  done
}
[ -e "$ROOT/CLAUDE.md" ] || [ -L "$ROOT/CLAUDE.md" ] || hidden_rules

# git is asked from the folder that holds `.git`. From the project's own, when
# that is a subfolder, git could take files there for a repository and run a
# program its config names (D31).
top=$(cd -P "$ROOT" && pwd -P)
inner=
while [ ! -e "$top/.git" ]; do
  case $top in */*) inner=${top##*/}/$inner && top=${top%/*} ;; *) break ;; esac
done
ask_git() {
  [ -e "$top/.git" ] && git -c core.fsmonitor=false -C "$top/" "$@" >/dev/null 2>&1
}
# True when git, asked in a repo, says no rule ignores the path.
not_ignored() {
  [ -e "$top/.git" ] || return 1
  ask_git check-ignore -q --no-index -- "$inner$1"
  [ $? -eq 1 ]
}
# A repo that has files keeps its ignore rules (SPEC R15): report only.
if ask_git ls-files --error-unmatch -- ":(literal)$inner.env"; then
  note ".env is committed to git; an ignore rule does not take it out"
elif [ -z "$STACK" ] && not_ignored .env; then
  note "git does not ignore .env"
fi
# A file we wrote covers this; one that was there before may not.
if { [ -e "$ROOT/.tientien/.gitignore" ] || [ -L "$ROOT/.tientien/.gitignore" ]; } && not_ignored .tientien/state/mode; then
  note "git does not ignore .tientien/state/ (personal files); add \`/state/*\` to .tientien/.gitignore"
elif [ -e "$ROOT/.tientien/.gitignore" ] && not_ignored .tientien/state/friction.md; then
  note "git does not ignore the friction log, which is private (SPEC R24); remove \`!/state/friction.md\` from .tientien/.gitignore, or \`!.tientien/state/friction.md\` from .gitignore"
fi
if [ -e "$ROOT/.tientien/.gitignore" ] && not_ignored .tientien/profile.local.yaml; then
  note "git does not ignore .tientien/profile.local.yaml (personal settings); add \`/profile.local.yaml\` to .tientien/.gitignore"
fi

if [ "$changed" = 0 ]; then
  printf '%s: nothing to change\n' "$ME"
elif [ -z "$APPLY" ]; then
  printf '%s: dry run, nothing written (rerun with --apply after the user says yes)\n' "$ME"
fi
