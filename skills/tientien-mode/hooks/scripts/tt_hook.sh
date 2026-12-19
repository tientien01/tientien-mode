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

# Value of an indented `<key>:` inside the profile's top-level `<block>:`.
profile_nested() {
  [ -f "$PROFILE" ] || return 0
  awk -v block="$1" -v key="$2" -v q="'" '
    { sub(/\r$/, "") }
    index($0, block ":") == 1 { inside = 1; next }
    inside && /^[^ \t#]/ { inside = 0 }
    inside {
      line = $0
      sub(/[ \t]+#.*$/, "", line)
      if (match(line, "^[ \t]+" key ":")) {
        v = substr(line, RLENGTH + 1)
        gsub("[ \t\"" q "]", "", v)
        print v
        exit
      }
    }' "$PROFILE"
}

# False only when the profile's `hooks:` block sets `<name>: off`.
hook_on() {
  case $(profile_nested hooks "$1") in off | false | no) return 1 ;; esac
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

# The HALT kind of a shell command, or nothing. Reads the "command" string
# of the event the way a shell does: quoted text and heredoc bodies are
# arguments, not commands, so a commit message that names a push stays
# silent; `sh -c '...'`, `bash -c`, `eval`, PowerShell `-Command`, `$(...)`
# and backticks are read as commands. `merge` comes last: the caller asks
# for it only on the default branch.
halt_kind() {
  printf '%s' "$EVENT" | awk -v q="'" '
    # End of the substitution starting at i ($( or a backtick); its text in SUBST.
    function subst_end(cmd, i,   n, k, d, c) {
      n = length(cmd)
      if (substr(cmd, i, 1) == "`") {
        k = index(substr(cmd, i + 1), "`")
        if (!k) { SUBST = substr(cmd, i + 1); return n }
        SUBST = substr(cmd, i + 1, k - 1)
        return i + k
      }
      d = 0
      for (k = i + 1; k <= n; k++) {
        c = substr(cmd, k, 1)
        if (c == "(") d++
        else if (c == ")" && --d == 0) break
      }
      SUBST = substr(cmd, i + 2, k - i - 2)
      return k
    }

    # One simple command, its words in t[1..nt].
    function check(t, nt, depth,   j, w, a, sc, listing, stop, w1, w2, script) {
      j = 1
      while (j <= nt && (t[j] ~ /^[A-Za-z_][A-Za-z0-9_]*=/ || t[j] ~ /^(sudo|command|exec|env|nohup|time|!)$/)) j++
      if (j > nt) return ""
      w = t[j]
      sub(/.*[\/\\]/, "", w)
      sub(/\.exe$/, "", w)
      w = tolower(w)
      if (w ~ /^(sh|bash|zsh|dash|ksh|pwsh|powershell)$/) {
        for (a = j + 1; a < nt; a++)
          if (t[a] ~ /^-[a-z]*c[a-z]*$/ || tolower(t[a]) == "-command") return scan(t[a + 1], depth + 1)
        return ""
      }
      if (w == "eval") {
        script = ""
        for (a = j + 1; a <= nt; a++) script = script " " t[a]
        return scan(script, depth + 1)
      }
      if (w == "git") {
        j++
        while (j <= nt && t[j] ~ /^-/) j += (t[j] == "-C" || t[j] == "-c") ? 2 : 1
        sc = t[j]
        if (sc == "push") return "push"
        if (sc == "tag" && j < nt) {
          listing = 0
          for (a = j + 1; a <= nt; a++)
            if (t[a] ~ /^(-l|--list|-n|-v|--verify|--contains|--no-contains|--merged|--no-merged|--points-at|--sort|--format|--column)/) listing = 1
          if (!listing) return "tag"
        }
        if (sc == "merge") {
          stop = 0
          for (a = j + 1; a <= nt; a++) if (t[a] ~ /^--(abort|continue|quit)$/) stop = 1
          if (!stop) MERGE = 1
        }
        return ""
      }
      if (w == "gh") {
        w1 = ""; w2 = ""
        for (a = j + 1; a <= nt; a++) {
          if (t[a] == "-R" || t[a] == "--repo") { a++; continue }
          if (t[a] ~ /^-/) continue
          if (w1 == "") w1 = t[a]
          else { w2 = t[a]; break }
        }
        if (w1 == "pr" && (w2 == "create" || w2 == "merge")) return "pr " w2
        if (w1 == "release" && w2 == "create") return "release create"
      }
      return ""
    }

    # Split cmd into simple commands (words joined by \034, commands by
    # \035), read substitutions and wrapped scripts as it goes, then check
    # each command.
    function scan(cmd, depth,   n, i, c, tok, has, inq, out, delim, strip, rest, k, line, off, r, segs, ns, s, t, nt) {
      if (depth > 4) return ""
      n = length(cmd); i = 1; tok = ""; has = 0; inq = ""; out = ""; delim = ""
      while (i <= n) {
        c = substr(cmd, i, 1)
        if (inq == q) {
          if (c == q) inq = ""
          else tok = tok c
          i++
          continue
        }
        if (inq == "\"") {
          if (c == "\"") { inq = ""; i++; continue }
          if (c == "\\") { tok = tok substr(cmd, i + 1, 1); i += 2; continue }
          if ((c == "$" && substr(cmd, i + 1, 1) == "(") || c == "`") {
            i = subst_end(cmd, i) + 1
            r = scan(SUBST, depth + 1)
            if (r != "") return r
            tok = tok "x"
            continue
          }
          tok = tok c; i++
          continue
        }
        if (c == q || c == "\"") { inq = c; has = 1; i++; continue }
        if (c == "\\") { tok = tok substr(cmd, i + 1, 1); has = 1; i += 2; continue }
        if ((c == "$" && substr(cmd, i + 1, 1) == "(") || c == "`") {
          i = subst_end(cmd, i) + 1
          r = scan(SUBST, depth + 1)
          if (r != "") return r
          tok = tok "x"; has = 1
          continue
        }
        if (substr(cmd, i, 2) == "<<" && substr(cmd, i + 2, 1) != "<") {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          i += 2; strip = 0
          if (substr(cmd, i, 1) == "-") { strip = 1; i++ }
          while (substr(cmd, i, 1) ~ /[ \t]/) i++
          delim = ""
          while (i <= n && substr(cmd, i, 1) !~ /[ \t\n;&|<>()]/) {
            c = substr(cmd, i, 1)
            if (c != q && c != "\"" && c != "\\") delim = delim c
            i++
          }
          continue
        }
        if (c == "\n" && delim != "") {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          out = out "\035"
          rest = substr(cmd, i + 1); off = i + 1; i = n + 1
          while (rest != "") {
            k = index(rest, "\n")
            line = k ? substr(rest, 1, k - 1) : rest
            if (strip) sub(/^\t+/, "", line)
            if (line == delim) { i = k ? off + k : n + 1; break }
            if (!k) break
            off += k; rest = substr(rest, k + 1)
          }
          delim = ""
          continue
        }
        if (c == " " || c == "\t") {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          i++
          continue
        }
        if (c ~ /[;&|(){}\n]/) {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          out = out "\035"; i++
          continue
        }
        tok = tok c; has = 1; i++
      }
      if (has) out = out tok "\034"
      ns = split(out, segs, "\035")
      for (s = 1; s <= ns; s++) {
        nt = split(segs[s], t, "\034")
        if (nt && t[nt] == "") nt--
        r = check(t, nt, depth)
        if (r != "") return r
      }
      return ""
    }

    { text = text $0 "\n" }
    END {
      if (!match(text, /"command"[ \t]*:[ \t]*"/)) exit
      rest = substr(text, RSTART + RLENGTH)
      cmd = ""
      while (rest != "") {
        c = substr(rest, 1, 1)
        if (c == "\"") break
        if (c == "\\") {
          e = substr(rest, 2, 1)
          if (e == "n") cmd = cmd "\n"
          else if (e == "t") cmd = cmd "\t"
          else if (e == "r") cmd = cmd ""
          else if (e == "u") { cmd = cmd "?"; rest = substr(rest, 7); continue }
          else cmd = cmd e
          rest = substr(rest, 3)
          continue
        }
        cmd = cmd c
        rest = substr(rest, 2)
      }
      MERGE = 0
      kind = scan(cmd, 0)
      if (kind != "") print kind
      else if (MERGE) print "merge"
    }'
}

# What the prompt tells the user, in the profile's chat language (vi or
# English), then the kind in brackets for tests and logs.
halt_reason() {
  case $(profile_nested language chat) in
    vi*)
      case $1 in
        push) m="Đẩy code lên remote (GitHub): người khác sẽ thấy, khó rút lại." ;;
        "pr create") m="Mở pull request: người khác sẽ thấy và nhận thông báo." ;;
        "pr merge") m="Merge pull request: code vào branch chính." ;;
        "release create") m="Tạo bản phát hành công khai." ;;
        tag) m="Tạo hoặc xoá tag phiên bản (đánh dấu bản phát hành)." ;;
        *) m="Merge vào branch mặc định ${1#merge into }." ;;
      esac
      m="$m Chỉ đồng ý nếu chính bạn đã yêu cầu việc này." ;;
    *)
      case $1 in
        push) m="Push to the remote: others will see it; hard to take back." ;;
        "pr create") m="Open a pull request: others will see it and be notified." ;;
        "pr merge") m="Merge a pull request into the main branch." ;;
        "release create") m="Publish a release." ;;
        tag) m="Create or delete a version tag." ;;
        *) m="Merge into the default branch ${1#merge into }." ;;
      esac
      m="$m Approve only if you asked for this." ;;
  esac
  printf '%s [HALT: %s]' "$m" "$1"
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
    "$(halt_reason "$kind")"
}

case ${1:-} in
  session-state) session_state ;;
  context-budget) context_budget ;;
  halt-guard) halt_guard ;;
  *) exit 0 ;;
esac
