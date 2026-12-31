#!/bin/sh
# tt-run: run one tientien-mode role on the other vendor, Codex or Claude, and
# say whether its answer can be used. POSIX sh with git and awk (SPEC R54).
#
# On Codex:
#
#   read-only, run-only   a throwaway worktree holding the change as it is now,
#                         uncommitted work included, removed afterwards; codex
#                         exec -s read-only, or workspace-write for run-only
#   tests-only            -s workspace-write in --cwd, which must be a linked
#   write-own-scope       worktree (git worktree add), never the main one
# On Claude (`--on claude`), never with a shell, since it has no wall around one on
# every system: the reviewer in the same kind of copy, with tools that read files;
# the builder in --cwd, with tools that edit files inside that folder. Both get
# the diff in their prompt. The Lead runs the checks for that builder.
#
# A writer needs --allow, --base (the commit of its card) and --protect (its
# acceptance check, already in the folder), and works alone:
# `.tientien/state/writer` is there while one runs. Its run counts only when it
# says `result: done` and changed something.
#
# The throwaway copy holds no file git ignores, no `.env*` and no link that
# leaves it (SPEC R35). An absolute path still reaches the rest of the disk, and
# git still holds every version of a file that was ever committed. A role that
# may write works in the folder you give: one with such files is refused.
#
# Starts only when the profile's `data_consent` lists the provider (SPEC R35),
# the profile maps the role to it, and, in solo mode, the user asked for it
# (`--user-asked`, SPEC R18). Model and effort come from the profile's `roles`
# (`codex:<model>@<effort>`). A worker cannot start another one.
#
#   sh tt_run.sh <role> <task-card.md> [--on codex|claude] [--cwd DIR]
#       [--skill DIR] [--base REF] [--budget USD (Claude, default 2)]
#       [--allow GLOB]... [--protect GLOB]... [--timeout SECONDS]
#       [--user-asked] [--retry] [--dry-run]
#   sh tt_run.sh receipt [ID]      valid, stale or unchecked (the last run)
#
# Exit codes:
#   0  a usable answer, and tt_guard.sh found nothing wrong
#   1  the role touched what it may not: discard the result
#   2  not started: bad input, or not allowed
#   3  unchecked: no usable answer (empty, cut off), or a
#      part that is not there (blocked, or nothing changed)
#   4  unavailable: not installed, not logged in, out of quota, over the time
#      limit, or the connection lost
# 3 and 4 never block the work: the Lead gives the role to its own host in a
# fresh context and labels it "not cross-vendor checked". After a 4 the vendor
# is left alone for an hour, after a lost connection for 5 minutes, unless --retry.
#
# TT_CODEX and TT_CLAUDE override the commands, TT_PULSE the 5 seconds between two
# looks at the worker's log (tests use a stand-in and a faster pulse).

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
BASE=
ON=codex
BUDGET=2
LIMIT=1800
ASKED=""
RETRY=""
ONLY_LOOK=""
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
    --on) ON=${2:?--on needs codex or claude} && shift ;;
    --budget) BUDGET=${2:?--budget needs an amount} && shift ;;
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
case $ON in codex | claude) ;; *) die "--on is codex or claude, not \`$ON\`" ;; esac
case $BUDGET in '' | *[!0-9.]*) die "--budget needs an amount in USD" ;; esac
PULSE=${TT_PULSE:-5}
case $PULSE in *[!0-9.]* | *.*.* | .) PULSE=0 ;; esac
case $PULSE in *[1-9]*) ;; *) die "TT_PULSE needs a number of seconds" ;; esac
case $LIMIT in '' | *[!0-9]*) die "--timeout needs a number of seconds" ;; esac
while :; do case $LIMIT in 0?*) LIMIT=${LIMIT#0} ;; *) break ;; esac; done # 08 is no octal number
[ -z "${TT_WORKER:-}" ] || die "a worker does not start another agent; report back to the Lead"
slashes "$SKILL"
SKILL=$R

ROOT=$(git -C "${CWD:-.}" rev-parse --show-toplevel 2>/dev/null) || die "not inside a git repository: ${CWD:-.}"
common=$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir) || die "git too old for --path-format"
MAIN=$(git -C "$ROOT" worktree list --porcelain | sed -n '1s/^worktree //p')
gitdir=$(git -C "$ROOT" rev-parse --path-format=absolute --git-dir)
STATE="$MAIN/.tientien/state"

# The change as it is now, as a git tree in R: tracked and new files, without
# ignored ones, `.env*`, our own state and repositories inside this one (NESTED,
# one per line). Uses an index of its own. Anything git cannot read stops us: a
# part left out in silence would be reviewed as "no change".
tree_now() {
  NESTED=$(git -C "$ROOT" -c core.quotepath=off ls-files --others --exclude-standard | sed -n 's/^"\(.*\)"$/\1/; s,/$,,p')
  idx=$(mktemp) || die "cannot make a temporary file"
  # -p: git tells by the time of the index whether an edit in the same second counts.
  cp -p "$(git -C "$ROOT" rev-parse --path-format=absolute --git-path index)" "$idx" 2>/dev/null || rm -f "$idx"
  (
    set -- . ':(exclude,icase).env*' ':(exclude,icase)*/.env*'
    while IFS= read -r inner; do
      [ -z "$inner" ] || set -- "$@" ":(exclude,literal)$inner"
    done <<EOF
$NESTED
EOF
    export GIT_INDEX_FILE="$idx"
    if [ -n "$ONLY_LOOK" ]; then # a host's sandbox may keep .git read-only
      mkdir "$idx.objects"
      export GIT_OBJECT_DIRECTORY="$idx.objects" GIT_ALTERNATE_OBJECT_DIRECTORIES="$common/objects"
    fi
    # Files git was told not to look at are looked at, where they are there.
    git -C "$ROOT" -c core.quotepath=off ls-files -v | sed -n 's/^[a-zS] //p' |
      while IFS= read -r path; do
        [ ! -f "$ROOT/$path" ] || printf '%s\n' "$path"
      done >"$idx.hidden"
    [ ! -s "$idx.hidden" ] || git -C "$ROOT" update-index --no-assume-unchanged --stdin <"$idx.hidden"
    [ ! -s "$idx.hidden" ] || git -C "$ROOT" update-index --no-skip-worktree --stdin <"$idx.hidden"
    git -C "$ROOT" -c core.safecrlf=false add -A -- "$@" &&
      git -C "$ROOT" rm -r -q -f --cached --ignore-unmatch -- ':(icase).env*' ':(icase)*/.env*' .tientien/state &&
      git -C "$ROOT" write-tree >"$idx.tree"
  ) >"$idx.err" 2>&1 || {
    why=$(grep -v '^warning: ' "$idx.err" | sed 1q)
    rm -rf "$idx" "$idx".*
    die "cannot read the change as it is now: ${why:-git gives no reason}"
  }
  R=$(cat "$idx.tree")
  rm -rf "$idx" "$idx".*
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
    ONLY_LOOK=1
    tree_now
    if [ "$was" = "$R" ]; then R=valid; else R=stale; fi
  fi
  id=${receipt##*/}
  grep -q '^result: .*(no change was read)$' "$receipt" && [ "$R" = valid ] && R="unchecked, no change was read"
  printf '%s: %s (%s)\n' "$ME" "$R" "${id%.receipt}"
  [ "$R" = valid ] || exit 1
  exit 0
fi
[ -n "$ROLE" ] && [ -n "$CARD" ] || die "usage: tt_run.sh <role> <task-card.md> [--cwd DIR] [--dry-run]"
[ -f "$CARD" ] || die "no task card $CARD"
[ ! -L "$CARD" ] || die "the task card is a link; give the file itself"
case ${CARD##*[/\\]} in .[eE][nN][vV]*) die "the task card is sent out, so it cannot be a \`.env*\` file" ;; esac
BASE_GIVEN=$BASE
BASE=$(git -C "$ROOT" rev-parse -q --verify "${BASE:-HEAD}^{commit}") || die "no commit to compare with"

role_file="$SKILL/roles/$ROLE.md"
[ -f "$role_file" ] || die "unknown role \`$ROLE\`"
LEVEL=$(awk '{ sub(/\r$/, "") } NR > 1 && $0 == "---" { exit } /^tools:/ { sub(/^tools:[ \t]*/, ""); print; exit }' "$role_file")

case $ON-$ROLE in
  codex-* | claude-reviewer | claude-builder) ;;
  *) die "on claude only the reviewer and the builder run: there is no shell there, so \`$ROLE\` runs on the host" ;;
esac
case $LEVEL in read-only | run-only) WRITES="" ;; *) WRITES=1 ;; esac
if [ "$LEVEL" = write-own-scope ]; then
  case $NL$GUARD_ARGS in
    *"$NL--allow$NL"*) ;;
    *) die "a \`$ROLE\` needs the files of its card: --allow <glob>, once for each" ;;
  esac
  # SPEC R19: the check is there before the writer is.
  there=$(
    IFS=$NL
    want=
    cd "$ROOT" || exit
    # The globs are meant to expand here. An option and its glob take turns.
    # shellcheck disable=SC2086
    set -f && set -- $GUARD_ARGS && set +f
    while [ $# -gt 0 ]; do
      if [ "$1" = --protect ]; then for want in $2; do [ ! -f "$want" ] || echo "$want"; done; fi
      shift 2
    done
  )
  [ -n "$there" ] || die "a \`$ROLE\` needs its acceptance check in the worktree before it starts: --protect <the test file>"
fi
[ -z "$WRITES" ] || [ -n "$BASE_GIVEN" ] || die "a \`$ROLE\` needs the commit of its card: --base <commit>"

# SPEC R35: the runtime's provider must be in the profile's data_consent.
provider=$(awk -v on="$ON" '
  { sub(/\r$/, "") }
  /^[^ \t#]/ { inside = ($0 ~ /^runtimes:/) }
  inside && /^  [A-Za-z0-9_-]+:/ { ours = (index($0, "  " on ":") == 1); next }
  ours && /^    provider:/ { v = $0; sub(/^    provider:[ \t]*/, "", v); sub(/[ \t]+#.*$/, "", v); print v; exit }
' "$SKILL/catalog/bricks.yaml" 2>/dev/null)
provider=${provider:-$ON}
profile=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
case $NL$profile$NL in
  *"$NL""data_consent[]=$provider$NL"*) ;;
  *) die "\`$provider\` is not in the profile's \`data_consent\`, so no diff is sent to it; add \`data_consent: [$provider]\` to .tientien/profile.yaml if you allow it" ;;
esac

rt=$(sh "$here/gen_roles.sh" runtime "$ROLE" "$ON" --root "$ROOT" --skill "$SKILL") || exit 2
[ -n "$rt" ] || die "the profile's \`roles\` does not map \`$ROLE\` to $ON, so it runs on the host"
mode=
[ ! -f "$STATE/mode" ] || read -r mode <"$STATE/mode" || :
mode=${mode%[[:cntrl:]]}
[ -n "$mode" ] || mode=$(printf '%s\n' "$profile" | sed -n 's/^mode=//p')
[ "${mode:-solo}" = team ] || [ -n "$ASKED" ] ||
  die "solo mode: a second model runs only when the user asked for it (SPEC R18); then add --user-asked"
model=${rt%% *}
effort=${rt#* }

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

# What to do instead, the same on every way out that brings no answer.
instead() {
  printf '%s: %s\n' "$ME" "$1"
  printf '%s: go on without it: run `%s` on this host in a fresh context, labelled "not cross-vendor checked"\n' "$ME" "$ROLE"
}
AWAY="$STATE/unavailable-$ON"
if [ "$ON" = codex ]; then PROGRAM=${TT_CODEX:-codex}; else PROGRAM=${TT_CLAUDE:-claude}; fi
if [ -z "$DRY" ]; then
  now=$(date +%s)
  if [ -z "$RETRY" ] && [ -f "$AWAY" ]; then
    read -r since why <"$AWAY" || :
    case $since in '' | *[!0-9]*) since=0 ;; esac
    case $why in "connection lost"*) rest=300 ;; *) rest=3600 ;; esac
    if [ $((now - since)) -lt "$rest" ] && [ "$now" -ge "$since" ]; then
      instead "$ON unavailable ($why; seen $(((now - since) / 60)) min ago, --retry asks again)"
      exit 4
    fi
  fi
  if ! command -v "$PROGRAM" >/dev/null 2>&1; then
    instead "$ON unavailable (not installed)"
    exit 4
  fi
  if [ "$ON" = claude ] && [ -n "$WRITES" ] && ! "$PROGRAM" --help 2>/dev/null </dev/null | grep -q -e '--restricted'; then
    instead "$ON unavailable as a writer (this version has no --restricted, which keeps it in its folder)"
    exit 4
  fi
fi

# The links in the folder $1 that lead out of it, one per line. `find` hands each
# name over whole: one may hold a new line. With $2, they are removed too.
links_out() {
  # shellcheck disable=SC2016
  find "$1" -name .git -prune -o -type l -exec sh -c '
    top=$(cd "$1" && pwd -P) copy=$1 remove=$2 && shift 2
    for link; do
      to=$(readlink "$link")
      case $to in /* | [A-Za-z]:*) at= ;; *) at=$(cd "$(dirname "$link")" && { cd "$to" || cd "$(dirname "$to")"; } 2>/dev/null && pwd -P) ;; esac
      case $at/ in "$top"/*) continue ;; esac
      printf "%s\n" "${link#"$copy"/}"
      [ -n "$remove" ] || continue
      rm -f "$link"
      git -C "$copy" update-index --skip-worktree -- "${link#"$copy"/}" 2>/dev/null
    done' sh "$1" "${2:-}" {} +
}
# What is changed in the writer's folder before it starts must be its own files or
# the check: another change would pass for its work, or stay from a run that was
# thrown away. From the tree, so an edit git was told not to look at counts too.
# Prints the first file that is neither.
not_its_files() {
  git -C "$ROOT" -c core.quotepath=off diff-tree -r --no-renames --name-only "$BASE" "$TREE" |
    sed '/^".*"$/{ s/^"//; s/"$//; s/\\\(["\\]\)/\1/g; }' |
    while IFS= read -r path; do
      printf '%s' "$GUARD_ARGS" | (
        while IFS= read -r glob; do
          case $glob in --allow | --protect) continue ;; esac
          # shellcheck disable=SC2254
          case $path in $glob) exit 0 ;; esac
        done
        exit 1
      ) || { printf '%s\n' "$path" && break; }
    done
}

TEMP=""
WORKDIR=$ROOT
OWN_COPY=""
case $LEVEL in
  read-only | run-only) OWN_COPY=1 ;;
  *)
    if [ -z "$CWD" ] || [ "$ROOT" = "$MAIN" ] || [ "$gitdir" = "$common" ]; then
      die "a $LEVEL role runs in a linked worktree, not the main working tree; create one (git worktree add <dir> -b <branch>) and pass --cwd <dir>"
    fi
    here_too=$(git -C "$ROOT" -c core.quotepath=off ls-files --others --ignored --exclude-standard --directory | sed 1q)
    here_too=${here_too:-$(find "$ROOT" -name .git -prune -o -iname '.env*' -print | sed 1q)}
    [ -z "$here_too" ] || die "the worktree holds \`$here_too\`, which a second provider does not get (SPEC R35); use a fresh one, or remove what a check left there (\`git clean -ndX\` lists it)"
    here_too=$(links_out "$ROOT" | sed 1q)
    [ -z "$here_too" ] || die "the worktree holds \`$here_too\`, a link to outside, which a second provider does not get (SPEC R35)"
    here_too=$(find "$ROOT" -name .git | grep -vxF "$ROOT/.git" | sed 1q)
    [ -z "$here_too" ] || die "the worktree holds \`${here_too%/.git}\`, a repository of its own, whose ignored files a second provider does not get (SPEC R35)"
    [ ! -e "$gitdir/tt-unchecked" ] || die "the last run in $ROOT was stopped or touched what it may not; use a fresh worktree"
    [ "$BASE" = "$(git -C "$ROOT" rev-parse HEAD)" ] || die "$ROOT is not at the base commit $BASE"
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
# What the worker's log says about the connection, in the lines $1 to $2: `lost` (that,
# and nothing else), `mixed` (something else, then that), `other`, or nothing. The
# words are the vendors' own, seen on Codex 0.180.0 and Claude Code 2.1.358 with the
# network cut; when they change, the time limit is left.
connection() {
  LC_ALL=C awk -v on="$ON" -v from="$1" -v to="$2" '
    NR < from { next }
    NR > to { exit }
    { sub(/\r$/, "") }
    /^[ \t]*$/ { next }
    on == "codex" && /^ERROR: Reconnecting\.\.\./ { last = "lost"; next }
    # what Codex adds about the same loss, or about its own side work
    on == "codex" && /^ERROR: .*(disconnected|discovery failed|[Cc]onnect|network)/ { next }
    on == "codex" && /^(warning: Falling back from WebSockets|[0-9][0-9TZ:.-]+ +(ERROR|WARN) )/ { next }
    # Text is escaped in there, so a quote cannot pass for the event. The keys come in any order.
    on == "claude" && /^\{/ && !/"message": *\{/ {
      if (/"type":"system"/ && /"subtype":"api_retry"/ && /"error_status": *null/) { last = "lost"; next }
      if (/"type":"result"/ && /"is_error": *true/) next
    }
    on == "claude" && index($0, "\"model\":\"<synthetic>\"") { next } # its own word for giving up
    { last = "other"; more = 1 }
    END { if (last == "lost" && more) last = "mixed"; if (last != "") print last }
  ' "$TEMP/log" 2>/dev/null
}
# Watches the worker: writes `late` or `lost` and stops it. Silence proves nothing, a
# check may take long, so only the log's own words count. Codex repeats them while the
# network is away, and in a burst of a few seconds when it is back and thinks. So: again
# after 15 seconds or more, with nothing else between and no gap over a minute. A line it
# read in a file comes once. Claude says it once and then waits for minutes: nothing else
# for 2 minutes.
watch_worker() {
  trap 'kill "$nap" 2>/dev/null; exit 0' TERM
  end=$(($(date +%s) + LIMIT))
  seen=0 turn=0 first=0 latest=0 # first, latest: the looks at which the loss was named
  while :; do
    sleep "$PULSE" &
    nap=$!
    wait "$nap"
    turn=$((turn + 1))
    stop=
    [ "$(date +%s)" -lt "$end" ] || stop=late
    lines=$(($(wc -l <"$TEMP/log"))) # whole lines only
    if [ "$lines" -gt "$seen" ]; then
      case $(connection $((seen + 1)) "$lines") in
        lost)
          if [ "$first" -eq 0 ] || { [ "$ON" = codex ] && [ $((turn - latest)) -gt 12 ]; }; then first=$turn; fi
          latest=$turn
          [ "$ON" = claude ] || [ $((turn - first)) -lt 3 ] || stop=${stop:-lost}
          ;;
        mixed) first=$turn latest=$turn ;;
        other) first=0 ;;
      esac
      seen=$lines
    fi
    [ "$ON" != claude ] || [ "$first" -eq 0 ] || [ $((turn - first)) -lt 24 ] || stop=${stop:-lost}
    # It may have ended, or gone on, since the look.
    if [ "$stop" = lost ]; then
      kill -0 "$pid" 2>/dev/null || return 0
      [ $(($(wc -l <"$TEMP/log"))) -eq "$seen" ] || continue
    fi
    [ -z "$stop" ] || break
  done
  trap '' TERM # the launcher wakes up when the worker ends, and would stop us halfway
  : >"$TEMP/$stop"
  stop_worker
}
# A lock is a folder with the file `own` in it. `mkdir` alone does not decide: that of
# uutils coreutils (Ubuntu 26.04) tells two who ask at once that both made it (D57).
# With `set -C` the shell itself creates the file, and only for one of them.
claim() { mkdir "$1" 2>/dev/null && (set -C && : >"$1/own") 2>/dev/null; }
# Renamed first, in one step: nobody can claim a folder that is half removed.
free() {
  if mv "$1" "$1.gone.$$" 2>/dev/null; then rm -rf "$1.gone.$$"; else rm -rf "$1"; fi
}
# One writer at a time, in this repository: of two starts at once, one gets it. `pids` names the launcher and the worker; when both are
# gone, the mark was left by a crash.
MARK="$STATE/writer"
OWN_MARK=""
at_work() {
  if [ ! -s "$MARK/pids" ]; then # just made; after a minute, left by a crash
    [ -z "$(find "$MARK" -prune -mmin +1 2>/dev/null)" ]
    return
  fi
  while read -r p; do
    p=${p%[[:cntrl:]]}
    case $p in '' | *[!0-9]*) return 0 ;; esac
    ! kill -0 "$p" 2>/dev/null || return 0
  done <"$MARK/pids"
  return 1
}
take_mark() {
  mkdir -p "$STATE" || die "cannot write in $STATE"
  if ! claim "$MARK"; then
    # Only one start clears an old mark, and it looks again while it may.
    [ -z "$(find "$MARK.clear" -prune -mmin +1 2>/dev/null)" ] || free "$MARK.clear"
    if ! at_work && claim "$MARK.clear"; then
      at_work || free "$MARK"
      free "$MARK.clear"
    fi
    claim "$MARK" || die "another writer is at work, one at a time; if none is, remove $MARK and $MARK.clear"
  fi
  OWN_MARK=1
  echo "$$" >"$MARK/pids"
}
cleanup() {
  [ -z "$OWN_MARK" ] || free "$MARK"
  [ -z "$watch" ] || kill "$watch" 2>/dev/null
  [ -n "$TEMP" ] || return 0
  [ ! -d "$TEMP/worktree" ] || git -C "$ROOT" worktree remove --force "$TEMP/worktree" >/dev/null 2>&1
  rm -rf "$TEMP"
}
trap cleanup EXIT
trap 'exit 143' INT TERM HUP
TEMP=$(mktemp -d "${TMPDIR:-/tmp}/tt-run-XXXXXX") || die "cannot make a temporary folder"
[ -z "$OWN_COPY" ] || WORKDIR="$TEMP/worktree"
[ -z "$WRITES" ] || [ -n "$DRY" ] || take_mark

if [ "$ON" = codex ]; then
  sandbox=workspace-write
  [ "$LEVEL" = read-only ] && sandbox=read-only
  set -- "$PROGRAM" exec -s "$sandbox" -C "$(native "$WORKDIR")"
  [ "$model" = - ] || set -- "$@" -m "$model"
  [ "$effort" = - ] || set -- "$@" -c "model_reasoning_effort=\"$effort\""
  # Not from the user's own settings: a wider sandbox or the network.
  [ "$sandbox" = read-only ] || set -- "$@" -c sandbox_workspace_write.network_access=false -c "sandbox_workspace_write.writable_roots=[]"
  set -- "$@" -c features.multi_agent=false -o "$(native "$TEMP/answer")" -
else
  # Safe mode: no project settings, hooks, plugins, skills or connected tools.
  # Restricted: file tools stay in the folder, git and tool settings are refused.
  tools="Read,Grep,Glob"
  [ -z "$WRITES" ] || tools="$tools,Edit,Write"
  set -- "$PROGRAM" -p --safe-mode --strict-mcp-config --tools "$tools" \
    --no-session-persistence --output-format stream-json --verbose --max-budget-usd "$BUDGET"
  [ -z "$WRITES" ] || set -- "$@" --restricted --permission-mode acceptEdits
  [ "$model" = - ] || set -- "$@" --model "$model"
  case $effort in - | none | minimal) ;; *) set -- "$@" --effort "$effort" ;; esac
fi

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
NOTHING=""
if [ -n "$WRITES" ]; then
  foreign=$(not_its_files)
  [ -z "$foreign" ] || die "\`$foreign\` is changed in $ROOT and is neither --allow nor --protect; use a fresh worktree"
fi
if [ -z "$WRITES" ] && [ "$TREE" = "$(git -C "$ROOT" rev-parse "$BASE^{tree}")" ]; then
  NOTHING=" (no change was read)"
  printf '%s: note: nothing changed since %s; for committed work pass --base\n' "$ME" "$BASE"
fi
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
  links_out "$WORKDIR" remove | sed 's/^/- /; s/$/ (a link to outside)/' >"$TEMP/links"
  [ ! -s "$TEMP/links" ] || left_out="$(cat "$TEMP/links")$NL"
  while IFS= read -r inner; do
    [ -z "$inner" ] || left_out="$left_out- $inner (a repository of its own)$NL"
  done <<EOF
$NESTED
$(git -C "$ROOT" -c core.quotepath=off ls-tree -r "$TREE" | sed -n 's/^160000 [^	]*	//p')
EOF
  [ ! -s "$TEMP/env" ] || left_out="$left_out- the \`.env*\` files$NL"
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
  printf "\nThe change is what these show here; the first leaves out the \`.env*\` files, which you do not read, not in the history either:\n"
  printf "git diff %s -- . ':(exclude,icase).env*' ':(exclude,icase)*/.env*'\ngit status --short\n" "$BASE"
  [ -z "$left_out" ] || printf '\nNot in this copy:\n%s\n' "$left_out"
  printf '\n## Task card\n\n'
  cat "$CARD"
  if [ "$ON" = claude ]; then
    [ -z "$WRITES" ] || printf '\nYou have no shell: edit the files with your tools. The base commit is checked, it is %s. The Lead runs the done command; do not claim that a check passed.\n' "$BASE"
    printf '\n## The change\n\nYou have no shell. This is that `git diff`; new files are in it.\n\n'
    git -C "$ROOT" diff --no-ext-diff --no-color "$BASE" "$TREE" -- . ':(exclude,icase).env*' ':(exclude,icase)*/.env*' || exit 2
  fi
} >"$TEMP/prompt" || exit 2

# Kept in a variable: a role that may write can reach temporary files.
old_ifs=$IFS
IFS=$NL
# shellcheck disable=SC2086
ANSWERED=""
before=$(set -f && sh "$here/tt_guard.sh" --cwd "$WORKDIR" --worker $SNAP_ARGS snapshot) || exit 2
IFS=$old_ifs

id="$(date +%Y%m%d-%H%M%S)-$$-$ROLE"
# Writes the receipt; $1 is usable or unchecked, $2 why.
receipt() {
  mkdir -p "$STATE/runs" 2>/dev/null || return 1
  if [ "$ON" = codex ]; then
    used=$(sed -n 's/^model: *//p' "$TEMP/log" 2>/dev/null | sed 1q)
  else # a small model does side work; the other one answered
    used=$(tr '{,' '\n\n' <"$TEMP/result" 2>/dev/null | sed -n 's/^"\(claude-[^"]*\)":$/\1/p' | awk '!/haiku/ { print; done = 1; exit } { last = $0 } END { if (!done) print last }')
  fi
  used=${used%[[:cntrl:]]}
  [ -n "$used" ] || { [ "$model" = - ] && used="not reported" || used="$model (asked for)"; }
  printf 'role: %s\nvendor: %s\nmodel: %s\nbase: %s\ntree: %s\nstatus: %s\nresult: %s\n' \
    "$ROLE" "$ON" "$used" "$BASE" "$TREE" "$1" "$2" >"$STATE/runs/$id.receipt"
}
stopped() {
  trap '' INT TERM HUP
  stop_worker
  receipt unchecked "stopped"
  instead "stopped, and the worker with it; its result is unchecked"
  exit 143
}
trap stopped INT TERM HUP

# Until the guard has compared: a stop from here on leaves the folder unchecked.
[ -z "$WRITES" ] || : >"$gitdir/tt-unchecked" || die "cannot write in $gitdir"
(cd "$WORKDIR" && TT_WORKER=1 exec "$@") <"$TEMP/prompt" >"$TEMP/log" 2>&1 &
pid=$!
[ -z "$OWN_MARK" ] || echo "$pid" >>"$MARK/pids"
(watch_worker) </dev/null >/dev/null 2>&1 &
watch=$!
wait "$pid"
status=$?
kill "$watch" 2>/dev/null
wait "$watch" 2>/dev/null
watch=""
pid=""

printf '%s\n' "$before" >"$TEMP/before"
IFS=$NL
set -f # the globs are for the guard, not for this shell
# shellcheck disable=SC2086
sh "$here/tt_guard.sh" --cwd "$WORKDIR" --skill "$SKILL" check "$ROLE" "$TEMP/before" $GUARD_ARGS
guard=$?
set +f
IFS=$old_ifs

# Claude writes one JSON event a line; the last one of the type "result" ends the run.
[ "$ON" = codex ] || grep -E '^\{(.*[{,])?"type":"result".*\}[[:cntrl:]]*$' "$TEMP/log" 2>/dev/null | grep -v '"message": *{' | tail -n 1 >"$TEMP/result"
[ "$ON" = codex ] || awk '
  { text = text $0 "\n" }
  END {
    if (!(i = index(text, "\"result\":\""))) exit
    for (i += 10; i <= length(text); i++) {
      c = substr(text, i, 1)
      if (c == "\"") { printf "%s", out; exit }
      if (c == "\\") {
        c = substr(text, ++i, 1)
        if (c == "n") c = "\n"; else if (c == "t") c = "\t"; else if (c == "r") c = ""
        else if (c == "u") { c = "\\u" substr(text, i + 1, 4); i += 4 }
      }
      out = out c
    }
  }' "$TEMP/result" >"$TEMP/answer"

# The last line that is not empty, without Markdown around it.
ending=$(sed 's/[[:cntrl:]]//g; s/[*`]//g; s/^[ 	]*//; s/[ 	.]*$//; /^$/d' "$TEMP/answer" 2>/dev/null | tail -n 1 | tr '[:upper:]' '[:lower:]')
case $ROLE in
  reviewer | skeptic) printf '%s\n' "$ending" | grep -qE '^findings: [0-9]+$' || ending= ;;
  *) printf '%s\n' "$ending" | grep -qE '^result: (done|blocked)$' || ending= ;;
esac
# Unescaped, so it is the program's word and not a quote in the answer.
[ "$ON" = codex ] || { grep -qE '"is_error": *false' "$TEMP/result" && ! grep -qE '"is_error": *true' "$TEMP/result"; } || ending=
if [ -s "$TEMP/answer" ]; then
  cat "$TEMP/answer"
  echo
fi
if [ -n "$WRITES" ]; then # the receipt is for what the writer made
  [ "$guard" -ne 0 ] || rm -f "$gitdir/tt-unchecked"
  was=$TREE
  TREE=$(tree_now 2>/dev/null && printf '%s' "$R") || TREE= # it may have broken its folder
fi
if [ "$guard" -eq 1 ]; then
  receipt unchecked "touched what it may not"
  exit 1
fi
if [ -f "$TEMP/late" ]; then
  why="over the time limit of $LIMIT s"
elif [ -f "$TEMP/lost" ]; then
  why="connection lost"
elif [ "$status" -ne 0 ]; then
  why="$ON ended with $status"
elif [ "$guard" -ne 0 ]; then
  why="the guard could not compare"
elif [ -z "$ending" ]; then
  why="no usable answer"
elif [ "$ending" = "result: blocked" ]; then
  why="the worker says it is blocked"
  ANSWERED=1
elif [ -n "$WRITES" ] && [ -z "$TREE" ]; then
  why="what it left cannot be read"
elif [ -n "$WRITES" ] && [ "$TREE" = "$was" ]; then
  why="it says done and changed nothing"
  ANSWERED=1
else
  ending=$ending$NOTHING
  if ! receipt usable "$ending"; then # SPEC R19: no run counts without one
    instead "unchecked: no receipt could be written in $STATE/runs"
    exit 3
  fi
  rm -f "$AWAY"
  printf '%s: ok (%s, receipt %s)\n' "$ME" "$ending" "$id"
  [ -n "$OWN_COPY" ] || printf '%s: next: read the diff in %s, commit it there, then merge its branch\n' "$ME" "$WORKDIR"
  exit 0
fi
gone=
if [ -f "$TEMP/late" ]; then
  gone="no answer within $LIMIT s"
elif [ -f "$TEMP/lost" ]; then
  gone="connection lost"
elif [ "$guard" -eq 0 ] && [ -z "$ANSWERED" ]; then
  # What the program said last, not the code it read: whole phrases only.
  # A quote or `=` before the phrase means code.
  { tail -n 20 "$TEMP/log" && echo && cat "$TEMP/answer"; } 2>/dev/null | sed 's/["`=].*//' >"$TEMP/end"
  if grep -qiE "(hit|reached|exceeded) (your|the) ([a-z0-9-]+ )?(usage |rate |session |weekly |current )?(limit|quota)|usage limit (reached|exceeded)|rate limit (reached|exceeded)|insufficient_quota|429 too many requests|out of credits|credit balance is too low|(no|without an?) active subscription|subscription (has )?(expired|ended)" "$TEMP/end"; then
    gone="usage limit or no subscription"
  elif grep -qiE "not logged in|please (log|sign) in|run .?(codex|claude)( auth)? login|401 unauthorized|invalid api key|(token|session|login) (has )?expired" "$TEMP/end"; then
    gone="not logged in"
  else # it gave up by itself, and the loss is the last thing it said
    case $(connection 1 999999999) in lost | mixed) gone="connection lost" ;; esac
  fi
fi
receipt unchecked "${gone:-$why}"
if [ -n "$gone" ]; then
  mkdir -p "$STATE" && printf '%s %s\n' "$(date +%s)" "$gone" >"$AWAY"
  instead "$ON unavailable ($gone)"
  [ -z "$WRITES" ] || [ "$guard" -ne 0 ] || printf '%s: its unfinished files stay in %s, unchecked; a later run may go on from them\n' "$ME" "$WORKDIR"
  exit 4
fi
[ "$status" -eq 0 ] || tail -n 5 "$TEMP/log" >&2
instead "unchecked: $why"
[ -z "$WRITES" ] || printf '%s: what it left in %s is not to be merged\n' "$ME" "$WORKDIR"
exit 3
