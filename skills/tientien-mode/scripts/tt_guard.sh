#!/bin/sh
# tt-guard: check that a role changed only what its permission level allows.
# POSIX sh with git, awk and sed (SPEC R54). Works for any vendor, because it
# looks at git, not at the agent:
#
#   sh tt_guard.sh [--cwd DIR] snapshot > ../before.txt  before the role
#   sh tt_guard.sh [--cwd DIR] [--skill DIR] check <role> ../before.txt \
#       [--allow GLOB]... [--protect GLOB]...            after it finishes
#
# Keep the snapshot outside the repo: inside, it is a changed file itself.
#
# Touched files = files whose content differs from the snapshot, plus files
# changed by commits made since. Levels (roles/<role>.md `tools`): read-only
# and run-only may touch nothing; tests-only only the profile's `tests` globs
# (default tests/*); write-own-scope only `--allow` globs (any when none).
# `--protect` globs are never allowed. Reports only, never reverts: the Lead
# decides. Exit 1 on a violation, 2 with one line on bad input.
#
# Snapshot format: `head <sha>` then one `<blob sha or missing> <path>` per
# modified, staged or untracked file, and per file git was told not to look at
# (assume-unchanged, skip-worktree).
# Not seen: files git ignores, and edits inside a submodule or a nested repo
# that was already changed at the snapshot.

ME=tt-guard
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
CWD=.
SKILL="$here/.."
CMD=""
ROLE=""
BEFORE=""
ALLOW=""
PROTECT=""
NL='
'
while [ $# -gt 0 ]; do
  case $1 in
    --cwd) CWD=${2:?--cwd needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --allow) ALLOW="$ALLOW${2:?--allow needs a glob}$NL" && shift ;;
    --protect) PROTECT="$PROTECT${2:?--protect needs a glob}$NL" && shift ;;
    snapshot | check) CMD=$1 ;;
    *)
      if [ "$CMD" = check ] && [ -z "$ROLE" ]; then
        ROLE=$1
      elif [ "$CMD" = check ] && [ -z "$BEFORE" ]; then
        BEFORE=$1
      else
        die "unknown argument \`$1\` (usage: tt_guard.sh snapshot | check <role> <before>)"
      fi
      ;;
  esac
  shift
done
slashes "$SKILL"
SKILL=$R

TOP=$(git -C "$CWD" rev-parse --show-toplevel 2>/dev/null) || die "not inside a git repository: $CWD"

# git puts a path with a space, a quote or a backslash in quotes.
unquote() { sed '/^".*"$/{ s/^"//; s/"$//; s/\\\(["\\]\)/\1/g; }'; }

snapshot() {
  printf 'head %s\n' "$(git -C "$TOP" rev-parse -q --verify HEAD || echo none)"
  {
    # --no-renames: a moved file is two entries, its old name one of them
    git -C "$TOP" -c core.quotepath=off status --porcelain=v1 --no-renames --untracked-files=all | sed 's/^...//'
    git -C "$TOP" -c core.quotepath=off ls-files -v | sed -n 's/^[a-zS] //p'
  } | unquote |
    while IFS= read -r path; do
      if [ -f "$TOP/$path" ]; then
        printf '%s %s\n' "$(git -C "$TOP" hash-object -- "$path")" "$path"
      else
        printf 'missing %s\n' "$path"
      fi
    done
}

# One glob per line in $2; true when $1 matches any (case: `*` crosses `/`).
matches() {
  globs=$2
  while [ -n "$globs" ]; do
    glob=${globs%%"$NL"*}
    globs=${globs#*"$NL"} # every glob ends in a new line
    [ -n "$glob" ] || continue
    # shellcheck disable=SC2254
    case $1 in $glob) return 0 ;; esac
  done
  return 1
}

if [ "$CMD" = snapshot ]; then
  snapshot
  exit 0
fi
[ "$CMD" = check ] || die "usage: tt_guard.sh snapshot | check <role> <before>"
[ -n "$ROLE" ] && [ -n "$BEFORE" ] || die "check needs <role> and <before>"
[ -f "$BEFORE" ] || die "no snapshot file $BEFORE"
old_head=
IFS= read -r old_head <"$BEFORE" || :
case $old_head in 'head '*) old_head=${old_head#head } && old_head=${old_head%[[:cntrl:]]} ;; *) die "$BEFORE: not a tt_guard snapshot" ;; esac

role_file="$SKILL/roles/$ROLE.md"
if [ ! -f "$role_file" ]; then
  known=$(ls "$SKILL/roles" 2>/dev/null | sed -n 's/\.md$//p' | tr '\n' ' ')
  die "unknown role \`$ROLE\` (known: ${known% })"
fi
LEVEL=$(awk '{ sub(/\r$/, "") } NR == 1 && $0 != "---" { exit } NR > 1 && $0 == "---" { exit }
  /^tools:/ { sub(/^tools:[ \t]*/, ""); print; exit }' "$role_file")
case $LEVEL in
  read-only | run-only | tests-only | write-own-scope) ;;
  *) die "$role_file: \`tools\` must be read-only, run-only, tests-only or write-own-scope" ;;
esac
if [ "$LEVEL" = tests-only ] && [ -z "$ALLOW" ]; then
  tests=$(sh "$here/tt_check.sh" profile --root "$TOP" 2>/dev/null | sed -n 's/^tests\[\]=//p; s/^tests=//p')
  ALLOW=${tests:-tests/*}$NL
fi

now=$(snapshot)
new_head=${now%%"$NL"*}
new_head=${new_head#head }
touched=$(
  printf '%s\n' "$now" | awk '
    FNR == 1 { next }
    { if (side == "O") gsub(/\r/, "")
      sha = $1; path = substr($0, length(sha) + 2)
      if (side == "N") n[path] = sha; else o[path] = sha; all[path] = 1 }
    END { for (p in all) if (n[p] != o[p]) print p }' side=N - side=O "$BEFORE"
  if [ "$old_head" = "$new_head" ]; then
    :
  elif [ "$old_head" = none ]; then
    git -C "$TOP" -c core.quotepath=off ls-tree -r --full-tree --name-only HEAD | unquote
  else
    # --no-renames: a moved file counts under its old name too (D35)
    commits=$(git -C "$TOP" -c core.quotepath=off diff --no-renames --name-only "$old_head" HEAD) || exit 1
    printf '%s\n' "$commits" | unquote
  fi
) || die "cannot compare with commit $old_head of the snapshot, so nothing is proved"
case $touched in *"$NL"*) touched=$(printf '%s\n' "$touched" | sed '/^$/d' | sort -u) ;; esac

bad=""
count=0
while IFS= read -r path; do
  [ -n "$path" ] || continue
  count=$((count + 1))
  if matches "$path" "$PROTECT"; then
    bad="$bad$path: protected$NL"
  elif [ "$LEVEL" = read-only ] || [ "$LEVEL" = run-only ]; then
    bad="$bad$path: a $LEVEL role may not change files$NL"
  elif [ -n "$ALLOW" ] && ! matches "$path" "$ALLOW"; then
    bad="$bad$path: outside the allowed scope [$(printf '%s' "$ALLOW" | tr '\n' ' ' | sed 's/ $//')]$NL"
  fi
done <<EOF
$touched
EOF

if [ -n "$bad" ]; then
  while [ -n "$bad" ]; do
    printf '%s: %s\n' "$ME" "${bad%%"$NL"*}"
    bad=${bad#*"$NL"}
  done
  exit 1
fi
printf '%s: ok (%s, %s files touched)\n' "$ME" "$ROLE" "$count"
