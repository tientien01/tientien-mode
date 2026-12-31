#!/bin/sh
# tt-lead: record which session leads across all worktrees.
#   sh tt_lead.sh take --host NAME --session ID [--plan PATH] [--over ID] [--root DIR]
#   sh tt_lead.sh show [--session ID] [--root DIR]
#   sh tt_lead.sh release --session ID [--root DIR]
# Exit 0 on success, 1 if another session leads, 2 on bad input or I/O error.

ME=tt-lead
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

action=$1
case $action in
  take|release) [ -z "${TT_WORKER+x}" ] || die "a worker cannot take or release the lead" ;;
  show) ;;
  *) die "expected take, show or release" ;;
esac
shift
root=. host= session= plan= over=
while [ "$#" -gt 0 ]; do
  case $2 in ''|*[[:cntrl:]]*) die "expected a single-line value" ;; esac
  case $action:$1 in
    *:--root) root=$2 ;;
    *:--session) session=$2 ;;
    take:--host) host=$2 ;;
    take:--plan) plan=$2 ;;
    take:--over) over=$2 ;;
    *) die "unexpected option" ;;
  esac
  shift 2
done
[ "$action" = show ] || [ -n "$session" ] || die "missing --session"
[ "$action" != take ] || [ -n "$host" ] || die "missing --host"

main=$(git -C "$root" worktree list --porcelain 2>/dev/null | sed -n '1s/^worktree //p')
[ -n "$main" ] && [ -d "$main/.tientien" ] || die "no .tientien project here"
state=$main/.tientien/state
mark=$state/lead
# A lock is a folder with the file `own` in it. `mkdir` alone does not decide: that of
# uutils coreutils (Ubuntu 26.04) tells two who ask at once that both made it (D57).
# With `set -C` the shell itself creates the file, and only for one of them.
claim() { mkdir "$1" 2>/dev/null && (set -C && : >"$1/own") 2>/dev/null; }
# Renamed first, in one step: nobody can claim a folder that is half removed.
free() {
  if mv "$1" "$1.gone.$$" 2>/dev/null; then rm -rf "$1.gone.$$"; else rm -rf "$1"; fi
}
if [ "$action" != show ]; then
  mkdir -p "$state" 2>/dev/null || die "cannot create state directory"
  # Serialize only the read/compare/replace, never the session's work.
  guard=$state/lead.tmp
  tries=0
  until claim "$guard"; do
    tries=$((tries + 1))
    [ "$tries" -lt 100 ] || die "cannot start lead update; if nothing else runs, remove $guard"
    sleep 0.1
  done
  trap 'free "$guard"' EXIT
  trap 'exit 2' HUP INT TERM
fi

read_mark() {
  IFS= read -r h && IFS= read -r s && IFS= read -r b &&
    IFS= read -r p && IFS= read -r t && ! IFS= read -r extra || return 1
  case $h in 'host: '?*) ;; *) return 1 ;; esac
  case $s in 'session: '?*) ;; *) return 1 ;; esac
  case $b in 'branch: '?*) ;; *) return 1 ;; esac
  case $p in 'plan: '*) ;; *) return 1 ;; esac
  case $t in 'since: '????-??-??' '??:??) ;; *) return 1 ;; esac
}

if [ -e "$mark" ] || [ -L "$mark" ]; then
  owner=unknown
  details="session: unknown"
  own=no
  if [ -f "$mark" ] && [ ! -L "$mark" ] && read_mark 2>/dev/null < "$mark"; then
    owner=${s#session: }
    details="$h, $s, $b, $p, $t"
    [ "$session" != "$owner" ] || own=yes
  fi
  if [ "$own" = no ] && [ "$over" != "$owner" ]; then
    printf '%s: another session leads (%s), ask the user first\n' "$ME" "$details"
    exit 1
  fi
elif [ "$action" != take ]; then
  printf '%s: none\n' "$ME"
  exit 0
fi

case $action in
  release)
    rm -f "$mark" 2>/dev/null || die "cannot release lead"
    printf '%s: released\n' "$ME"
    exit 0 ;;
  take)
    branch=$(git -C "$root" symbolic-ref --short -q HEAD 2>/dev/null) || branch=HEAD
    since=$(date '+%Y-%m-%d %H:%M') || die "cannot read time"
    printf 'host: %s\nsession: %s\nbranch: %s\nplan: %s\nsince: %s\n' \
      "$host" "$session" "$branch" "$plan" "$since" 2>/dev/null > "$guard/new" ||
      die "cannot write lead"
    [ ! -d "$mark" ] && mv -f "$guard/new" "$mark" 2>/dev/null || die "cannot replace lead" ;;
esac
printf '%s: this session leads\n' "$ME"
