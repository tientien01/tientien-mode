#!/bin/sh
# tientien-mode hooks (SPEC R26, R36): POSIX sh with awk, sed, tr and tail
# only, so no user needs Python, Node or uv. One file, no sourced helper:
# finding a sibling file from a Windows path in Git Bash is fragile.
#
#   sh tt_hook.sh session-state    SessionStart: mode, active plans, friction
#   sh tt_hook.sh context-budget   Stop, UserPromptSubmit: context too large
#   sh tt_hook.sh halt-guard       PreToolUse on shell tools: ask before HALT
#
# The host's hook event JSON arrives on stdin. Silent outside projects with
# `.tientien/`, and when the profile has `hooks:` with `<name>: off`.

EVENT=$(cat)

# First string value of "key" in the event JSON; `\\` becomes `/`.
event_field() {
  printf '%s' "$EVENT" | awk -v key="$1" '
    { text = text $0 }
    END {
      if (!match(text, "\"" key "\"[ \t]*:[ \t]*\"")) exit
      rest = substr(text, RSTART + RLENGTH)
      out = ""
      while (rest != "") {
        c = substr(rest, 1, 1)
        if (c == "\"") break
        if (c == "\\") {
          n = substr(rest, 2, 1)
          out = out ((n == "\\") ? "/" : n)
          rest = substr(rest, 3)
          continue
        }
        out = out c
        rest = substr(rest, 2)
      }
      print out
    }'
}

ROOT=${CLAUDE_PROJECT_DIR:-$(event_field cwd)}
ROOT=$(printf '%s' "${ROOT:-.}" | tr '\\' '/')
PROFILE="$ROOT/.tientien/profile.yaml"

# Top-level `key: value` of the profile, without quotes or a trailing comment.
profile_value() {
  [ -f "$PROFILE" ] || return 0
  awk -v key="$1" -v q="'" '
    { sub(/\r$/, "") }
    index($0, key ":") == 1 {
      v = substr($0, length(key) + 2)
      sub(/[ \t]+#.*$/, "", v)
      gsub("^[ \t\"" q "]+|[ \t\"" q "]+$", "", v)
      print v
      exit
    }' "$PROFILE"
}

# False only when the profile's `hooks:` block sets `<name>: off`.
hook_on() {
  [ -f "$PROFILE" ] || return 0
  state=$(awk -v name="$1" -v q="'" '
    { sub(/\r$/, "") }
    /^hooks:/ { inside = 1; next }
    inside && /^[^ \t#]/ { inside = 0 }
    inside {
      line = $0
      sub(/[ \t]+#.*$/, "", line)
      if (match(line, "^[ \t]+" name ":")) {
        v = substr(line, RLENGTH + 1)
        gsub("[ \t\"" q "]", "", v)
        print v
        exit
      }
    }' "$PROFILE")
  case $state in off | false | no) return 1 ;; esac
  return 0
}

# A token count: digits, `_` or `,` allowed, optional k or m suffix.
count() {
  v=$(printf '%s' "$1" | tr -d '_,')
  mult=1
  case $v in
    *k | *K) mult=1000 v=${v%?} ;;
    *m | *M) mult=1000000 v=${v%?} ;;
  esac
  case $v in '' | *[!0-9]*) return 0 ;; esac
  printf '%s' $((v * mult))
}

# Lines on stdin -> one JSON string body (escaped, joined with \n).
json_text() {
  sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e 's/	/\\t/g' |
    awk 'NR > 1 { printf "\\n" } { printf "%s", $0 }'
}

current_mode() {
  m=""
  if [ -f "$ROOT/.tientien/state/mode" ]; then
    m=$(tr -d ' \t\r\n' <"$ROOT/.tientien/state/mode")
  fi
  case $m in solo | team) echo "$m" && return ;; esac
  m=$(profile_value mode)
  case $m in solo | team) echo "$m" ;; *) echo solo ;; esac
}

session_state() {
  [ -d "$ROOT/.tientien" ] || exit 0
  hook_on session_state || exit 0
  plans=$(profile_value plans)
  plans=${plans:-docs/plans/active}
  case $plans in /* | ?:*) dir=$plans ;; *) dir="$ROOT/$plans" ;; esac
  text="tientien-mode state at session start:
- mode: $(current_mode)"
  for plan in "$dir"/*.md; do
    [ -f "$plan" ] || continue
    name=${plan##*/}
    case $(printf '%s' "$name" | tr 'A-Z' 'a-z') in readme.md) continue ;; esac
    line=$(awk -v rel="$plans/$name" -v stem="${name%.md}" '
      { sub(/\r$/, "") }
      title == "" && /^# / { title = substr($0, 3) }
      /^## / { section = substr($0, 4); sub(/[ \t]+$/, "", section); next }
      section == "Progress" && /- \[ \]/ { steps++ }
      section == "Needs your input" && /- \[ \]/ { asks++ }
      END {
        gsub(/^[ \t]+|[ \t]+$/, "", title)
        if (title == "") title = stem
        printf "- %s: %s (%d open steps, %d parked)", rel, title, steps, asks
      }' "$plan")
    text="$text
$line"
  done
  friction="$ROOT/.tientien/state/friction.md"
  if [ -f "$friction" ]; then
    n=$(awk '/^- [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/ { n++ } END { print n + 0 }' "$friction")
    text="$text
- .tientien/state/friction.md: $n entries"
  fi
  body=$(printf '%s\n' "$text" | json_text)
  printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$body"
}

# Input + cache tokens of the last usage record in the transcript's tail.
context_tokens() {
  tail -c 2000000 "$1" | awk '
    match($0, /(^|[^\\])"usage"[ \t]*:[ \t]*[{]/) {
      rest = substr($0, RSTART)
      total = 0
      n = split("input_tokens cache_read_input_tokens cache_creation_input_tokens", keys, " ")
      for (i = 1; i <= n; i++) {
        if (match(rest, "\"" keys[i] "\"[ \t]*:[ \t]*[0-9]+")) {
          v = substr(rest, RSTART, RLENGTH)
          sub(/^.*:[ \t]*/, "", v)
          total += v
        }
      }
      last = total
      found = 1
    }
    END { if (found) print last }'
}

context_budget() {
  [ -f "$PROFILE" ] || exit 0
  hook_on context_budget || exit 0
  transcript=$(event_field transcript_path)
  [ -n "$transcript" ] && [ -f "$transcript" ] || exit 0
  tokens=$(context_tokens "$transcript")
  [ -n "$tokens" ] || exit 0

  window=$(count "$(profile_value context_window)")
  [ -n "$window" ] || window=$(count "${CLAUDE_CODE_MAX_CONTEXT_TOKENS:-}")
  [ -n "$window" ] || window=200000
  limit=$(count "$(profile_value context_budget)")
  if [ -n "$limit" ]; then
    why="profile context_budget"
  else
    limit=$((window * 40 / 100))
    why="40 % of a $((window / 1000))k window"
  fi
  [ "$tokens" -lt "$limit" ] && exit 0

  k=$((tokens / 1000))
  lk=$((limit / 1000))
  if [ "$(event_field hook_event_name)" = "UserPromptSubmit" ]; then
    printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"%s"}}\n' \
      "Context budget: ${k}k tokens > ${lk}k (${why}). Finish the current step, update the active plan, and suggest /clear or a new session at that milestone."
  else
    printf '{"systemMessage":"%s"}\n' \
      "Context ${k}k tokens > ${lk}k (${why}): every turn re-reads all of it. /compact or /clear at the plan's next milestone."
  fi
}

# The HALT kind of a shell command, or nothing. Reads the event JSON: the
# "command" string, its \n \t \r escapes as separators. Quotes, (, ), {, },
# backticks, ;, & and | split it into segments, so a HALT command inside
# `sh -c '...'` or `$(...)` is found; one quoted in text is asked too (a
# false ask is safe, a missed HALT is not). `merge` comes last: the caller
# asks for it only on the default branch.
halt_kind() {
  printf '%s' "$EVENT" | awk -v q="'" '
    { text = text $0 "\n" }
    END {
      if (!match(text, /"command"[ \t]*:[ \t]*"/)) exit
      rest = substr(text, RSTART + RLENGTH)
      cmd = ""
      while (rest != "") {
        c = substr(rest, 1, 1)
        if (c == "\"") break
        if (c == "\\") {
          n = substr(rest, 2, 1)
          if (n == "n" || n == "r" || n == "t") cmd = cmd ";"
          else if (n == "u") { cmd = cmd " "; rest = substr(rest, 7); continue }
          else cmd = cmd n
          rest = substr(rest, 3)
          continue
        }
        cmd = cmd c
        rest = substr(rest, 2)
      }
      gsub("[;|&(){}`\"" q "]", ";", cmd)
      nseg = split(cmd, seg, ";")
      merge = 0
      for (s = 1; s <= nseg; s++) {
        nt = 0
        nraw = split(seg[s], raw, /[ \t]+/)
        for (r = 1; r <= nraw; r++) if (raw[r] != "") t[++nt] = raw[r]
        j = 1
        while (j <= nt && (t[j] ~ /^[A-Za-z_][A-Za-z0-9_]*=/ || t[j] ~ /^(sudo|command|exec|env|nohup|time|!)$/)) j++
        if (j > nt) continue
        word = t[j]
        sub(/.*[\/\\]/, "", word)
        sub(/\.exe$/, "", word)
        if (word == "git") {
          j++
          while (j <= nt && t[j] ~ /^-/) j += (t[j] == "-C" || t[j] == "-c") ? 2 : 1
          sc = t[j]
          if (sc == "push") { print "push"; exit }
          if (sc == "tag" && j < nt) {
            listing = 0
            for (a = j + 1; a <= nt; a++)
              if (t[a] ~ /^(-l|--list|-n|-v|--verify|--contains|--no-contains|--merged|--no-merged|--points-at|--sort|--format|--column)/) listing = 1
            if (!listing) { print "tag"; exit }
          }
          if (sc == "merge") {
            stop = 0
            for (a = j + 1; a <= nt; a++) if (t[a] ~ /^--(abort|continue|quit)$/) stop = 1
            if (!stop) merge = 1
          }
        } else if (word == "gh") {
          w1 = ""; w2 = ""
          for (a = j + 1; a <= nt; a++) {
            if (t[a] == "-R" || t[a] == "--repo") { a++; continue }
            if (t[a] ~ /^-/) continue
            if (w1 == "") w1 = t[a]
            else { w2 = t[a]; break }
          }
          if (w1 == "pr" && (w2 == "create" || w2 == "merge")) { print "pr " w2; exit }
          if (w1 == "release" && w2 == "create") { print "release create"; exit }
        }
      }
      if (merge) print "merge"
    }'
}

# PreToolUse on the shell tools: ask the user before a HALT command
# (core/autonomy.md). Answers `ask`, never `deny`: the user may approve.
halt_guard() {
  [ -f "$PROFILE" ] || exit 0
  hook_on halt_guard || exit 0
  kind=$(halt_kind)
  [ -n "$kind" ] || exit 0
  if [ "$kind" = merge ]; then
    here=$(git -C "$ROOT" symbolic-ref --short -q HEAD 2>/dev/null) || exit 0
    base=$(git -C "$ROOT" symbolic-ref --short -q refs/remotes/origin/HEAD 2>/dev/null) || exit 0
    base=${base#origin/}
    case $base in '' | *[!A-Za-z0-9._/-]*) exit 0 ;; esac
    [ "$here" = "$base" ] || exit 0
    kind="merge into $base"
  fi
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"%s"}}\n' \
    "HALT (core/autonomy.md): ${kind}. Confirm only if you asked for it."
}

case ${1:-} in
  session-state) session_state ;;
  context-budget) context_budget ;;
  halt-guard) halt_guard ;;
  *) exit 0 ;;
esac
