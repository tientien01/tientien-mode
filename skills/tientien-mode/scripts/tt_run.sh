#!/bin/sh
# tt-run: run one tientien-mode role on Codex, outside the Lead's own host, and
# say whether its answer can be used. POSIX sh with git and awk (SPEC R54).
#
#   read-only, run-only   a throwaway worktree holding the change as it is now,
#                         uncommitted work included, removed afterwards; codex
#                         exec -s read-only, or workspace-write for run-only
#   tests-only            -s workspace-write in --cwd, which must be a linked
#   write-own-scope       worktree (git worktree add), never the main one
#
# The throwaway copy holds no file git ignores, no `.env*` and no link that
# leaves it (SPEC R35). An absolute path still reaches the rest of the disk.
#
# Starts only when the profile's `data_consent` lists the provider (SPEC R35),
# the profile maps the role to it, and, in solo mode, the user asked for it
# (`--user-asked`, SPEC R18). Model and effort come from the profile's `roles`
# (`codex:<model>@<effort>`). A worker cannot start another one.
#
#   sh tt_run.sh <role> <task-card.md> [--cwd DIR] [--skill DIR] [--base REF]
#       [--allow GLOB]... [--protect GLOB]... [--timeout SECONDS]
#       [--user-asked] [--retry] [--dry-run]
#   sh tt_run.sh receipt [ID]      valid, stale or unchecked (the last run)
#
# Exit codes:
#   0  a usable answer, and tt_guard.sh found nothing wrong
#   1  the role touched what it may not: discard the result
#   2  not started: bad input, or not allowed
#   3  unchecked: no usable answer (empty, cut off, over the time limit)
#   4  unavailable: not installed, not logged in, or out of quota
# 3 and 4 never block the work: the Lead gives the role to its own host in a
# fresh context and labels it "not cross-vendor checked". After a 4 the vendor
# is left alone for an hour, unless --retry.
#
# TT_CODEX overrides the codex command (tests use a stand-in).

ME=tt-run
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
SKILL="$here/.."
CWD=""
ROLE=""
CARD=""
DRY=""
GUARD_ARGS=""
SNAP_ARGS=""
BASE=HEAD
LIMIT=1800
ASKED=""
RETRY=""
NL='
'
while [ $# -gt 0 ]; do
  case $1 in
    --cwd) CWD=${2:?--cwd needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --allow) GUARD_ARGS="$GUARD_ARGS$1$NL${2:?$1 needs a glob}$NL" && shift ;;
    --protect)
      GUARD_ARGS="$GUARD_ARGS$1$NL${2:?$1 needs a glob}$NL"
      SNAP_ARGS="$SNAP_ARGS$1$NL$2$NL"
      shift
      ;;
    --base) BASE=${2:?--base needs a commit} && shift ;;
    --timeout) LIMIT=${2:?--timeout needs seconds} && shift ;;
    --user-asked) ASKED=1 ;;
    --retry) RETRY=1 ;;
    --dry-run) DRY=1 ;;
    -*) die "unknown option \`$1\`" ;;
    *)
      if [ -z "$ROLE" ]; then
        ROLE=$1
      elif [ -z "$CARD" ]; then
        CARD=$1
      else
        die "unknown argument \`$1\`"
      fi
      ;;
  esac
  shift
done
case $LIMIT in '' | *[!0-9]*) die "--timeout needs a number of seconds" ;; esac
[ -z "${TT_WORKER:-}" ] || die "a worker does not start another agent; report back to the Lead"
slashes "$SKILL"
SKILL=$R

ROOT=$(git -C "${CWD:-.}" rev-parse --show-toplevel 2>/dev/null) || die "not inside a git repository: ${CWD:-.}"
common=$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir) || die "git too old for --path-format"
MAIN=$(git -C "$ROOT" worktree list --porcelain | sed -n '1s/^worktree //p')
gitdir=$(git -C "$ROOT" rev-parse --path-format=absolute --git-dir)
STATE="$MAIN/.tientien/state"

# The change as it is now, as a git tree in R: tracked and new files, without
# ignored ones, `.env*` and our own state. Uses an index of its own.
tree_now() {
  idx=$(mktemp) || die "cannot make a temporary file"
  cp "$(git -C "$ROOT" rev-parse --path-format=absolute --git-path index)" "$idx" 2>/dev/null || rm -f "$idx"
  GIT_INDEX_FILE=$idx git -C "$ROOT" -c core.safecrlf=false -c advice.addEmbeddedRepo=false add -A -- . \
    ':(exclude,icase).env*' ':(exclude,icase)*/.env*' ':(exclude).tientien/state' >/dev/null 2>&1 || :
  GIT_INDEX_FILE=$idx git -C "$ROOT" rm -r -q -f --cached --ignore-unmatch -- \
    ':(icase).env*' ':(icase)*/.env*' .tientien/state >/dev/null 2>&1 || :
  R=$(GIT_INDEX_FILE=$idx git -C "$ROOT" write-tree 2>/dev/null)
  rm -f "$idx" "$idx.lock"
  [ -n "$R" ] || die "cannot read the change as it is now (an unfinished merge?)"
}

# A line `key: value` of the receipt $1, in R.
field() { R=$(sed -n "s/^$2: //p" "$1" | sed 1q); }

if [ "$ROLE" = receipt ]; then
  if [ -n "$CARD" ]; then
    receipt="$STATE/runs/$CARD.receipt"
  else
    receipt=
    for f in "$STATE"/runs/*.receipt; do [ ! -f "$f" ] || receipt=$f; done
  fi
  [ -f "$receipt" ] || die "no receipt ${CARD:-of any run}"
  field "$receipt" status
  if [ "$R" = usable ]; then
    field "$receipt" tree
    was=$R
    tree_now
    if [ "$was" = "$R" ]; then R=valid; else R=stale; fi
  fi
  id=${receipt##*/}
  printf '%s: %s (%s)\n' "$ME" "$R" "${id%.receipt}"
  [ "$R" = valid ] || exit 1
  exit 0
fi
[ -n "$ROLE" ] && [ -n "$CARD" ] || die "usage: tt_run.sh <role> <task-card.md> [--cwd DIR] [--dry-run]"
[ -f "$CARD" ] || die "no task card $CARD"
BASE=$(git -C "$ROOT" rev-parse -q --verify "$BASE^{commit}") || die "no commit to compare with"

role_file="$SKILL/roles/$ROLE.md"
[ -f "$role_file" ] || die "unknown role \`$ROLE\`"
LEVEL=$(awk '{ sub(/\r$/, "") } NR > 1 && $0 == "---" { exit } /^tools:/ { sub(/^tools:[ \t]*/, ""); print; exit }' "$role_file")

# SPEC R35: the codex runtime's provider must be in the profile's data_consent.
provider=$(awk '
  { sub(/\r$/, "") }
  /^[^ \t#]/ { inside = ($0 ~ /^runtimes:/) }
  inside && /^  codex:/ { codex = 1; next }
  inside && /^  [A-Za-z0-9_-]+:/ { codex = 0 }
  codex && /^    provider:/ { v = $0; sub(/^    provider:[ \t]*/, "", v); sub(/[ \t]+#.*$/, "", v); print v; exit }
' "$SKILL/catalog/bricks.yaml" 2>/dev/null)
provider=${provider:-codex}
profile=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
case $NL$profile$NL in
  *"$NL""data_consent[]=$provider$NL"*) ;;
  *) die "\`$provider\` is not in the profile's \`data_consent\`, so no diff is sent to it; add \`data_consent: [$provider]\` to .tientien/profile.yaml if you allow it" ;;
esac

rt=$(sh "$here/gen_roles.sh" runtime "$ROLE" codex --root "$ROOT" --skill "$SKILL") || exit 2
if [ -z "$rt" ]; then
  other=$(sh "$here/gen_roles.sh" runtime "$ROLE" claude --root "$ROOT" --skill "$SKILL") || exit 2
  [ -z "$other" ] || die "the profile's \`roles\` does not map \`$ROLE\` to codex, so it runs on the host"
fi
mode=
[ ! -f "$STATE/mode" ] || read -r mode <"$STATE/mode" || :
mode=${mode%[[:cntrl:]]}
[ -n "$mode" ] || mode=$(printf '%s\n' "$profile" | sed -n 's/^mode=//p')
[ "${mode:-solo}" = team ] || [ -n "$ASKED" ] ||
  die "solo mode: a second model runs only when the user asked for it (SPEC R18); then add --user-asked"
model=${rt%% *}
effort=${rt#* }
[ -n "$rt" ] || model=- effort=-

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

# What to do instead, the same on every way out that brings no answer.
instead() {
  printf '%s: %s\n' "$ME" "$1"
  printf '%s: go on without it: run `%s` on this host in a fresh context, labelled "not cross-vendor checked"\n' "$ME" "$ROLE"
}
AWAY="$STATE/unavailable-codex"
CODEX=${TT_CODEX:-codex}
if [ -z "$DRY" ]; then
  now=$(date +%s)
  if [ -z "$RETRY" ] && [ -f "$AWAY" ]; then
    read -r since why <"$AWAY" || :
    case $since in '' | *[!0-9]*) since=0 ;; esac
    if [ $((now - since)) -lt 3600 ] && [ "$now" -ge "$since" ]; then
      instead "codex unavailable ($why; seen $(((now - since) / 60)) min ago, --retry asks again)"
      exit 4
    fi
  fi
  if ! command -v "$CODEX" >/dev/null 2>&1; then
    instead "codex unavailable (not installed)"
    exit 4
  fi
fi

TEMP=""
WORKDIR=$ROOT
OWN_COPY=""
case $LEVEL in
  read-only | run-only) OWN_COPY=1 ;;
  *)
    if [ -z "$CWD" ] || [ "$ROOT" = "$MAIN" ] || [ "$gitdir" = "$common" ]; then
      die "a $LEVEL role runs in a linked worktree, not the main working tree; create one (git worktree add <dir> -b <branch>) and pass --cwd <dir>"
    fi
    ;;
esac
pid=""
watch=""
# The processes under $1, itself included.
family() {
  { ps -A -o pid= -o ppid= 2>/dev/null || ps | sed '1d; s/^[^0-9]*//'; } |
    awk -v root="$1" '{ up[$1] = $2 }
      END { in_it[root] = 1
        do { more = 0; for (p in up) if (!(p in in_it) && (up[p] in in_it)) { in_it[p] = 1; more = 1 } } while (more)
        for (p in in_it) print p }'
}
# Stops the worker and all it started. On Windows a program started from sh has
# children only Windows knows, so taskkill goes first there.
stop_worker() {
  [ -n "$pid" ] || return 0
  all=$(family "$pid")
  for p in $all; do
    [ ! -r "/proc/$p/winpid" ] || MSYS_NO_PATHCONV=1 taskkill /F /T /PID "$(cat "/proc/$p/winpid")" >/dev/null 2>&1
  done
  # shellcheck disable=SC2086
  kill -TERM $all 2>/dev/null
  sleep 1
  # shellcheck disable=SC2086
  kill -KILL $all 2>/dev/null
  return 0
}
cleanup() {
  [ -z "$watch" ] || kill "$watch" 2>/dev/null
  [ -n "$TEMP" ] || return 0
  [ ! -d "$TEMP/worktree" ] || git -C "$ROOT" worktree remove --force "$TEMP/worktree" >/dev/null 2>&1
  rm -rf "$TEMP"
  [ -z "$OWN_COPY" ] || git -C "$ROOT" worktree prune >/dev/null 2>&1
}
trap cleanup EXIT
TEMP=$(mktemp -d "${TMPDIR:-/tmp}/tt-run-XXXXXX") || die "cannot make a temporary folder"
[ -z "$OWN_COPY" ] || WORKDIR="$TEMP/worktree"

sandbox=workspace-write
[ "$LEVEL" = read-only ] && sandbox=read-only
set -- "$CODEX" exec -s "$sandbox" -C "$(native "$WORKDIR")"
[ "$model" = - ] || set -- "$@" -m "$model"
[ "$effort" = - ] || set -- "$@" -c "model_reasoning_effort=\"$effort\""
set -- "$@" -c features.multi_agent=false -o "$(native "$TEMP/answer")" -

if [ -n "$DRY" ]; then
  json() { printf '"%s"' "$(printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g')"; }
  out="{\"level\": $(json "$LEVEL"), \"cmd\": ["
  sep=""
  for arg in "$@"; do
    out="$out$sep$(json "$arg")"
    sep=", "
  done
  printf '%s]}\n' "$out"
  exit 0
fi

tree_now
TREE=$R
left_out=""
if [ -n "$OWN_COPY" ]; then
  # The copy is written from the tree the receipt names, so the two cannot differ.
  copy() { git -C "$WORKDIR" "$@" >/dev/null 2>"$TEMP/err" || die "cannot copy the change: $(sed 1q "$TEMP/err")"; }
  git -C "$ROOT" -c core.hooksPath=/dev/null worktree add --detach --no-checkout "$WORKDIR" HEAD >/dev/null 2>"$TEMP/err" ||
    die "cannot add a worktree at $WORKDIR: $(sed 1q "$TEMP/err")"
  copy read-tree "$TREE"
  copy checkout-index -a -f
  copy read-tree HEAD
  # Out of the copy on purpose: git must not show them as deleted.
  git -C "$WORKDIR" ls-files -z -- ':(icase).env*' ':(icase)*/.env*' >"$TEMP/env"
  [ ! -s "$TEMP/env" ] || copy update-index -z --skip-worktree --stdin <"$TEMP/env"
  # Links that leave the copy.
  top=$(cd "$WORKDIR" && pwd -P)
  find "$WORKDIR" -type l >"$TEMP/links"
  while IFS= read -r link; do
    to=$(readlink "$link")
    case $to in /* | [A-Za-z]:*) at= ;; *) at=$(cd "$(dirname "$link")" && cd "$(dirname "$to")" 2>/dev/null && pwd -P) ;; esac
    case $at/ in "$top"/*) continue ;; esac
    rm -f "$link"
    git -C "$WORKDIR" update-index --skip-worktree -- "${link#"$WORKDIR"/}" 2>/dev/null
    left_out="$left_out- ${link#"$WORKDIR"/} (a link to outside)$NL"
  done <"$TEMP/links"
  nested=$(git -C "$ROOT" -c core.quotepath=off diff-tree -r --no-renames HEAD "$TREE" | awk -F '\t' '$1 ~ /^:[0-7]+ 160000 / { print "- " $2 " (a repository of its own)" }')
  left_out="$left_out$nested"
  [ -z "$left_out" ] || printf '%s: not in the copy:\n%s\n' "$ME" "$left_out"
fi

# The prompt: role text (relative paths hold in every worktree of the main
# one; a plugin install outside it gets the worker rules copied in) + card.
{
  sh "$here/gen_roles.sh" role-text "$ROLE" --root "$MAIN" --skill "$SKILL" || exit 2
  printf '\nStart no other agent and no other model.\n'
  case $ROLE in
    reviewer | skeptic) printf '\nThe last line of your answer is `findings: <number>`, 0 when there are none.\n' ;;
    *) printf '\nThe last line of your answer is `result: done` or `result: blocked`.\n' ;;
  esac
  printf 'Without that line the answer is thrown away.\n'
  printf '\nThe change is what `git diff %s` and `git status --short` show here.\n' "$BASE"
  [ -z "$left_out" ] || printf '\nNot in this copy:\n%s\n' "$left_out"
  printf '\n## Task card\n\n'
  cat "$CARD"
} >"$TEMP/prompt" || exit 2

# Kept in a variable: a role that may write can reach temporary files.
old_ifs=$IFS
IFS=$NL
# shellcheck disable=SC2086
before=$(sh "$here/tt_guard.sh" --cwd "$WORKDIR" --worker $SNAP_ARGS snapshot) || exit 2
IFS=$old_ifs

id="$(date +%Y%m%d-%H%M%S)-$$-$ROLE"
# Writes the receipt; $1 is usable or unchecked, $2 why.
receipt() {
  mkdir -p "$STATE/runs" || return 0
  used=$(sed -n 's/^model: *//p' "$TEMP/log" 2>/dev/null | sed 1q)
  used=${used%[[:cntrl:]]}
  [ -n "$used" ] || { [ "$model" = - ] && used="not reported" || used="$model (asked for)"; }
  printf 'role: %s\nvendor: codex\nmodel: %s\nbase: %s\ntree: %s\nstatus: %s\nresult: %s\n' \
    "$ROLE" "$used" "$BASE" "$TREE" "$1" "$2" >"$STATE/runs/$id.receipt"
}
stopped() {
  trap '' INT TERM HUP
  stop_worker
  receipt unchecked "stopped"
  instead "stopped, and the worker with it; its result is unchecked"
  exit 143
}
trap stopped INT TERM HUP

TT_WORKER=1 "$@" <"$TEMP/prompt" >"$TEMP/log" 2>&1 &
pid=$!
(
  trap 'kill "$nap" 2>/dev/null; exit 0' TERM
  sleep "$LIMIT" &
  nap=$!
  wait "$nap"
  : >"$TEMP/late"
  stop_worker
) </dev/null >/dev/null 2>&1 &
watch=$!
wait "$pid"
status=$?
kill "$watch" 2>/dev/null
wait "$watch" 2>/dev/null
watch=""
pid=""

printf '%s\n' "$before" >"$TEMP/before"
IFS=$NL
# shellcheck disable=SC2086
sh "$here/tt_guard.sh" --cwd "$WORKDIR" --skill "$SKILL" check "$ROLE" "$TEMP/before" $GUARD_ARGS
guard=$?
IFS=$old_ifs

# The last line that is not empty, without Markdown around it.
ending=$(sed 's/[[:cntrl:]]//g; s/[*`]//g; s/^[ 	]*//; s/[ 	.]*$//; /^$/d' "$TEMP/answer" 2>/dev/null | tail -n 1)
case $ROLE in
  reviewer | skeptic) case $ending in 'findings: '[0-9]*) ;; *) ending= ;; esac ;;
  *) case $ending in 'result: done' | 'result: blocked') ;; *) ending= ;; esac ;;
esac
if [ -s "$TEMP/answer" ]; then
  cat "$TEMP/answer"
  echo
fi
if [ "$guard" -eq 1 ]; then
  receipt unchecked "touched what it may not"
  exit 1
fi
if [ -f "$TEMP/late" ]; then
  why="over the time limit of $LIMIT s"
elif [ "$status" -ne 0 ]; then
  why="codex ended with $status"
elif [ "$guard" -ne 0 ]; then
  why="the guard could not compare"
elif [ -z "$ending" ]; then
  why="no usable answer"
else
  receipt usable "$ending"
  rm -f "$AWAY"
  printf '%s: ok (%s, receipt %s)\n' "$ME" "$ending" "$id"
  [ -n "$OWN_COPY" ] || printf '%s: next: read the diff in %s, commit it there, then merge its branch\n' "$ME" "$WORKDIR"
  exit 0
fi
receipt unchecked "$why"
if [ "$status" -ne 0 ] && [ ! -f "$TEMP/late" ]; then
  gone=
  tail -n 20 "$TEMP/log" >"$TEMP/end" # what the program said last, not the code it read
  if grep -qiE 'usage limit|rate limit|too many requests|quota|out of credits|insufficient credit|hit your .*limit|subscription' "$TEMP/end"; then
    gone="usage limit or no subscription"
  elif grep -qiE 'not logged in|log ?in again|codex login|unauthorized|authentication|invalid api key' "$TEMP/end"; then
    gone="not logged in"
  fi
  if [ -n "$gone" ]; then
    mkdir -p "$STATE" && printf '%s %s\n' "$(date +%s)" "$gone" >"$AWAY"
    instead "codex unavailable ($gone)"
    exit 4
  fi
  tail -n 5 "$TEMP/log" >&2
fi
instead "unchecked: $why"
exit 3
