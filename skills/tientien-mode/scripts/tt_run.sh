#!/bin/sh
# tt-run: run one tientien-mode role on Codex with a sandbox fit for its level.
# POSIX sh with git (SPEC R54). Codex agent files cannot set a sandbox, so:
#
#   read-only        codex exec -s read-only, in the repo root
#   run-only         a throwaway detached worktree at HEAD with the
#                    uncommitted work copied in (SPEC R19), -s workspace-write,
#                    removed afterwards (commands run, writes are discarded)
#   tests-only       -s workspace-write in --cwd, which must be a linked
#   write-own-scope  worktree (git worktree add), never the main working tree
#
# Runs only when the profile's `data_consent` lists the codex runtime's
# provider (SPEC R35). Model and effort come from the profile's `roles`
# (`codex:<model>@<effort>`). After the run, tt_guard.sh checks what the
# role touched; exit 1 on a violation, 2 with one line on bad input.
#
#   sh tt_run.sh <role> <task-card.md> [--cwd DIR] [--skill DIR]
#       [--allow GLOB]... [--protect GLOB]... [--dry-run]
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
NL='
'
while [ $# -gt 0 ]; do
  case $1 in
    --cwd) CWD=${2:?--cwd needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --allow | --protect) GUARD_ARGS="$GUARD_ARGS$1$NL${2:?$1 needs a glob}$NL" && shift ;;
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
[ -n "$ROLE" ] && [ -n "$CARD" ] || die "usage: tt_run.sh <role> <task-card.md> [--cwd DIR] [--dry-run]"
[ -f "$CARD" ] || die "no task card $CARD"
slashes "$SKILL"
SKILL=$R

ROOT=$(git -C "${CWD:-.}" rev-parse --show-toplevel 2>/dev/null) || die "not inside a git repository: ${CWD:-.}"
common=$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir) || die "git too old for --path-format"
MAIN=$(git -C "$(dirname "$common")" rev-parse --show-toplevel)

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
model=${rt%% *}
effort=${rt#* }
[ -n "$rt" ] || model=- effort=-

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

TEMP=""
WORKDIR=$ROOT
case $LEVEL in
  run-only)
    TEMP=$(mktemp -d "${TMPDIR:-/tmp}/tt-run-XXXXXX") || die "cannot make a temporary folder"
    WORKDIR="$TEMP/worktree"
    ;;
  read-only) ;;
  *)
    if [ -z "$CWD" ] || [ "$ROOT" = "$MAIN" ]; then
      die "a $LEVEL role runs in a linked worktree, not the main working tree; create one (git worktree add <dir> -b <branch>) and pass --cwd <dir>"
    fi
    ;;
esac
cleanup() {
  [ -n "$TEMP" ] || return 0
  [ -d "$WORKDIR" ] && git -C "$ROOT" worktree remove --force "$WORKDIR" >/dev/null 2>&1
  rm -rf "$TEMP"
}
trap cleanup EXIT

sandbox=workspace-write
[ "$LEVEL" = read-only ] && sandbox=read-only
CODEX=${TT_CODEX:-$(command -v codex || echo codex)}
set -- "$CODEX" exec -s "$sandbox" -C "$(native "$WORKDIR")"
[ "$model" = - ] || set -- "$@" -m "$model"
[ "$effort" = - ] || set -- "$@" -c "model_reasoning_effort=\"$effort\""
set -- "$@" -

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

# The prompt: role text (relative paths hold in every worktree of the main
# one; a plugin install outside it gets the worker rules copied in) + card.
prompt=$(mktemp) || die "cannot make a temporary file"
before=$(mktemp) || die "cannot make a temporary file"
trap 'cleanup; rm -f "$prompt" "$before"' EXIT
{
  sh "$here/gen_roles.sh" role-text "$ROLE" --root "$MAIN" --skill "$SKILL" || exit 2
  printf '\n## Task card\n\n'
  cat "$CARD"
} >"$prompt" || exit 2

if [ -n "$TEMP" ]; then
  git -C "$ROOT" worktree add --detach "$WORKDIR" HEAD >/dev/null 2>&1 || die "cannot add a worktree at $WORKDIR"
  # uncommitted work: the tracked diff, then untracked files git does not ignore
  git -C "$ROOT" diff HEAD --binary >"$before"
  if [ -s "$before" ]; then
    git -C "$WORKDIR" apply --whitespace=nowarn "$before" || die "cannot copy uncommitted changes into $WORKDIR"
  fi
  git -C "$ROOT" -c core.quotepath=off ls-files --others --exclude-standard |
    while IFS= read -r rel; do
      mkdir -p "$(dirname "$WORKDIR/$rel")" && cp -p "$ROOT/$rel" "$WORKDIR/$rel"
    done
fi
sh "$here/tt_guard.sh" --cwd "$WORKDIR" snapshot >"$before" || exit 2

"$@" <"$prompt"
status=$?

old_ifs=$IFS
IFS=$NL
# shellcheck disable=SC2086
sh "$here/tt_guard.sh" --cwd "$WORKDIR" --skill "$SKILL" check "$ROLE" "$before" $GUARD_ARGS
guard=$?
IFS=$old_ifs
[ "$status" -eq 0 ] || exit "$status"
exit "$guard"
