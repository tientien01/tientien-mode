#!/bin/sh
# tt-guard: check that a role changed only what its permission level allows.
# POSIX sh with git, awk and sed (SPEC R54). Works for any vendor, because it
# looks at git, not at the agent:
#
#   sh tt_guard.sh [--cwd DIR] [--worker] [--protect GLOB]... snapshot \
#       > ../before.txt                                   before the role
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
# `snapshot --worker` is for one agent beside the Lead. The check then also
# reports what it did outside its files: branches, tags, stash, git hooks and
# config; commits left on its branch; and the plans, decisions, `.tientien/`
# and authority files, which no worker may change whatever `--allow` says. The
# main folder is the Lead's and the user's to edit meanwhile, so a change there
# is a `note:`, not a violation; so are a stash, a deleted branch, a new tag and a
# move of a branch checked out elsewhere.
#
# Snapshot format: `head <sha>` then one `<blob sha, missing or unreadable> <path>` per
# modified, staged or untracked file, per file git was told not to look at
# (assume-unchanged, skip-worktree), and per `--protect` that is a plain path,
# also when git ignores it; then the `@` lines of `--worker`.
# Not seen: other files git ignores, edits inside a submodule or a nested repo
# that was already changed at the snapshot, anything outside the repository,
# and a change that was undone before the check. What git cannot read counts as
# touched, or is a `note:` when it could not be read at the snapshot either.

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
WORKER=""
NL='
'
while [ $# -gt 0 ]; do
  case $1 in
    --cwd) CWD=${2:?--cwd needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --allow) ALLOW="$ALLOW${2:?--allow needs a glob}$NL" && shift ;;
    --protect) PROTECT="$PROTECT${2:?--protect needs a glob}$NL" && shift ;;
    --worker) WORKER=1 ;;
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

# The changed files of the folder $1; $2: paths to list in any case. Each git
# answer is taken whole first: in a pipe its failure would read as "no files".
files_of() {
  # --no-renames: a moved file is two entries, its old name one of them
  listed=$(LC_ALL=C git -C "$1" -c core.quotepath=off status --porcelain=v1 --no-renames --untracked-files=all 2>&1) ||
    die "git cannot list the changed files of $1, so nothing is proved: ${listed%%"$NL"*}"
  hidden=$(git -C "$1" -c core.quotepath=off ls-files -v) ||
    die "git cannot list the files of $1, so nothing is proved"
  {
    printf '%s\n' "$listed" | sed -n 's/^.. //p'
    printf '%s\n' "$hidden" | sed -n 's/^[a-zS] //p'
    printf '%s' "$2" | sed '/[][*?]/d'
  } | unquote | awk '!seen[$0]++' |
    while IFS= read -r path; do
      if [ -f "$1/$path" ]; then
        printf '%s %s\n' "$(git -C "$1" hash-object -- "$path" 2>/dev/null || echo unreadable)" "$path"
      else
        printf 'missing %s\n' "$path"
      fi
    done
  # A folder git cannot open is a warning, not a failure.
  case $listed in *"could not open directory"*)
    printf '%s\n' "$listed" | sed -n "s/^warning: could not open directory '\(.*\)': .*/unreadable \1/p" ;;
  esac
}
snapshot() {
  printf 'head %s\n' "$(git -C "$TOP" rev-parse -q --verify HEAD || echo none)"
  files_of "$TOP" "$PROTECT"
}
# What a worker shares with everyone else in this repository.
shared() {
  common=$(git -C "$TOP" rev-parse --path-format=absolute --git-common-dir)
  hooks=$(git -C "$TOP" rev-parse --path-format=absolute --git-path hooks)
  printf '@branch %s\n' "$(git -C "$TOP" symbolic-ref -q HEAD)"
  git -C "$TOP" for-each-ref --format='@ref %(objectname) %(refname)' refs/heads refs/tags refs/replace refs/stash
  for f in "$hooks"/* "$common"/info/* "$common/config.worktree"; do
    case $f in *.sample) continue ;; esac
    [ ! -f "$f" ] || printf '@git %s %s\n' "$(git hash-object --no-filters -- "$f")" "${f#"$common"/}"
  done
  # branch.* is written by git and editors for each new branch; a name harms no one
  printf '@git %s config\n' "$(git -C "$TOP" config --local --list | grep -vE '^(branch\.|user\.(name|email)=)' | git hash-object --stdin)"
  main=$(git -C "$TOP" worktree list --porcelain | sed -n '1s/^worktree //p')
  # Git ignores these two, and they switch the guard and the mode.
  for f in .tientien/profile.local.yaml .tientien/state/mode; do
    [ ! -f "$main/$f" ] || printf '@own %s %s\n' "$(git hash-object --no-filters -- "$main/$f")" "$f"
  done
  [ "$main" != "$TOP" ] && [ -d "$main" ] || return 0
  in_main=$(files_of "$main" "") || exit 2
  [ -z "$in_main" ] || printf '%s\n' "$in_main" | sed 's/^/@main /'
}
# Files no worker may change, whatever its card allows.
kept() {
  echo '@keep .tientien/*'
  sh "$here/tt_check.sh" profile --root "$TOP" 2>/dev/null | awk '
    /^authority\[\]=/ || /^authority=/ { v = $0; sub(/^[^=]*=/, "", v); sub(/\/$/, "", v)
      if (v != "" && v != "[]") { print "@keep " v; print "@keep " v "/*" } }
    /^(plans|decisions)=/ { k = $0; sub(/=.*/, "", k); v = $0; sub(/^[^=]*=/, "", v); sub(/\/$/, "", v); if (v != "") at[k] = v }
    END { print "@keep " (at["plans"] ? at["plans"] : "docs/plans/active") "/*"
      print "@keep " (at["decisions"] ? at["decisions"] : "docs/decisions") "/*" }'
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
  snapshot || exit 2
  if [ -n "$WORKER" ]; then
    shared || exit 2
    kept
  fi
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

now=$(snapshot) || exit 2
new_head=${now%%"$NL"*}
new_head=${new_head#head }
touched=$(
  printf '%s\n' "$now" | awk '
    FNR == 1 || /^@/ { next }
    { if (side == "O") gsub(/\r/, "")
      sha = $1; path = substr($0, length(sha) + 2)
      if (side == "N") n[path] = sha; else o[path] = sha; all[path] = 1 }
    END { for (p in all) if (n[p] != o[p]) print p }' side=N - side=O "$BEFORE"
  if [ "$old_head" = "$new_head" ]; then
    :
  elif [ "$old_head" = none ]; then
    commits=$(git -C "$TOP" -c core.quotepath=off ls-tree -r --full-tree --name-only HEAD) || exit 1
    printf '%s\n' "$commits" | unquote
  else
    # --no-renames: a moved file counts under its old name too (D35)
    commits=$(git -C "$TOP" -c core.quotepath=off diff --no-renames --name-only "$old_head" HEAD) || exit 1
    printf '%s\n' "$commits" | unquote
  fi
) || die "cannot compare with commit $old_head of the snapshot, so nothing is proved"

bad=""
notes=""
# Named in any case: when it was unreadable before too, no change would show.
case $now in *"$NL"'unreadable '*)
  notes=$(printf '%s\n' "$now" | sed -n "s/^unreadable \(.*\)/$ME: note: \1 cannot be read, so a change inside it is not seen/p")$NL ;;
esac
if grep -q '^@' "$BEFORE"; then
  PROTECT=$PROTECT$(sed -n 's/[[:cntrl:]]*$//; s/^@keep //p' "$BEFORE")$NL
  branch=$(sed -n 's/[[:cntrl:]]*$//; s/^@branch //p' "$BEFORE")
  # Commits left on its branch while HEAD stands elsewhere.
  if [ -n "$branch" ] && [ "$old_head" != none ] && tip=$(git -C "$TOP" rev-parse -q --verify "$branch"); then
    left=$(git -C "$TOP" -c core.quotepath=off diff --no-renames --name-only "$old_head" "$tip") ||
      die "cannot compare with commit $old_head of the snapshot, so nothing is proved"
    touched=$touched$NL$(printf '%s\n' "$left" | unquote)
  fi
  # The branches the other folders have checked out are theirs to move.
  elsewhere=$(git -C "$TOP" worktree list --porcelain |
    awk -v here="worktree $TOP" '/^worktree / { ours = ($0 == here) } !ours && sub(/^branch /, "")')
  shared_now=$(shared) || exit 2
  outside=$(printf '%s\n' "$shared_now" | OTHERS=$elsewhere awk -v was="$branch" '
    BEGIN { n = split(ENVIRON["OTHERS"], o, "\n"); for (i = 1; i <= n; i++) theirs[o[i]] = 1 }
    { gsub(/\r/, "") }
    !/^@(ref|git|own|main) / { next }
    { kind = $1; sha = $2; name = substr($0, length(kind) + length(sha) + 3)
      if (side == "N") now[kind " " name] = sha; else old[kind " " name] = sha
      all[kind " " name] = 1 }
    END {
      for (k in all) {
        if (now[k] == old[k]) continue
        kind = k; sub(/ .*/, "", kind); name = substr(k, length(kind) + 2)
        if (kind == "@main") print "note the main folder: " name
        else if (kind == "@own") print "bad " name
        else if (kind == "@git") print "bad the repository\047s git " name
        else if (name == was) continue
        else if (theirs[name] || name == "refs/stash" || now[k] == "") print "note " name
        else if (name ~ /^refs\/tags\// && old[k] == "") print "note " name
        else print "bad " name
      } }' side=N - side=O "$BEFORE" | sort)
  while IFS= read -r line; do
    case $line in
      'bad '*) bad="$bad${line#bad }: changed during the run, outside the worker's files$NL" ;;
      'note '*) notes="$notes$ME: note: ${line#note } changed during the run, by the worker or by someone else$NL" ;;
    esac
  done <<EOF
$outside
EOF
fi

case $touched in *"$NL"*) touched=$(printf '%s\n' "$touched" | sed '/^$/d' | sort -u) ;; esac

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

printf '%s' "$notes"
if [ -n "$bad" ]; then
  while [ -n "$bad" ]; do
    printf '%s: %s\n' "$ME" "${bad%%"$NL"*}"
    bad=${bad#*"$NL"}
  done
  exit 1
fi
printf '%s: ok (%s, %s files touched)\n' "$ME" "$ROLE" "$count"
