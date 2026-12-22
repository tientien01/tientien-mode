#!/bin/sh
# tientien-mode hooks (SPEC R26, R36): POSIX sh with awk, sed, tr and tail
# only, so no user needs Python, Node or uv. One file, no sourced helper:
# finding a sibling file from a Windows path in Git Bash is fragile.
#
#   sh tt_hook.sh session-state    SessionStart: mode, active plans, friction
#   sh tt_hook.sh context-budget   UserPromptSubmit: context too large, once
#                                  per crossing (Stop still answers)
#   sh tt_hook.sh halt-guard       PreToolUse on shell tools: ask before HALT
#   sh tt_hook.sh friction         PostToolUse(Failure), UserPromptSubmit:
#                                  record a failing done command, flag a
#                                  correction (project hook, SPEC R24, R53)
#   sh tt_hook.sh output-filter    PreToolUse on Bash: send a test or build
#                                  command's output to a log, show a cut
#                                  (project hook, R53; eval arm E6)
#   sh tt_hook.sh output-cut LOG   run by the rewritten command
#
# The host's hook event JSON arrives on stdin. Silent outside projects with
# `.tientien/` (the halt guard: outside git repos, SPEC R26), and when the
# profile has `hooks:` with `<name>: off`. Errors
# go to `.tientien/state/hook.log`, never to the host.

EVENT=$(cat)

# First string value of "key" in the event JSON. Default: `\\` becomes `/`
# (paths). With a second argument `text`: `\n` is a new line, `\t` a space.
event_field() {
  printf '%s' "$EVENT" | awk -v key="$1" -v mode="${2:-}" '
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
          if (mode == "text") {
            if (n == "n") n = "\n"
            else if (n == "t") n = " "
            else if (n == "r") n = ""
          } else if (n == "\\") n = "/"
          out = out n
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
# Errors go to a temporary file, kept in hook.log only when there were any.
if [ -d "$ROOT/.tientien/state" ]; then
  ERRTMP="${TMPDIR:-/tmp}/tt_hook.$$"
  exec 2>"$ERRTMP"
  trap '[ -s "$ERRTMP" ] && cat "$ERRTMP" >>"$ROOT/.tientien/state/hook.log"; rm -f "$ERRTMP"' EXIT
fi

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
  # A leading 0 would make the shell read the number as octal.
  while [ "${#v}" -gt 1 ] && [ "${v#0}" != "$v" ]; do v=${v#0}; done
  printf '%s' $((v * mult))
}

# Lines on stdin -> one JSON string body (escaped, joined with \n). Other
# control characters are dropped: JSON forbids them raw.
json_text() {
  tr -d '\001-\010\013-\037' |
    sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e 's/	/\\t/g' |
    awk 'NR > 1 { printf "\\n" } { printf "%s", $0 }'
}

# Stdin -> one line of at most $1 characters, cut at a space so a cut never
# splits a multibyte character; `|` (the friction field separator) -> `/`.
one_line() {
  tr '\n\t' '  ' | awk -v max="$1" '
    {
      gsub(/\|/, "/")
      gsub(/  +/, " ")
      sub(/^ /, "")
      sub(/ $/, "")
      if (length($0) > max) {
        $0 = substr($0, 1, max)
        sub(/ [^ ]*$/, "")
        $0 = $0 " …"
      }
      print
    }'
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

# Friction for the session start (SPEC R24, R17): the entry count, the
# latest unreviewed lines (after the last `reviewed` line) and each
# suspected rule two or more unreviewed lines name. A rule is a SPEC ID
# (`R8`, `P14`) or a file path; `-` (unknown) never counts. Unreviewed
# lines are also counted per kind (templates/friction.md), largest first; a
# signal outside the list counts as `other`.
FRICTION_KINDS='user corrected the agent|check failed|wrong approach|tool failed|hook denied|output too large|over budget|no route fit|ask gate missed'
friction_summary() {
  awk -v kinds="$FRICTION_KINDS" '
    BEGIN { nk = split(kinds, kl, "|"); for (i = 1; i <= nk; i++) known[kl[i]] = 1 }
    { sub(/\r$/, "") }
    !/^- [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] /  { next }
    {
      n = split($0, f, "|")
      signal = f[2]
      gsub(/^[ \t]+|[ \t]+$/, "", signal)
      if (signal == "reviewed") {
        k = 0; r = 0; q = 0
        split("", count); split("", order); split("", kc); split("", korder)
        next
      }
      kind = (signal in known) ? signal : "other"
      if (!(kind in kc)) korder[++q] = kind
      kc[kind]++
      entries++
      line[++k] = $0
      rule = (n >= 4) ? f[n] : ""
      gsub(/[`;,()]/, " ", rule)
      m = split(rule, word, " ")
      split("", seen)
      for (i = 1; i <= m; i++) {
        w = word[i]
        sub(/[.:]$/, "", w)
        if (w !~ /^[RP][0-9]+$/ && w !~ /\.(md|ya?ml|sh|json|py|toml)$/) continue
        if (w in seen) continue
        seen[w] = 1
        if (!(w in count)) order[++r] = w
        count[w]++
      }
    }
    END {
      printf "- .tientien/state/friction.md: %d entries, %d unreviewed\n", entries, k
      for (i = (k > 5 ? k - 4 : 1); i <= k; i++) {
        s = line[i]
        if (length(s) > 160) {
          s = substr(s, 1, 160)
          sub(/ [^ ]*$/, "", s)
          s = s " …"
        }
        print "  " s
      }
      if (q > 0) {
        for (i = 1; i <= q; i++) used[i] = 0
        out = ""
        for (j = 1; j <= q; j++) {
          best = 0
          for (i = 1; i <= q; i++)
            if (!used[i] && (best == 0 || kc[korder[i]] > kc[korder[best]])) best = i
          used[best] = 1
          out = out (j > 1 ? ", " : "") korder[best] " " kc[korder[best]]
        }
        print "- friction kinds: " out
      }
      for (i = 1; i <= r; i++)
        if (count[order[i]] >= 2)
          printf "- repeated suspected rule: %s (%d unreviewed lines); suggest playbooks/harness-improvement.md\n", order[i], count[order[i]]
    }' "$1"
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
    # A plan in the template's shape (every section one templates/plan.md
    # names) that lacks Spec, Plan or Tasks gets that W1 phase named, so a
    # resume runs it before any code (D18); a Progress line
    # `- [x] <phase>: served by <use>` (a candidate that covers it) skips it.
    line=$(awk -v rel="$plans/$name" -v stem="${name%.md}" '
      BEGIN {
        n = split("Status|Outcome|Context|Spec|Clarifications|Plan|Tasks|" \
          "Risks And Recovery|Unknowns|Validation|Result|Decisions|" \
          "Needs your input|Progress", known, "|")
        for (i = 1; i <= n; i++) template[known[i]] = 1
      }
      { sub(/\r$/, "") }
      title == "" && /^# / { title = substr($0, 3) }
      /^## / {
        section = substr($0, 4); sub(/[ \t]+$/, "", section)
        sections++; seen[section] = 1
        if (!(section in template)) other = 1
        next
      }
      section == "Progress" && /- \[ \]/ { steps++ }
      section == "Progress" && match($0, /- \[x\] (specify|plan|tasks): served by /) {
        p = substr($0, RSTART + 6); sub(/:.*/, "", p); served[p] = 1
      }
      section == "Needs your input" && /- \[ \]/ { asks++ }
      END {
        gsub(/^[ \t]+|[ \t]+$/, "", title)
        if (title == "") title = stem
        printf "- %s: %s (%d open steps, %d parked)", rel, title, steps, asks
        if (sections && !other) {
          if (!("Spec" in seen) && !("specify" in served)) next_phase = "specify (no Spec section)"
          else if (!("Plan" in seen) && !("plan" in served)) next_phase = "plan (no Plan section)"
          else if (!("Tasks" in seen) && !("tasks" in served)) next_phase = "tasks (no Tasks section)"
          if (next_phase != "") printf "; next phase: %s", next_phase
        }
      }' "$plan")
    text="$text
$line"
  done
  friction="$ROOT/.tientien/state/friction.md"
  if [ -f "$friction" ]; then
    text="$text
$(friction_summary "$friction")"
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
  # Warn once per crossing (AU18): band 1 past the limit, 2 past twice it,
  # remembered per session; under the limit (after /compact) resets it.
  band=$((tokens / limit))
  mark="$ROOT/.tientien/state/context-budget.last"
  session=$(event_field session_id)
  last=0
  if [ -f "$mark" ]; then
    read -r s b <"$mark" || :
    [ "$s" = "$session" ] && last=$(count "$b")
  fi
  [ "$band" -le "${last:-0}" ] && [ "$band" -gt 0 ] && exit 0
  if [ "$band" -eq 0 ]; then
    [ "${last:-0}" -gt 0 ] && printf '%s 0\n' "$session" >"$mark"
    exit 0
  fi
  mkdir -p "$ROOT/.tientien/state" && printf '%s %s\n' "$session" "$band" >"$mark"

  k=$((tokens / 1000))
  lk=$((limit / 1000))
  if [ "$(event_field hook_event_name)" = "UserPromptSubmit" ]; then
    printf '{"systemMessage":"%s","hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"%s"}}\n' \
      "Context ${k}k tokens > ${lk}k (${why}): every turn re-reads all of it. /compact or /clear at the plan's next milestone." \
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
  # Any git repo, profile or not (SPEC R26): a small task may run before
  # init, and a push there must still be asked.
  if [ -f "$PROFILE" ]; then
    hook_on halt_guard || exit 0
  else
    git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1 || exit 0
  fi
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
  # One line per ask (time, kind, branch; never the command, which may
  # hold a token), so how often the user is asked can be counted.
  # Without a profile nothing is written: a `.tientien/` folder would
  # switch the other hooks on.
  branch=$(git -C "$ROOT" symbolic-ref --short -q HEAD 2>/dev/null | tr -d '|') || branch=
  [ -f "$PROFILE" ] && mkdir -p "$ROOT/.tientien/state" &&
    printf '%s | %s | %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$kind" "${branch:--}" \
      >>"$ROOT/.tientien/state/halt-asks.log" || :
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"%s"}}\n' \
    "$(halt_reason "$kind")"
}

# Phrases that often open a correction of the agent (lower case, vi and en).
# A match only reminds the agent: whether it is a correction needs judgment.
CORRECTIONS='ý tôi là|ý của tôi là|ý mình là|không phải vậy|không phải thế|sai rồi|bạn sai|bạn nhầm|nhầm rồi|tôi đã nói|tôi đã bảo|chưa đúng|không đúng ý|làm lại|sao bạn lại|hoàn tác|tôi không yêu cầu|tôi không bảo|that'"'"'s not what|that is not what|not what i asked|not what i meant|i meant|i said|you were wrong|that'"'"'s wrong|revert|undo that|don'"'"'t do that|why did you'

# A failing done command appends one friction line (objective: the exit
# status); a message that may correct the agent gets a prefilled line to
# write (SPEC R24; plan v0.4.2 Q1 (c)). Registered in the project's
# settings, not in the plugin's hooks.json (R53).
log_check_failed() { # done command, exit code or ?, evidence
  mkdir -p "$ROOT/.tientien/state"
  [ -e "$file" ] || printf '# Friction log\n\nFormat: `- YYYY-MM-DD | signal | evidence | suspected rule (SPEC ID or file path)`\n\n' >"$file"
  printf '%s %s | check failed | `%s` exit %s: %s | -\n' - "$today" "$1" "$2" "$3" >>"$file"
}

# True when the event's command runs the done command: at its start or
# after `&&`, `;`, `|` or a new line, not merely quoting it (a grep, a
# probe of this hook: two false lines, measured 2026-12-21).
runs_done() { # done command
  rd_cmd=$(event_field command text)
  case $rd_cmd in
    "$1"* | *"&& $1"* | *"&&$1"* | *"; $1"* | *";$1"* | *"| $1"* | *"
$1"*) return 0 ;;
  esac
  return 1
}

friction() {
  [ -f "$PROFILE" ] || exit 0
  hook_on friction || exit 0
  file="$ROOT/.tientien/state/friction.md"
  today=$(date +%Y-%m-%d)
  case $(event_field hook_event_name) in
    PostToolUseFailure)
      done_cmd=$(profile_value done)
      [ -n "$done_cmd" ] || exit 0
      runs_done "$done_cmd" || exit 0
      error=$(event_field error text)
      code=$(printf '%s\n' "$error" | awk 'NR == 1 && /^Exit code [0-9]+/ { print $3 }')
      evidence=$(printf '%s\n' "$error" | awk '
        NR == 1 && /^Exit code/ { next }
        NF { last = $0 }
        /FAIL|[Ee]rror|failed/ && !/PASSED/ && picked < 3 { out = out (picked++ ? " / " : "") $0 }
        END { print (out != "" ? out : last) }' | one_line 200)
      log_check_failed "$done_cmd" "${code:-?}" "$evidence"
      ;;
    PostToolUse)
      # A pipe (`| tail`), `; echo exit=$?` or a redirect hides the exit
      # status, so the host reports success: 5 of 6 failing runs in this
      # repo's transcripts (measured 2026-12-21). Look for objective markers
      # in the output instead: "N failed", "N errors", "exit=N", "Found N
      # errors", a line starting FAIL/FAILED/ERROR (upper case only: "Error:"
      # and "ERROR-free" are not failures). The markers are ASCII,
      # so awk tolower() on a copy is safe; the original line is printed.
      done_cmd=$(profile_value done)
      [ -n "$done_cmd" ] || exit 0
      runs_done "$done_cmd" || exit 0
      found=$(printf '%s\n%s\n' "$(event_field stdout text)" "$(event_field stderr text)" | awk '
        { l = tolower($0); hit = 0 }
        l ~ /(^|[^0-9a-z])[1-9][0-9]* (failed|errors?)([^a-z]|$)/ { hit = 1 }
        l ~ /found [1-9][0-9]* errors?/ { hit = 1 }
        $0 ~ /^(FAIL|FAILED|ERROR)([:[:space:]]|$)/ { hit = 1 }
        match(l, /exit(ed)?( with)?( code| status)?[ =:]+[1-9][0-9]*/) {
          hit = 1; s = substr(l, RSTART, RLENGTH); sub(/.*[ =:]/, "", s); code = s
        }
        hit && picked < 3 { out = out (picked++ ? " / " : "") $0 }
        END { if (out != "") print (code != "" ? code : "?") " " out }')
      [ -n "$found" ] || exit 0
      log_check_failed "$done_cmd" "${found%% *}" "$(printf '%s\n' "${found#* }" | one_line 200)"
      ;;
    UserPromptSubmit)
      prompt=$(event_field prompt text)
      # Agent reports and host notifications arrive as prompts too; they
      # quote other text, so they are never the user correcting the agent.
      case $prompt in "<agent-message"*|"<task-notification"*|"[SYSTEM NOTIFICATION"*) exit 0 ;; esac
      # `tr`, not awk tolower(): in a Latin-1 locale tolower() rewrites the
      # bytes of UTF-8 letters such as "ý" (0xC3 -> 0xE3).
      hit=$(printf '%s\n' "$prompt" | tr 'A-Z' 'a-z' | sed 's/Ý/ý/g' | awk -v list="$CORRECTIONS" '
        { text = text " " $0 }
        END {
          n = split(list, p, "|")
          for (i = 1; i <= n; i++) if (index(text, p[i])) { print p[i]; exit }
        }')
      [ -n "$hit" ] || exit 0
      quote=$(printf '%s' "$prompt" | one_line 100)
      msg="Friction check: this message may correct you (it says \"$hit\"). If it does, append this line to .tientien/state/friction.md in this turn, naming the rule or file that failed: - $today | user corrected the agent | \"$quote\" | <SPEC ID or file path>. If it does not, ignore this."
      printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"%s"}}\n' \
        "$(printf '%s\n' "$msg" | json_text)"
      ;;
  esac
}

# Output filter (E6, project hook, SPEC R53): a test or build command is
# rewritten so its output goes to a log under .tientien/state/output/ and
# the agent reads a cut of it. PostToolUse cannot do this: a failing
# command fires PostToolUseFailure, which only adds context. The rewrite
# carries no permission decision, so the call still meets the user's
# permission rules. Commands it wraps: one that starts (after `cd DIR &&`)
# with the profile's done command or a runner below and chains nothing
# after it (`;`, `&&`, `||`, a new line), so a `cat` or a read beside the
# runner is never cut (eval smoke run 2026-12-23: a wrapped `cat file;
# pytest` cut the file the agent was reading).
RUNNERS='^(((uv|poetry) run|npx|bunx|pnpm exec)[[:space:]]+)?(pytest|py\.test|tox|nox|make|cargo|gradle|\./gradlew|mvn|jest|vitest|ruff|mypy|tsc|eslint|python[0-9.]* -m (pytest|unittest)|(npm|pnpm|yarn|bun) (test|run)|go (test|build|vet)|dotnet (test|build)|(ba)?sh [^[:space:]]*check\.sh|\./[^[:space:]]*check\.sh)([[:space:]]|$)'

output_filter() {
  [ -f "$PROFILE" ] || exit 0
  hook_on output_filter || exit 0
  [ "$(event_field tool_name)" = Bash ] || exit 0
  printf '%s' "$EVENT" | grep -q '"run_in_background"[ ]*:[ ]*true' && exit 0
  cmd=$(event_field command text)
  case $cmd in '' | *__tt_log*) exit 0 ;; esac
  rest=$(printf '%s\n' "$cmd" | sed -E \
    "s/^[[:space:]]*(cd[[:space:]]+(\"[^\"]*\"|'[^']*'|[^;&|[:space:]]+)[[:space:]]*&&[[:space:]]*)*//")
  case $rest in *';'* | *'&&'* | *'||'* | *'
'*) exit 0 ;; esac
  done_cmd=$(profile_value done)
  case $rest in
    "$done_cmd" | "$done_cmd "*) [ -n "$done_cmd" ] || exit 0 ;;
    *) printf '%s\n' "$rest" | grep -qE -- "$RUNNERS" || exit 0 ;;
  esac
  dir="$ROOT/.tientien/state/output"
  mkdir -p "$dir" || exit 0
  log="$dir/$(date +%Y%m%d-%H%M%S)-$$.log"
  # The command's JSON literal is kept as it arrived (never decoded and
  # encoded again), inside a subshell: an `exit` in it cannot skip the cut.
  # The new line before `)` closes a trailing comment or heredoc.
  # Both pieces are JSON string text: `\n`, `\"` stay escaped.
  hook=$(printf '%s' "$0" | tr '\\' '/')
  TT_PRE="__tt_log='$log'; ( "
  TT_POST="\\n) >\\\"\$__tt_log\\\" 2>&1; __tt_rc=\$?; sh '$hook' output-cut \\\"\$__tt_log\\\" </dev/null; (exit \$__tt_rc)"
  export TT_PRE TT_POST
  obj=$(printf '%s' "$EVENT" | LC_ALL=C awk '
    { text = text (NR > 1 ? "\n" : "") $0 }
    END {
      if (!match(text, /"tool_input"[ \t]*:[ \t]*\{/)) exit 1
      start = RSTART + RLENGTH - 1; n = length(text); depth = 0; str = 0
      for (i = start; i <= n; i++) {
        c = substr(text, i, 1)
        if (str) { if (c == "\\") i++; else if (c == "\"") str = 0; continue }
        if (c == "\"") str = 1
        else if (c == "{") depth++
        else if (c == "}" && --depth == 0) break
      }
      o = substr(text, start, i - start + 1)
      if (!match(o, /"command"[ \t]*:[ \t]*"/)) exit 1
      s = RSTART + RLENGTH; m = length(o)
      for (j = s; j <= m; j++) {
        c = substr(o, j, 1)
        if (c == "\\") { j++; continue }
        if (c == "\"") break
      }
      printf "%s%s%s%s%s", substr(o, 1, s - 1), ENVIRON["TT_PRE"], substr(o, s, j - s),
        ENVIRON["TT_POST"], substr(o, j)
    }') || exit 0
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":%s}}\n' "$obj"
}

# `sh tt_hook.sh output-cut LOG`, run by the rewritten command: a short log
# is printed whole and deleted; a long one is printed as its head, the
# lines in between that name a failure, and its tail, and kept (the last
# 20 logs) so the agent can read what was cut.
output_cut() {
  f=${1:-}
  [ -f "$f" ] || exit 0
  bytes=$(wc -c <"$f" | tr -d ' ')
  LC_ALL=C awk -v path="$f" -v bytes="$bytes" -v maxb=12288 -v maxl=200 \
    -v head=15 -v tail=60 -v keep=40 -v width=300 '
    # Cut a long line at a byte that does not split a UTF-8 character.
    function cut(s,   c) {
      if (length(s) <= width) return s
      s = substr(s, 1, width)
      while (s != "") {
        c = substr(s, length(s), 1)
        if (c >= "\200" && c < "\300") { s = substr(s, 1, length(s) - 1); continue }
        if (c >= "\300") s = substr(s, 1, length(s) - 1)
        break
      }
      return s " [line cut]"
    }
    { line[NR] = $0 }
    END {
      if (bytes + 0 <= maxb && NR <= maxl) {
        for (i = 1; i <= NR; i++) print line[i]
        exit 0
      }
      printf "[tt output-filter: %d lines, %d bytes. Full output: %s (read it for the lines not shown)]\n", NR, bytes, path
      if (NR <= head + tail) {
        for (i = 1; i <= NR; i++) print cut(line[i])
        exit 3
      }
      for (i = 1; i <= head; i++) print cut(line[i])
      shown = 0; more = 0
      for (i = head + 1; i <= NR - tail; i++) {
        # Not bare "assert": it matches source lines (`assertEqual`) that a
        # traceback quotes; AssertionError is caught by "error".
        if (tolower(line[i]) ~ /fail|error|traceback|exception|panic|fatal/) {
          if (shown < keep) { hits = hits "  " i ": " cut(line[i]) "\n"; shown++ } else more++
        }
      }
      printf "[... lines %d-%d not shown; %d of them name a failure, listed here%s]\n", head + 1, NR - tail, shown + more, more ? " (first " keep ")" : ""
      printf "%s", hits
      printf "[... last %d lines]\n", tail
      for (i = NR - tail + 1; i <= NR; i++) print cut(line[i])
      exit 3
    }' "$f"
  rc=$?
  if [ "$rc" -eq 3 ]; then
    dir=$(dirname "$f")
    ls -t "$dir" | tail -n +21 | while IFS= read -r old; do rm -f "$dir/$old"; done
  else
    rm -f "$f"
  fi
}

case ${1:-} in
  session-state) session_state ;;
  context-budget) context_budget ;;
  halt-guard) halt_guard ;;
  friction) friction ;;
  output-filter) output_filter ;;
  output-cut) output_cut "${2:-}" ;;
esac
exit 0
