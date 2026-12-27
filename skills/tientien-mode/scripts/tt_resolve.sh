#!/bin/sh
# tt-resolve: the catalog resolved for this project and host (SPEC R10, P18).
# POSIX sh with awk and sed only: no Python, Node or uv (R54).
#
#   sh tt_resolve.sh --host HOST --root DIR [--catalog FILE]
#
# --root is required (D20): run from the skill folder with a default of `.`,
# it found no profile and an agent that filtered the output saw nothing.
#
# One line per capability, in the catalog's order:
#   <cap>: <use>[, <use>...]; dropped: <use> (<why>), ...
#   <cap>: fallback <file>; dropped: ...
# `all of` marks a `runs: all` capability. A candidate whose `when` needs
# the task (flag, action) or whose `after` phase must have run is shown with
# it in brackets and the next one after it, ending in `else fallback` when
# none resolves unconditionally. `covers` is shown the same way: after that
# candidate runs, the covered phase is skipped.
# Dropped reasons: brick not in bricks, brick listed after the winner's,
# not on the host, needs a stack or a mode. A brick not in bricks that has an
# `install` line gets one `# install` line at the end (the user runs it,
# never the agent: R32). The first line names what the script cannot
# see: whether each candidate is listed in this session (the agent checks).

ME=tt-resolve
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
ROOT=
HOST=
CATALOG="$here/../catalog/bricks.yaml"
while [ $# -gt 0 ]; do
  case $1 in
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --host) HOST=${2:?--host needs a name} && shift ;;
    --catalog) CATALOG=${2:?--catalog needs a file} && shift ;;
    *) die "unknown argument \`$1\` (usage: tt_resolve.sh --host HOST --root DIR [--catalog FILE])" ;;
  esac
  shift
done
[ -n "$HOST" ] || die "--host is required (the host adapter names it)"
[ -n "$ROOT" ] || die "--root is required (the project's repo root, where .tientien/ is)"
ROOT=$(printf '%s' "$ROOT" | tr '\\' '/')
[ -f "$ROOT/.tientien/profile.yaml" ] || die "no profile at $ROOT/.tientien/profile.yaml"
[ -f "$CATALOG" ] || die "no catalog at $CATALOG"

norm=$(sh "$here/tt_check.sh" profile --root "$ROOT") || die "the profile does not parse (sh tt_check.sh profile)"
list() { printf '%s\n' "$norm" | sed -n "s/^$1\\[\\]=//p" | tr '\n' ' ' | sed 's/ *$//'; }
BRICKS=$(list bricks)
STACK=$(list stack)
OVERRIDES=$(printf '%s\n' "$norm" | sed -n 's/^overrides\.\([^=]*\)=/\1=/p' | tr '\n' ';')
# The mode as the session hook reads it: an unknown word counts as unset.
MODE=
[ -f "$ROOT/.tientien/state/mode" ] && MODE=$(tr -d ' \t\r\n' <"$ROOT/.tientien/state/mode")
case $MODE in solo | team) ;; *) MODE=$(printf '%s\n' "$norm" | sed -n 's/^mode=//p') ;; esac
case $MODE in solo | team) ;; *) MODE=solo ;; esac

awk -v host="$HOST" -v bricks="$BRICKS" -v stack="$STACK" -v mode="$MODE" \
  -v overrides="$OVERRIDES" '
function field(s, key,    v) {
  if (!match(s, key ": [^,}]+")) return ""
  v = substr(s, RSTART + length(key) + 2, RLENGTH - length(key) - 2)
  gsub(/^[ "]+|[ "]+$/, "", v)
  return v
}
function inside(s, key, op, cl,    v) {
  if (!match(s, key ": \\" op "[^" cl "]*\\" cl)) return ""
  v = substr(s, RSTART + length(key) + 3, RLENGTH - length(key) - 4)
  return v
}
function uses(s,    out, rest, v) {
  out = ""; rest = s
  while (match(rest, /use: "[^"]*"/)) {
    v = substr(rest, RSTART + 6, RLENGTH - 7)
    out = out (out == "" ? "" : " -> ") v
    rest = substr(rest, RSTART + RLENGTH)
  }
  return out
}
function has(words, w) { return index(" " words " ", " " w " ") > 0 }
function rank(b,    n, i, a) {
  n = split(bricks, a, " ")
  for (i = 1; i <= n; i++) if (a[i] == b) return i
  return 0
}
{ sub(/\r$/, "") }
/^[a-z]/ { section = $1; sub(/:.*/, "", section); next }
section == "bricks" && /^  [a-z0-9-]+:$/ { b = $1; sub(/:$/, "", b); next }
section == "bricks" && /^    install: / { v = $0; sub(/^    install: /, "", v); install[b] = v; next }
section == "capabilities" && /^  [a-z-]+:$/ {
  cap = $1; sub(/:$/, "", cap); ncap++; caps[ncap] = cap; n[cap] = 0; next
}
section == "capabilities" && /^    fallback: / { v = $0; sub(/^    fallback: /, "", v); fb[cap] = v; next }
section == "capabilities" && /^    runs: all/ { all[cap] = 1; next }
section == "capabilities" && /^      - \{/ {
  line = $0
  i = index(line, ", notes:"); if (i) line = substr(line, 1, i - 1)
  n[cap]++; c = cap SUBSEP n[cap]
  cb[c] = field(line, "brick"); cu[c] = uses(line)
  ch[c] = inside(line, "hosts", "[", "]"); cw[c] = inside(line, "when", "{", "}")
  ca[c] = field(line, "after"); cv[c] = inside(line, "covers", "[", "]")
  next
}
END {
  m = split(overrides, ov, ";")
  for (i = 1; i <= m; i++) if (split(ov[i], kv, "=") == 2) over[kv[1]] = kv[2]
  printf "# host %s, mode %s, bricks %s; stack %s; each use still has to be listed in this session (the agent checks)\n", \
    host, mode, (bricks == "" ? "none" : bricks), (stack == "" ? "none" : stack)
  for (k = 1; k <= ncap; k++) {
    cap = caps[k]
    if (cap in over) { printf "%s: %s (override)\n", cap, over[cap]; continue }
    # candidates in profile-brick order, catalog order within a brick
    cnt = 0
    for (r = 1; r <= split(bricks, ba, " "); r++)
      for (j = 1; j <= n[cap]; j++) if (cb[cap, j] == ba[r]) order[++cnt] = j
    for (j = 1; j <= n[cap]; j++) if (!rank(cb[cap, j])) order[++cnt] = j
    served = ""; dropped = ""; done = 0; winner = ""
    for (o = 1; o <= cnt; o++) {
      j = order[o]; c = cap SUBSEP j; why = ""; cond = ""
      if (!rank(cb[c])) {
        why = "brick " cb[c] " not in bricks"
        if (cb[c] in install) missing[cb[c]] = 1
      } else if (!has(commas(ch[c]), host)) {
        why = "not on " host
      } else {
        nw = split(cw[c], wa, ", ")
        for (w = 1; w <= nw; w++) {
          split(wa[w], kv, ": ")
          if (kv[1] == "stack" && !has(stack, kv[2])) why = "needs stack " kv[2]
          else if (kv[1] == "mode" && kv[2] != mode) why = "needs mode " kv[2]
          else if (kv[1] != "stack" && kv[1] != "mode") cond = cond (cond == "" ? "" : ", ") wa[w]
        }
        if (ca[c] != "") cond = cond (cond == "" ? "" : ", ") "after: " ca[c]
      }
      if (why == "" && done) {
        if (cb[c] == winner) continue  # later candidates of the winning brick
        why = "brick " cb[c] " listed after " winner
      }
      if (why != "") {
        dropped = dropped (dropped == "" ? "" : ", ") cu[c] " (" why ")"
        continue
      }
      tag = cond (cv[c] == "" ? "" : (cond == "" ? "" : "; ") "covers: " cv[c])
      served = served (served == "" ? "" : ", ") cu[c] (tag == "" ? "" : " [" tag "]")
      if (winner == "") winner = cb[c]
      if (!all[cap] && cond == "") done = 1
    }
    if (served == "") out = "fallback " fb[cap]
    else if (all[cap]) out = "all of " served
    else out = served (done ? "" : ", else fallback " fb[cap])
    printf "%s: %s%s\n", cap, out, (dropped == "" ? "" : "; dropped: " dropped)
  }
  for (b in missing) printf "# install %s (the user runs it): %s\n", b, install[b]
}
function commas(s) { gsub(/,/, " ", s); return s }
' "$CATALOG"
