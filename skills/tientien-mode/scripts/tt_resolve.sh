#!/bin/sh
# tt-resolve: the catalog resolved for this project and host (SPEC R10, P18).
# POSIX sh with awk and sed only: no Python, Node or uv (R54).
#
#   sh tt_resolve.sh --host HOST --root DIR [--catalog FILE] [--install]
#
# --root is required (D20): run from the skill folder with a default of `.`,
# it found no profile and an agent that filtered the output saw nothing.
#
# One line per capability, in the catalog's order:
#   <cap>: <use>[, <use>...], else fallback <file>; dropped: <use> (<why>), ...
#   <cap>: fallback <file>; dropped: ...
# `all of` marks a `runs: all` capability. A candidate whose `when` needs
# the task (flag, action) or whose `after` phase must have run is shown with
# it in brackets and the next one after it. `else fallback` is what serves
# when no use named before it can run or is listed. `covers` is shown the same way: after that
# candidate runs, the covered phase is skipped.
# Dropped reasons: brick not in bricks, brick listed after the winner's,
# not on the host, needs a stack or a mode, overridden. A profile `overrides`
# entry wins over the candidates; one that runs a second model obeys their
# rules: dropped without data_consent (R35), else the user starts it (R18).
# With --install, a brick not in bricks that has an `install` line and a
# candidate for this host gets one `# install` line at the end (the user
# runs it, never the agent: R32). The first line names what the script cannot
# see: whether each candidate is listed in this session (the agent checks).
# `# warning:` lines after it name profile keys or values nothing reads, or a
# host with neither an adapter nor a candidate (D40).
# `# helpers:` names what serves a `cap:` that is no phase (branch-review,
# rescue, ...), overrides included; one that is not named has nothing here.

ME=tt-resolve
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
ROOT=
HOST=
CATALOG="$here/../catalog/bricks.yaml"
INSTALL=
while [ $# -gt 0 ]; do
  case $1 in
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --host) HOST=${2:?--host needs a name} && shift ;;
    --catalog) CATALOG=${2:?--catalog needs a file} && shift ;;
    --install) INSTALL=1 ;;
    *) die "unknown argument \`$1\` (usage: tt_resolve.sh --host HOST --root DIR [--catalog FILE] [--install])" ;;
  esac
  shift
done
[ -n "$HOST" ] || die "--host is required (the host adapter names it)"
[ -n "$ROOT" ] || die "--root is required (the project's repo root, where .tientien/ is)"
slashes "$ROOT"
ROOT=$R
[ -f "$ROOT/.tientien/profile.yaml" ] || die "no profile at $ROOT/.tientien/profile.yaml"
[ -f "$CATALOG" ] || die "no catalog at $CATALOG"

NL='
'
# The profile, a line `@`, then the misspelt settings; those go on stdout: an
# agent may never see stderr (D20).
norm=$(sh "$here/tt_check.sh" read --root "$ROOT") || die "the profile does not parse (sh tt_check.sh profile)"
norm=$norm$NL
warned=${norm#*"$NL@$NL"}
norm=${norm%%"$NL@$NL"*}
TT_WARN=
while [ -n "$warned" ]; do
  TT_WARN="$TT_WARN${TT_WARN:+$NL}# ${warned%%"$NL"*}"
  case $warned in *"$NL"*) warned=${warned#*"$NL"} ;; *) warned= ;; esac
done
export TT_WARN
BRICKS= STACK= CONSENT= OVERRIDES= bad= mode=
while IFS= read -r line; do
  value=${line#*=}
  case $line in
    "bricks[]="*) BRICKS="$BRICKS$value " ;;
    "stack[]="*) STACK="$STACK$value " ;;
    "data_consent[]="*) CONSENT="$CONSENT$value " ;;
    mode=*) mode=$value ;;
    overrides.*)
      OVERRIDES="$OVERRIDES${line#overrides.};"
      key=${line%%=*}
      case $key=$value in *"[]="* | *"=[]") bad=${bad:-${key%"[]"}} ;; esac
      ;;
  esac
done <<EOF
$norm
EOF
BRICKS=${BRICKS%"${BRICKS##*[! ]}"}
STACK=${STACK%"${STACK##*[! ]}"}
CONSENT=${CONSENT%"${CONSENT##*[! ]}"}
[ -z "$bad" ] || die "the profile's \`$bad\` must be one skill or agent, not a list"
# The mode as the session hook reads it: an unknown word counts as unset.
MODE=
[ -f "$ROOT/.tientien/state/mode" ] && MODE=$(tr -d ' \t\r\n' <"$ROOT/.tientien/state/mode")
case $MODE in solo | team) ;; *) MODE=$mode ;; esac
case $MODE in solo | team) ;; *) MODE=solo ;; esac

ADAPTER=
[ -f "$here/../adapters/hosts/$HOST.md" ] && ADAPTER=1
# Profile text goes through the environment: `-v` would turn `\n` in it into a
# line of its own.
export BRICKS STACK CONSENT OVERRIDES
awk -v host="$HOST" -v adapter="$ADAPTER" -v mode="$MODE" -v show_install="$INSTALL" '
BEGIN {
  bricks = ENVIRON["BRICKS"]; stack = ENVIRON["STACK"]
  consent = ENVIRON["CONSENT"]; overrides = ENVIRON["OVERRIDES"]
}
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
# The provider a use sends diffs to, or "": it starts with a name of a
# `second_model` brick, or it is a runtime (tt_check.sh has the same rule).
function provider(use,    b, rest, v, r) {
  for (b in second) {
    rest = names[b]
    while (match(rest, /"[^"]*"/)) {
      v = substr(rest, RSTART + 1, RLENGTH - 2)
      if (v != "" && index(use, v) == 1) return prov[b]
      rest = substr(rest, RSTART + RLENGTH)
    }
  }
  for (r in runtime)
    if (use == r || (index(use, r) == 1 && substr(use, length(r) + 1, 1) ~ /[-:@ ]/)) return runtime[r]
  return ""
}
{ sub(/\r$/, "") }
/^[a-z]/ { section = $1; sub(/:.*/, "", section); next }
section == "bricks" && /^  [a-z0-9-]+:$/ { b = $1; sub(/:$/, "", b); next }
section == "bricks" && /^    install: / { v = $0; sub(/^    install: /, "", v); install[b] = v; next }
section == "bricks" && /^    names: / { names[b] = $0; next }
section == "bricks" && /^    second_model: true/ { second[b] = 1; next }
section == "bricks" && /^    provider: / { prov[b] = $2; next }
section == "runtimes" && /^  [a-z0-9-]+:$/ { rt = $1; sub(/:$/, "", rt); runtime[rt] = rt; next }
section == "runtimes" && /^    provider: / { runtime[rt] = $2; next }
section == "capabilities" && /^  [a-z-]+:$/ {
  cap = $1; sub(/:$/, "", cap); ncap++; caps[ncap] = cap; n[cap] = 0; next
}
section == "capabilities" && /^    fallback: / { v = $0; sub(/^    fallback: /, "", v); fb[cap] = v; next }
section == "capabilities" && /^    runs: all/ { all[cap] = 1; next }
section == "helpers" && /^  [a-z-]+:/ { cap = $1; sub(/:$/, "", cap); helpers[++nhelp] = cap; next }
section == "helpers" && /^    - \{/ {
  known[cap] = known[cap] " " commas(inside($0, "hosts", "[", "]"))
  if (rank(field($0, "brick")) && has(commas(inside($0, "hosts", "[", "]")), host) && !(cap in helper)) {
    helper[cap] = uses($0)
    if ($0 !~ /start: model/) helper[cap] = helper[cap] " [start: " field($0, "start") "]"
  }
  next
}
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
  for (i = 1; i <= m; i++) if (k = index(ov[i], "=")) over[substr(ov[i], 1, k - 1)] = substr(ov[i], k + 1)
  printf "# host %s, mode %s, bricks %s; stack %s; each use still has to be listed in this session (the agent checks)\n", \
    host, mode, (bricks == "" ? "none" : bricks), (stack == "" ? "none" : stack)
  if (ENVIRON["TT_WARN"] != "") print ENVIRON["TT_WARN"]
  for (c in ch) hosts = hosts " " commas(ch[c])
  for (c in known) hosts = hosts known[c]
  if (!adapter && !has(hosts, host)) printf "# warning: unknown host `%s`, so no brick serves anything; use a file name in adapters/hosts/\n", host
  for (k = 1; k <= ncap; k++) {
    cap = caps[k]
    # candidates in profile-brick order, catalog order within a brick
    cnt = 0
    for (r = 1; r <= split(bricks, ba, " "); r++)
      for (j = 1; j <= n[cap]; j++) if (cb[cap, j] == ba[r]) order[++cnt] = j
    for (j = 1; j <= n[cap]; j++) if (!rank(cb[cap, j])) order[++cnt] = j
    served = ""; dropped = ""; done = 0; winner = ""; replaced = 0
    if (cap in over) {
      p = provider(over[cap])
      if (p == "") { served = over[cap] " (override)"; done = replaced = 1 }
      else if (has(consent, p)) served = over[cap] " [second model, start: user] (override)"
      else dropped = over[cap] " (override; " p " not in data_consent)"
    }
    for (o = 1; o <= cnt; o++) {
      j = order[o]; c = cap SUBSEP j; why = ""; cond = ""
      if (!rank(cb[c])) {
        why = "brick " cb[c] " not in bricks"
        if (cb[c] in install && has(commas(ch[c]), host)) missing[cb[c]] = 1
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
        if (!replaced && cb[c] == winner) continue  # later candidates of the winning brick
        why = replaced ? "overridden" : "brick " cb[c] " listed after " winner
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
    else out = (all[cap] && !replaced ? "all of " : "") served ", else fallback " fb[cap]
    printf "%s: %s%s\n", cap, out, (dropped == "" ? "" : "; dropped: " dropped)
  }
  out = ""
  for (k = 1; k <= nhelp; k++) {
    cap = helpers[k]
    if (cap in over) {
      p = provider(over[cap])
      helper[cap] = over[cap] (p == "" ? " (override)" : has(consent, p) ? " [second model, start: user] (override)" : " (override dropped: " p " not in data_consent)")
    }
    else if (cap in helper && (p = provider(helper[cap])) != "" && !has(consent, p))
      helper[cap] = helper[cap] " [needs " p " in data_consent]"
    if (cap in helper) out = out (out == "" ? "" : "; ") cap ": " helper[cap]
  }
  if (out != "") print "# helpers: " out
  if (show_install) for (b in missing) printf "# install %s (the user runs it): %s\n", b, install[b]
}
function commas(s) { gsub(/,/, " ", s); return s }
' "$CATALOG"
