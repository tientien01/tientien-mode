#!/bin/sh
# tt-scaffold: write the base scaffold and a stack adapter into a project
# (SPEC R15, R16). POSIX sh with awk, sed and grep (R54).
#
#   sh tt_scaffold.sh [--root DIR] [--skill DIR] [--stack NAME] [--apply]
#
# Without --apply it is a dry run: it prints what it would do and writes
# nothing. Entries come from scaffold/manifest.txt and
# scaffold/stacks/<stack>/manifest.txt (stack default `sh`):
#   create  write the file only when it is missing; an existing file is kept
#   block   keep one TIENTIEN:BEGIN/END block; text outside it is the user's
#           (a CLAUDE.md that is a link to AGENTS.md or already imports it
#           is left alone: a block there would replace or repeat the rules)
#   line    append each line the file lacks
#   done    the stack's done command; written to the profile when it is empty
# Values ({{project}}, {{done}}, {{authority}}, ...) come from the profile.
# Every target is checked before anything is written: a broken marker pair
# stops the run with one line (exit 2) and changes nothing. Running --apply
# twice changes nothing the second time.

ME=tt-scaffold
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
ROOT=.
SKILL="$here/.."
STACK=sh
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
ROOT=$(printf '%s' "$ROOT" | tr '\\' '/')
SKILL=$(printf '%s' "$SKILL" | tr '\\' '/')
BASE="$SKILL/scaffold"
STACK_DIR="$BASE/stacks/$STACK"
[ -f "$BASE/manifest.txt" ] || die "no scaffold manifest in $BASE"
[ -f "$STACK_DIR/manifest.txt" ] || die "unknown stack \`$STACK\` (known: $(ls "$BASE/stacks" | tr '\n' ' '))"
[ -f "$ROOT/.tientien/profile.yaml" ] || die "no .tientien/profile.yaml in $ROOT (run init first)"

P=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
get() { printf '%s\n' "$P" | awk -v k="$1" 'index($0, k "=") == 1 { print substr($0, length(k) + 2); exit }'; }
items() { printf '%s\n' "$P" | awk -v k="$1" 'index($0, k "[]=") == 1 { print substr($0, length(k) + 4) }'; }

stack_done=$(awk '$1 == "done" { sub(/^done[ \t]+/, ""); print; exit }' "$STACK_DIR/manifest.txt")
profile_done=$(get done)
case $profile_done in '<'*) profile_done="" ;; esac # the template's placeholder
project=$(get project)
case $project in '' | '<name>') project=$(basename "$(cd "$ROOT" && pwd -P)") ;; esac
plans=$(get plans)
decisions=$(get decisions)
authority=$(items authority | awk '{ printf "%s`%s`", (NR > 1 ? ", " : ""), $0 }')
default_authority='`AGENTS.md`'
TT_PROJECT=$project
TT_SLUG=$(printf '%s' "$project" | tr 'A-Z' 'a-z' | sed 's/[^a-z0-9]\{1,\}/-/g; s/^-//; s/-$//')
TT_DONE=${profile_done:-$stack_done}
TT_PLANS=${plans:-docs/plans/active}
TT_PLANS_PARENT=$(dirname "$TT_PLANS")
TT_DECISIONS=${decisions:-docs/decisions}
TT_AUTHORITY=${authority:-$default_authority}
TT_AUTHORITY_LIST=$(items authority | awk '{ print "- `" $0 "`: authority; it wins over code and other docs." }')
export TT_PROJECT TT_SLUG TT_DONE TT_PLANS TT_PLANS_PARENT TT_DECISIONS TT_AUTHORITY TT_AUTHORITY_LIST

# stdin with every {{name}} replaced by ENVIRON["TT_NAME"].
render() {
  awk '
    BEGIN {
      n = split("project slug done plans plans_parent decisions authority authority_list", names, " ")
      for (i = 1; i <= n; i++) { k = toupper("TT_" names[i]); vals[names[i]] = ENVIRON[k] }
    }
    { sub(/\r$/, "") }
    {
      line = $0
      for (i = 1; i <= n; i++) {
        tag = "{{" names[i] "}}"
        out = ""
        while ((j = index(line, tag)) > 0) {
          out = out substr(line, 1, j - 1) vals[names[i]]
          line = substr(line, j + length(tag))
        }
        line = out line
      }
      print line
    }'
}

markers() {
  awk '/<!-- TIENTIEN:BEGIN -->/ { b++; if (!bl) bl = NR }
    /<!-- TIENTIEN:END -->/ { e++; if (!el) el = NR }
    END { if (b + e == 0) print "none"; else if (b != 1 || e != 1 || bl > el) print "broken"; else print "ok" }' "$1"
}

# True when the file imports AGENTS.md (`@AGENTS.md` as a word, outside code
# and outside the TIENTIEN markers).
imports_agents() {
  awk '{ sub(/\r$/, "") }
    /^[ \t]*```/ { code = !code; next }
    /<!-- TIENTIEN:BEGIN -->/ { ours = 1 }
    !code && !ours && /(^|[ \t])@(\.\/)?AGENTS\.md([^A-Za-z0-9_\/-]|$)/ { found = 1 }
    /<!-- TIENTIEN:END -->/ { ours = 0 }
    END { exit found ? 0 : 1 }' "$1"
}

# Why this block target must not be written, or nothing.
leave_alone() {
  [ "$1" = CLAUDE.md ] || return 0
  if [ "$ROOT/$1" -ef "$ROOT/AGENTS.md" ]; then
    echo "the same file as AGENTS.md"
  elif [ -L "$ROOT/$1" ] && [ ! -e "$ROOT/$1" ]; then
    echo "a link"
  elif [ -f "$ROOT/$1" ] && [ "$(markers "$ROOT/$1")" = none ] && imports_agents "$ROOT/$1"; then
    echo "it already imports AGENTS.md"
  fi
}

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
PLAN="$TMP/plan"
: >"$PLAN"
n=0

# Pass 1: render every entry and decide its action; write nothing.
for manifest in "$BASE/manifest.txt" "$STACK_DIR/manifest.txt"; do
  dir=$(dirname "$manifest")
  while read -r kind src dst; do
    case $kind in '' | '#'* | done) continue ;; esac
    [ -f "$dir/$src" ] || die "$manifest: no source file $src"
    dst=$(printf '%s\n' "$dst" | render)
    n=$((n + 1))
    render <"$dir/$src" >"$TMP/$n"
    target="$ROOT/$dst"
    case $kind in
      create)
        if [ -e "$target" ]; then action=keep; else action=create; fi
        ;;
      block)
        leave_alone "$dst" >"$TMP/$n.why"
        if [ -s "$TMP/$n.why" ]; then
          action=leave
        elif [ ! -e "$target" ]; then
          action=create
        else
          case $(markers "$target") in
            none) action=merge ;;
            broken) die "$dst: needs exactly one TIENTIEN:BEGIN before one TIENTIEN:END; fix it by hand, nothing was written" ;;
            ok)
              awk '/<!-- TIENTIEN:BEGIN -->/ { on = 1 } on { sub(/\r$/, ""); print } /<!-- TIENTIEN:END -->/ { on = 0 }' "$target" >"$TMP/old"
              if cmp -s "$TMP/old" "$TMP/$n"; then action=unchanged; else action=merge; fi
              ;;
          esac
        fi
        ;;
      line)
        : >"$TMP/$n.add"
        while IFS= read -r want; do
          [ -n "$want" ] || continue
          if [ ! -f "$target" ] || ! tr -d '\r' <"$target" | grep -qxF -- "$want"; then
            printf '%s\n' "$want" >>"$TMP/$n.add"
          fi
        done <"$TMP/$n"
        if [ -s "$TMP/$n.add" ]; then action=append; else action=unchanged; fi
        ;;
      *) die "$manifest: unknown kind \`$kind\`" ;;
    esac
    printf '%s %s %s\n' "$n" "$action" "$dst" >>"$PLAN"
  done <"$manifest"
done
set_done=""
[ -n "$profile_done" ] || set_done=$stack_done

# Pass 2: report, and write with --apply.
changed=0
while read -r i action dst; do
  target="$ROOT/$dst"
  case $action in
    keep) printf '%s: keep %s (exists)\n' "$ME" "$dst" ;;
    leave) printf '%s: keep %s (%s)\n' "$ME" "$dst" "$(cat "$TMP/$i.why")" ;;
    unchanged) printf '%s: unchanged %s\n' "$ME" "$dst" ;;
    create)
      changed=1
      printf '%s: create %s\n' "$ME" "$dst"
      if [ -n "$APPLY" ]; then
        mkdir -p "$(dirname "$target")" && cp "$TMP/$i" "$target" || die "cannot write $dst"
        case $dst in *.sh) chmod +x "$target" 2>/dev/null ;; esac
      fi
      ;;
    merge)
      changed=1
      printf '%s: merge %s (between the TIENTIEN markers; text outside them kept)\n' "$ME" "$dst"
      if [ -n "$APPLY" ]; then
        if [ "$(markers "$target")" = none ]; then
          { [ -s "$target" ] && printf '\n'; cat "$TMP/$i"; } >>"$target" || die "cannot write $dst"
        else
          awk -v block="$TMP/$i" '
            /<!-- TIENTIEN:BEGIN -->/ { while ((getline l < block) > 0) print l; skip = 1; next }
            /<!-- TIENTIEN:END -->/ { skip = 0; next }
            !skip { print }' "$target" >"$TMP/new" && cp "$TMP/new" "$target" || die "cannot write $dst"
        fi
      fi
      ;;
    append)
      changed=1
      sed "s|^|$ME: append $dst: |" "$TMP/$i.add"
      if [ -n "$APPLY" ]; then
        if [ -s "$target" ] && [ -n "$(tail -c 1 "$target")" ]; then printf '\n' >>"$target"; fi
        cat "$TMP/$i.add" >>"$target" || die "cannot write $dst"
      fi
      ;;
  esac
done <"$PLAN"
if [ -n "$set_done" ]; then
  changed=1
  printf '%s: set profile done: %s\n' "$ME" "$set_done"
  if [ -n "$APPLY" ]; then
    awk -v d="$set_done" '{ sub(/\r$/, "") } /^done:/ { print "done: " d; seen = 1; next } { print }
      END { if (!seen) print "done: " d }' \
      "$ROOT/.tientien/profile.yaml" >"$TMP/profile" && cp "$TMP/profile" "$ROOT/.tientien/profile.yaml"
  fi
fi

if [ "$changed" = 0 ]; then
  printf '%s: nothing to change\n' "$ME"
elif [ -z "$APPLY" ]; then
  printf '%s: dry run, nothing written (rerun with --apply after the user says yes)\n' "$ME"
fi
