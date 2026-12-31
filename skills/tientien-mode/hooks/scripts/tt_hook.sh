#!/bin/sh
# tientien-mode hooks (SPEC R26, R36): POSIX sh with awk, sed, tr and tail
# only, so no user needs Python, Node or uv. One file, no sourced helper:
# finding a sibling file from a Windows path in Git Bash is fragile.
#
#   sh tt_hook.sh session-state    SessionStart: mode, active plans, friction
#   sh tt_hook.sh context-budget   UserPromptSubmit: context too large, once
#                                  per crossing (Stop still answers)
#   sh tt_hook.sh halt-guard       PreToolUse on shell tools: ask before HALT
#                 halt-guard refuse  the same on a host that cannot ask
#   sh tt_hook.sh friction         PostToolUse(Failure), UserPromptSubmit:
#                                  record a failing done command, flag a
#                                  correction (project hook, SPEC R24, R53)
#
# The host's hook event JSON arrives on stdin. Silent outside projects with
# `.tientien/` (the halt guard runs in every folder, SPEC R26), and when the
# profile has `hooks:` with `<name>: off` (the halt guard: only the person's
# own `.tientien/profile.local.yaml`). The friction log is off until that
# personal file says `hooks: {friction: on}`. Errors
# go to `.tientien/state/hook.log`, never to the host.

case ${1:-} in why | *-why) EVENT= ;; *) EVENT=$(cat) ;; esac

# False when no word the halt guard looks for is in the event, so most shell
# commands end here, before any other process starts. Quotes, backslashes
# and backticks go first (`git pu""sh` is a push): the split removes them
# without a process. A line join or a carriage return, which the guard also
# reads through, always counts as a hit, and so does a tab. A new line before
# a word leaves an `n` in front of it (`\ngh`), so only its end is looked at.
may_halt() {
  case $EVENT in *'\\\n'* | *'`\n'* | *'\r'* | *'\t'*) return 0 ;; esac
  set -f
  IFS='\"'"'"'`'
  set -- $EVENT
  IFS=
  words="$*"
  unset IFS
  set +f
  case $words in
    *push* | *tag* | *merge* | *create* | *publish* | *upload*) return 0 ;;
    *pull* | *fetch* | *rebase* | *reset* | *cherry-pick* | *branch* | *update-ref* | *checkout*-*B* | *switch*-*C*) return 0 ;;
    *gh[!A-Za-z]* | *glab[!A-Za-z]* | *tea[!A-Za-z]*) return 0 ;;
  esac
  return 1
}
# git sets these for an alias in a linked worktree; they would win over `git -C`.
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE GIT_PREFIX

REFUSE=''
if [ "${1:-}" = halt-guard ]; then
  [ "${2:-}" != refuse ] || REFUSE=1
  may_halt || exit 0
fi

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

# field KEY [text]: the same answer in R. The event is split at its quotes
# without a process; event_field reads what that leaves in doubt (an escape
# other than `\\` in a path, an unusual layout, a long event).
field() { quick_field "$1" "${2:-}" || R=$(event_field "$1" "${2:-}"); }
quick_field() {
  R=
  [ "${#EVENT}" -le 20000 ] || return 1
  case $EVENT in *"$NL"*) return 1 ;; esac
  qf_key=$1 qf_mode=$2 qf_at=start
  set -f
  IFS='"'
  set -- $EVENT
  unset IFS
  set +f
  for qf in "$@"; do
    case $qf_at in
      start) qf_at=key ;; # the text before the first quote
      key) [ "$qf" != "$qf_key" ] || qf_at=colon ;;
      colon)
        case $qf in ':' | ': ') qf_at=value ;; *) return 1 ;; esac
        ;;
      value) qf_at=found && break ;;
    esac
  done
  case $qf_at in
    start | key) return 0 ;; # no such key
    found) ;;
    *) return 1 ;;
  esac
  case $qf in
    *\\) return 1 ;; # perhaps an escaped quote
    *\\*) [ "$qf_mode" != text ] && [ "${#qf}" -le 1000 ] || return 1 ;;
  esac
  while :; do
    case $qf in
      *\\\\*) R=$R${qf%%\\*} qf=${qf#*\\} ;;
      *\\*) return 1 ;;
      *) break ;;
    esac
    case $qf in \\*) R=$R/ qf=${qf#?} ;; *) return 1 ;; esac
  done
  R=$R$qf
}

NL='
'
R= # where field, look, own and count leave their answer, as in tt_check.sh
# R is $1 with every `\` as `/`.
slashes() {
  R=$1
  while :; do
    case $R in *\\*) R=${R%%\\*}/${R#*\\} ;; *) return 0 ;; esac
  done
}

R=${CLAUDE_PROJECT_DIR:-}
[ -n "$R" ] || field cwd
slashes "${R:-.}"
ROOT=$R
PROFILE="$ROOT/.tientien/profile.yaml"

# Sets UP to the nearest folder at or above $1 that holds a profile; stops
# at the top of a git repo, so another project's profile is never used.
find_up() {
  UP=$1
  while :; do
    [ -f "$UP/.tientien/profile.yaml" ] && return 0
    [ -e "$UP/.git" ] && return 1
    case $UP in */*) UP=${UP%/*} ;; *) return 1 ;; esac
  done
}

# The halt guard looks at the folder the command runs in (a subfolder, a
# worktree). The session's project decides which profile holds, also when it
# is a repo with none (UP then stops at its .git): a cloned repo the agent
# enters must not switch the guard off.
if [ "${1:-}" = halt-guard ]; then
  field cwd
  CWD=${R:-$ROOT}
  if find_up "$ROOT" || { [ ! -e "$UP/.git" ] && find_up "$CWD"; }; then
    ROOT=$UP
    PROFILE="$ROOT/.tientien/profile.yaml"
  fi
fi
# A session may start in a subfolder (D39). A folder with its own `.tientien/`
# stays the project, with a profile or without.
if [ "${1:-}" = session-state ] && [ ! -d "$ROOT/.tientien" ] && find_up "$ROOT"; then
  ROOT=$UP
  PROFILE="$ROOT/.tientien/profile.yaml"
fi
# Errors go to a temporary file, kept in hook.log only when there were any.
if [ -d "$ROOT/.tientien/state" ]; then
  ERRTMP="${TMPDIR:-/tmp}/tt_hook.$$"
  # Tried first: an `exec` that cannot write ends the script, and the halt
  # guard with it, so the command would run without a question (D43).
  if { true >"$ERRTMP"; } 2>/dev/null; then
    exec 2>"$ERRTMP"
    trap '[ -s "$ERRTMP" ] && cat "$ERRTMP" >>"$ROOT/.tientien/state/hook.log"; rm -f "$ERRTMP"' EXIT
  else
    exec 2>/dev/null
  fi
fi

# awk: how a line of the profile is read.
READ='
    function trim(s) { sub(/^[ \t]+/, "", s); sub(/[ \t]+$/, "", s); return s }
    function unq(s, q) {
      s = trim(s)
      q = substr(s, 1, 1)
      if ((q == "\"" || q == "\047") && length(s) >= 2 && substr(s, length(s), 1) == q)
        s = substr(s, 2, length(s) - 2)
      return s
    }
    function nocomment(s, i, c, q) {
      q = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q == "" && (c == "\"" || c == "\047")) q = c
        else if (q != "" && c == q) q = ""
        else if (q == "" && c == "#" && (i == 1 || substr(s, i - 1, 1) ~ /[ \t]/)) return substr(s, 1, i - 1)
      }
      return s
    }
    function cut(s, parts, i, c, q, n, fresh) {
      # split at the commas outside quotes; a quote opens only where an item
      # or a map value starts, so the one in `Don\047t` is a letter
      split("", parts); n = 1; q = ""; fresh = 1
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q != "") { if (c == q) q = "" }
        else if (c == ",") { n++; fresh = 1; continue }
        else if (fresh && (c == "\"" || c == "\047")) { q = c; fresh = 0 }
        else if (c == ":") fresh = 1
        else if (c !~ /[ \t]/) fresh = 0
        parts[n] = parts[n] c
      }
      left = q # a quote still open
      return n
    }
'
# profile_value KEY: a top-level `KEY: value` of the profile.
# profile_nested BLOCK KEY: a value inside a block, indented or `{a: 1}`.
# The same subset and rules as tt_check.sh's read_profile (quotes, comments).
profile_value() { profile_nested "$1" ""; }
profile_nested() {
  [ -f "$PROFILE" ] || return 0
  awk -v top="$1" -v want="$2" "$READ"'
    { sub(/\r$/, "") }
    /^[^ \t#]/ {
      inside = 0
      if (index($0, top ":") != 1) next
      rest = trim(substr(nocomment($0), length(top) + 2))
      if (want == "") { print unq(rest); exit }
      if (rest == "") { inside = 1; next }
      if (rest !~ /^\{.*\}$/) next
      n = cut(substr(rest, 2, length(rest) - 2), part)
      for (i = 1; i <= n; i++) {
        k = index(part[i], ":")
        if (k && unq(substr(part[i], 1, k - 1)) == want) { print unq(substr(part[i], k + 1)); exit }
      }
      next
    }
    inside {
      line = trim($0)
      if (index(line, want ":") == 1) { print unq(nocomment(substr(line, length(want) + 2))); exit }
    }' "$PROFILE"
}

# look BLOCK KEY (KEY empty: a top-level key): the same answer in R, without a
# process when the value holds no quote, comment, map or tab. own: the same
# from the person's own file.
look() { quick_value "$1" "$2" || R=$(profile_nested "$1" "$2"); }
own() {
  shared=$PROFILE
  PROFILE="$ROOT/.tientien/profile.local.yaml"
  look "$1" "$2"
  PROFILE=$shared
}
quick_value() {
  R=
  [ -f "$PROFILE" ] || return 0
  [ -r "$PROFILE" ] || return 1
  inside=
  while IFS= read -r line || [ -n "$line" ]; do
    case $line in
      *[[:cntrl:]]*) return 1 ;; # a tab, or a line that ends in CRLF
      '' | '#'*) continue ;;
      ' '*)
        [ -n "$inside" ] || continue
        line=${line#"${line%%[! ]*}"}
        case $line in "$2:"*) line=${line#"$2:"} ;; *) continue ;; esac
        ;;
      "$1:"*)
        inside=
        line=${line#"$1:"}
        case $line in
          *[\"\'#{]*) return 1 ;;
          *[!\ ]*) [ -z "$2" ] || continue ;;
          *) [ -z "$2" ] || { inside=1 && continue; } ;;
        esac
        ;;
      *) inside= && continue ;;
    esac
    case $line in *[\"\'#]*) return 1 ;; esac
    line=${line#"${line%%[! ]*}"}
    R=${line%"${line##*[! ]}"}
    return 0
  done <"$PROFILE"
}

# False only when the profile's `hooks:` block sets `<name>: off`.
hook_on() {
  look hooks "$1"
  case $R in off | false | no) return 1 ;; esac
  return 0
}

# personal BLOCK KEY (KEY empty: a top-level key): the person's own value in
# `.tientien/profile.local.yaml`, which wins over the profile's (SPEC R37).
personal() { (PROFILE="$ROOT/.tientien/profile.local.yaml" && profile_nested "$1" "$2"); }

# True when git shows that a file of `.tientien/` ($1; the personal file or
# the friction log) is not part of the repo; else WHY
# says what is in the way (SPEC R26). A clone can bring a committed file of
# that name, so any doubt keeps the guard on. The names git lists are not
# enough: on Windows and macOS a file committed under another spelling
# (`.TIENTIEN`, `TIENTI~1`, a ligature) lands at the same place. So each
# tracked path that could be a spelling of it is compared as a file (`-ef`),
# and git is asked from the folder that holds `.git`, which no commit can
# contain; a bare repo hidden in the project then never answers.
is_untracked() {
  mine=$ROOT/.tientien/$1
  WHY='it, or a folder it is in, is a link or a repo of its own'
  [ ! -L "$mine" ] && [ ! -L "${mine%/*}" ] && [ ! -L "$ROOT/.tientien" ] &&
    [ ! -e "$ROOT/.tientien/.git" ] && [ ! -e "${mine%/*}/.git" ] || return 1
  WHY='there is no git repo to show that the file is yours'
  base=$(cd -P "$ROOT" 2>/dev/null && pwd -P) || return 1
  top=$base
  while [ ! -e "$top/.git" ]; do
    case $top in */*) top=${top%/*} ;; *) return 1 ;; esac
  done
  WHY=''
  [ -e "$mine" ] || return 0 # nothing there to have come with a clone
  WHY='git did not answer'
  [ "$mine" -ef "$mine" ] || return 1 # this sh cannot compare files
  names=$({ git -c core.fsmonitor=false -c core.quotePath=false -C "$top" ls-files 2>/dev/null || echo '"'; } |
    LC_ALL=C awk -F/ -v rel="${base#"$top"}" -v file="$1" '
      BEGIN {
        depth = split(rel, part, "/") + (rel == "") + split(file, part, "/")
        file = part[split(file, part, "/")]
      }
      $0 == "\"" { print; exit }
      NF == depth && (tolower($NF) == file || /~/ || /[^ -~]/ || /^"/) {
        if (++n > 500) { print "\""; exit }
        print
      }')
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    case $name in '"'*) return 1 ;; esac
    WHY='git tracks it; `git rm --cached` it and ignore it'
    [ ! "$top/$name" -ef "$mine" ] || return 1
  done <<EOF
$names
EOF
  WHY=''
}

# True when the personal file holds none of the slips tt_check.sh's
# read_profile stops at.
personal_reads() {
  [ -z "$reads" ] || return "$reads"
  personal_scan
  reads=$?
  return "$reads"
}
reads='' # its answer, once known
personal_scan() {
  awk "$READ"'
    function slip() { bad = 1; exit }
    function flow(v, n, i, part) {
      if (v !~ /^[[{]/) return
      if (v !~ /^\[.*\]$/ && v !~ /^[{].*[}]$/) slip()
      if (trim(substr(v, 2, length(v) - 2)) == "") return
      n = cut(substr(v, 2, length(v) - 2), part)
      if (left != "") slip()
      for (i = 1; i <= n && v ~ /^[{]/; i++)
        if (trim(part[i]) !~ /^[^:]+:[ \t]*([^[{ \t]|$)/) slip()
    }
    { sub(/\r$/, ""); line = trim(nocomment($0)) }
    line == "" { next }
    /^[^ \t]/ && !(kind != "" && line ~ /^-([ \t]|$)/) {
      if (!match(line, /^[A-Za-z_][A-Za-z0-9_-]*:/)) slip()
      v = trim(substr(line, RLENGTH + 1))
      kind = v == "" ? "open" : ""
      flow(v)
      next
    }
    {
      item = line ~ /^-( |$)/ ? "list" : "map"
      if (kind == "" || (kind != "open" && kind != item)) slip()
      kind = item
      if (item == "list") { if (trim(substr(line, 2)) ~ /^[[{]/) slip(); next }
      if (!match(line, /^[A-Za-z0-9_.-]+:/)) slip()
      v = trim(substr(line, RLENGTH + 1))
      if (v == "") slip()
      flow(v)
    }
    END { exit bad }' "$ROOT/.tientien/profile.local.yaml"
}

# True when the person switched the halt guard off: their own file says so and
# holds no syntax slip. Else WHY says why an `off` there has no effect.
guard_off() {
  WHY=''
  [ -f "$ROOT/.tientien/profile.local.yaml" ] || return 1
  # The strict reader, not `own`: this switch ends the questions.
  case $(personal hooks halt_guard) in off | false | no) ;; *) return 1 ;; esac
  WHY='the personal file has a syntax slip'
  personal_reads && is_untracked profile.local.yaml
}

# The friction log quotes commands and messages, so only the person turns it
# on, in their own file (SPEC R24). friction_wanted reads that switch and starts
# no git; friction_on is also true to "private": git does not have the log and
# would not take it. Else WHY says why an `on` has no effect.
friction_wanted() {
  own hooks friction
  case $R in on | true | yes) return 0 ;; esac
  return 1
}
friction_on() {
  WHY=''
  friction_wanted || return 1
  WHY='the personal file has a syntax slip'
  personal_reads && log_private
}
log_private() {
  if ! is_untracked state/friction.md; then
    # Outside a git repo there is nothing to commit it to.
    case $WHY in 'there is no git'*) WHY='' && return 0 ;; esac
    return 1
  fi
  WHY='git does not ignore it; put `/state/*` in .tientien/.gitignore and remove a line with `!` that names friction.md'
  # From the folder that holds `.git`, like is_untracked (which set top, base).
  log=${base#"$top"}/.tientien/state/friction.md
  git -c core.fsmonitor=false -C "$top" check-ignore -q -- "${log#/}" 2>/dev/null || return 1
  WHY=''
}

# A token count: digits, `_` or `,` allowed, optional k or m suffix. R is
# empty for 0 or an unreadable count, which then counts as unset.
count() {
  R=
  v=$1
  while :; do
    case $v in *[_,]*) v=${v%%[_,]*}${v#*[_,]} ;; *) break ;; esac
  done
  mult=1
  case $v in
    *k | *K) mult=1000 v=${v%?} ;;
    *m | *M) mult=1000000 v=${v%?} ;;
  esac
  case $v in '' | *[!0-9]*) return 0 ;; esac
  # A leading 0 would make the shell read the number as octal.
  while [ "${#v}" -gt 1 ] && [ "${v#0}" != "$v" ]; do v=${v#0}; done
  [ "$v" = 0 ] || R=$((v * mult))
}

# Lines on stdin -> one JSON string body (escaped, joined with \n). Other
# control characters are dropped: JSON forbids them raw.
json_text() {
  LC_ALL=C awk '
    NR > 1 { printf "\\n" }
    {
      gsub(/[\001-\010\013-\037]/, "")
      gsub(/[\\"]/, "\\\\&")
      gsub(/\t/, "\\t")
      printf "%s", $0
    }'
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

current_mode() { # in R
  R=
  if [ -f "$ROOT/.tientien/state/mode" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
      case $line in
        *[![:lower:]]*) R=$(tr -d ' \t\r\n' <"$ROOT/.tientien/state/mode") && break ;;
      esac
      R=$R$line
    done <"$ROOT/.tientien/state/mode"
  fi
  case $R in solo | team) return ;; esac
  look mode ""
  case $R in solo | team) ;; *) R=solo ;; esac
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

# The person's own settings in effect, on one line; nothing when none is.
personal_line() {
  [ -f "$ROOT/.tientien/profile.local.yaml" ] || return 0
  settings=''
  # One short word: a committed file must not put a sentence in the session.
  own language chat
  v=$R
  case $v in
    '' | *[!A-Za-z-]* | ????????????????????*) ;;
    *) settings="language.chat=$v" ;;
  esac
  own explain_level ""
  v=$R
  case $v in fresher | junior | senior) settings="$settings, explain_level=$v" ;; esac
  for key in context_window context_budget; do
    own "$key" ""
    val=$R
    count "$val"
    [ -z "$R" ] || settings="$settings, $key=$val"
  done
  ! guard_off || settings="$settings, hooks.halt_guard=off"
  ! friction_on || settings="$settings, hooks.friction=on"
  [ -z "$settings" ] || printf -- '- personal settings (.tientien/profile.local.yaml): %s\n' "${settings#, }"
  if ! personal_reads; then
    printf -- '- .tientien/profile.local.yaml has a syntax slip, so a switch in it may not count; tt_check.sh names the line\n'
    return 0
  fi
  own hooks friction
  case $R in
    '' | off | false | no) ;;
    on | true | yes) friction_on || printf -- '- friction log: `friction: on` has no effect: %s\n' "$WHY" ;;
    *) printf -- '- friction log: off, because `hooks.friction` is neither `on` nor `off`\n' ;;
  esac
}

# Why an `off` in the personal file has no effect, or that git tracks the
# file; nothing when all is well. tt_check.sh prints it, so the two agree.
guard_why() {
  if ! guard_off && [ -n "$WHY" ]; then
    printf '`halt_guard: off` has no effect: %s\n' "$WHY"
  elif ! is_untracked profile.local.yaml; then
    case $WHY in 'git tracks'*) printf '%s\n' "$WHY" ;; esac
  fi
}

# Why the friction log is not private or an `on` has no effect; nothing when
# all is well or there is no log. For tt_check.sh, like guard_why.
friction_why() {
  if friction_wanted; then
    friction_on && return 0
    set -- '`friction: on` has no effect: '
  else
    [ -e "$ROOT/.tientien/state/friction.md" ] || return 0
    log_private && return 0
    set -- 'it quotes commands and messages, but '
  fi
  case $WHY in 'git tracks'*) WHY="$WHY; the next pull then deletes a teammate's copy" ;; esac
  printf '%s%s\n' "$1" "$WHY"
}

session_state() {
  [ -d "$ROOT/.tientien" ] || exit 0
  hook_on session_state || exit 0
  look plans ""
  plans=${R:-docs/plans/active}
  case $plans in /* | ?:*) dir=$plans ;; *) dir="$ROOT/$plans" ;; esac
  current_mode
  text="tientien-mode state at session start:
- mode: $R"
  if [ -f "$PROFILE" ]; then
    look done ""
    case $R in
      '' | '<'*) text="$text
- no project check: the profile's \`done\` is empty; run what proves the task and say \`no project check\` in the report" ;;
    esac
  fi
  settings=''
  [ ! -f "$ROOT/.tientien/profile.local.yaml" ] || settings=$(personal_line)
  [ -z "$settings" ] || text="$text
$settings"
  for plan in "$dir"/*.md; do
    [ -f "$plan" ] || continue
    name=${plan##*/}
    case $name in [Rr][Ee][Aa][Dd][Mm][Ee].[Mm][Dd]) continue ;; esac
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
  # Who leads (SPEC R14): tt_lead.sh knows; without it, no line.
  slashes "$0"
  lead="${R%/*}/../../scripts/tt_lead.sh"
  if [ -f "$lead" ]; then
    field session_id
    case $R in *[!A-Za-z0-9._-]*) R= ;; esac
    session=$R
    if [ -n "$session" ]; then
      said=$(sh "$lead" show --root "$ROOT" --session "$session" 2>/dev/null)
    else
      said=$(sh "$lead" show --root "$ROOT" 2>/dev/null)
    fi
    case $said in
      'tt-lead: another'*) said="${said#tt-lead: }; ask the user before your first write" ;;
      *) said=${said#tt-lead: } ;;
    esac
    [ -z "$said" ] || text="$text
- lead: $said${session:+ (this session: $session)}"
  fi
  friction="$ROOT/.tientien/state/friction.md"
  if [ -f "$friction" ] && friction_on; then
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
  field transcript_path
  transcript=$R
  [ -n "$transcript" ] && [ -f "$transcript" ] || exit 0
  tokens=$(context_tokens "$transcript")
  [ -n "$tokens" ] || exit 0

  own context_window "" && count "$R"
  [ -n "$R" ] || { look context_window "" && count "$R"; }
  [ -n "$R" ] || count "${CLAUDE_CODE_MAX_CONTEXT_TOKENS:-}"
  window=${R:-200000}
  own context_budget "" && count "$R"
  [ -n "$R" ] || { look context_budget "" && count "$R"; }
  limit=$R
  if [ -n "$limit" ]; then
    why="profile context_budget"
  else
    limit=$((window * 40 / 100))
    why="40 % of a $((window / 1000))k window"
  fi
  [ "$limit" -gt 0 ] || limit=1 # 40 % of a window of 1 or 2 tokens
  # Warn once per crossing (AU18): band 1 past the limit, 2 past twice it,
  # remembered per session; under the limit (after /compact) resets it.
  band=$((tokens / limit))
  mark="$ROOT/.tientien/state/context-budget.last"
  field session_id
  session=$R
  last=0
  if [ -f "$mark" ]; then
    read -r s b <"$mark" || :
    [ "$s" = "$session" ] && count "$b" && last=$R
  fi
  [ "$band" -le "${last:-0}" ] && [ "$band" -gt 0 ] && exit 0
  if [ "$band" -eq 0 ]; then
    [ "${last:-0}" -gt 0 ] && printf '%s 0\n' "$session" >"$mark"
    exit 0
  fi
  { [ -d "$ROOT/.tientien/state" ] || mkdir -p "$ROOT/.tientien/state"; } && printf '%s %s\n' "$session" "$band" >"$mark"

  k=$((tokens / 1000))
  lk=$((limit / 1000))
  field hook_event_name
  if [ "$R" = "UserPromptSubmit" ]; then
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
# and backticks are read as commands. Shell keywords (`then`, `do`), wrapper
# commands with their options (`timeout -k 5 60`) and comments are skipped, and
# lines ending in a backslash (PowerShell: a backtick) are joined. PowerShell
# text is read by its own rules: here-strings, `<# #>`, `$x = <command>`, a
# backslash that is only a character. Redirects are dropped. When the
# only guarded command is a merge, prints instead what decides its branch,
# one per line, tab-separated, in order (lands_on_default reads it):
#   switch <1 when it creates the branch, else 0> <branch or -> <folder>
#   merge 0 - <folder>
# Not seen: aliases, scripts, text piped or passed to a shell (`echo ... | sh`,
# `iex`, `ssh`, `find -exec`, `Start-Process`), a command or branch named by a
# variable, and connector (MCP) tools. A branch switch or `cd` counts as done
# even where it would fail (`git checkout x || git merge y`) or ends with its
# pipe or background job (`cd x | true`).
halt_kind() {
  # The C locale: bytes, so substr() does not walk multibyte text.
  printf '%s' "$EVENT" | LC_ALL=C awk -v q="'" -v both="$REFUSE" '
    # Which shell reads the text: its escape character differs.
    function set_shell(ps) { powershell = ps; ESC = ps ? "`" : "\\" }

    # Fills ch with the characters of s, returns how many. In chunks: a
    # substr() far into a long text is slow in some awks, and hooks.json
    # gives the hook 10 s.
    function chars(s, ch,   n, p, j, part) {
      n = length(s)
      for (p = 0; p < n; p += 500) {
        part = substr(s, p + 1, 500)
        for (j = 1; j <= 500 && p + j <= n; j++) ch[p + j] = substr(part, j, 1)
      }
      return n
    }

    # Reads a heredoc delimiter that starts at i into DELIM (STRIP: `<<-`).
    function heredoc(ch, n, i,   c) {
      STRIP = 0; DELIM = ""
      if (ch[i] == "-") { STRIP = 1; i++ }
      while (ch[i] ~ /^[ \t]$/) i++
      while (i <= n && ch[i] !~ /[ \t\n;&|<>()]/) {
        c = ch[i++]
        if (c != q && c != "\"" && c != "\\") DELIM = DELIM c
      }
      return i
    }

    # The index after the heredoc bodies that start at i. pend: one line per
    # body, <STRIP><delimiter>.
    function skip_bodies(ch, n, i, pend,   d, nd, x, line) {
      nd = split(pend, d, "\n") - 1
      for (x = 1; x <= nd; x++)
        while (i <= n) {
          if (substr(d[x], 1, 1) == "1") while (ch[i] == "\t") i++
          line = ""
          while (i <= n && ch[i] != "\n") line = line ch[i++]
          i++
          if (line == substr(d[x], 2)) break
        }
      return i
    }

    # End of the substitution starting at i ($( or a backtick); its text in
    # SUBST. A parenthesis in quotes, a comment or a heredoc does not count.
    function subst_end(cmd, ch, n, i,   k, d, c, inq, pend) {
      if (ch[i] == "`") {
        for (k = i + 1; k <= n && ch[k] != "`"; k++) if (ch[k] == "\\") k++
        SUBST = substr(cmd, i + 1, k - i - 1)
        return k
      }
      d = 0; inq = ""; pend = ""
      for (k = i + 1; k <= n; k++) {
        c = ch[k]
        if (inq == q) { if (c == q) inq = ""; continue }
        if (inq == "$") { if (c == "\\") k++; else if (c == q) inq = ""; continue }
        if (c == ESC) { k++; continue }
        if (powershell && inq == "" && c == "@" && (ch[k + 1] == q || ch[k + 1] == "\"") && ch[k + 2] == "\n") { # a here-string
          c = ch[k + 1]
          for (k += 2; k <= n; k++) if (ch[k] == "\n" && ch[k + 1] == c && ch[k + 2] == "@") break
          k += 2
          continue
        }
        if (inq == "\"") {
          if (c == "\"") inq = ""
          else if (c == "$" && ch[k + 1] == "(") k = subst_end(cmd, ch, n, k)
          continue
        }
        if (c == "$" && ch[k + 1] == q && !powershell) { inq = "$"; k++; continue }
        if (c == q || c == "\"") { inq = c; continue }
        if (c == "#" && ch[k - 1] ~ /[ \t\n;(|&]/) {
          while (k < n && ch[k + 1] != "\n") k++
          continue
        }
        if (c == "<" && ch[k + 1] == "<" && !powershell) {
          if (ch[k + 2] == "<") { k += 2; continue }
          k = heredoc(ch, n, k + 2) - 1
          if (DELIM != "") pend = pend STRIP DELIM "\n"
          continue
        }
        if (c == "\n" && pend != "") { k = skip_bodies(ch, n, k + 1, pend) - 1; pend = ""; continue }
        if (c == "(") d++
        else if (c == ")" && --d == 0) break
      }
      SUBST = substr(cmd, i + 2, k - i - 2)
      return k
    }

    # The program a word names: no folder, no .exe, lower case.
    function program(w) {
      w = tolower(w)
      sub(/.*[\/\\]/, "", w)
      sub(/\.exe$/, "", w)
      return w
    }

    # Words an option of a wrapper takes: 2 when its value is the next word.
    # `letters`: the short options with a value (`-n 5`; `-n5` holds it).
    function width(opt, letters,   k) {
      if (opt ~ /^--/) return (opt ~ /^--(signal|kill-after|adjustment|unset|chdir|user|group|max-args|max-procs|max-lines|max-chars|arg-file|delimiter|input|output|error|format)$/) ? 2 : 1
      for (k = 2; k <= length(opt); k++)
        if (index(letters, substr(opt, k, 1))) return (k == length(opt)) ? 2 : 1
      return 1
    }

    # Folder d as seen from base.
    function from(base, d) {
      gsub(/\\/, "/", d)
      return (d ~ /^([\/~]|[A-Za-z]:)/ || base == ".") ? d : base "/" d
    }

    # The branch `git switch` or `git checkout` (at t[j]) moves to, logged.
    # A detached HEAD is on no branch: the name cannot be one.
    function log_switch(t, nt, j, dir,   a, name, fresh, words, track, reset) {
      for (a = j + 1; a <= nt; a++) {
        if (t[a] == "--") return # files follow
        if (t[a] ~ /^(-d|--detach)$/) { fresh = 1; name = "(detached)"; break }
        if (t[a] ~ /^(-[a-zA-Z]*[bBcC]|--create|--force-create|--orphan)$/) { fresh = 1; reset = (t[a] ~ /[BC]$|force/); name = t[++a]; break }
        if (t[a] ~ /^-[bBcC]./) { fresh = 1; reset = (t[a] ~ /^-[BC]/); name = substr(t[a], 3); break }
        if (t[a] ~ /^(-t|--track)/) track = 1
        if (t[a] ~ /^-./) continue
        name = t[a]; words++
      }
      if (name == "" || (!fresh && words != 1)) return # `checkout <branch> <file>`
      if (reset) log_set(name, (a < nt && t[a + 1] !~ /^-/) ? t[a + 1] : "", dir)
      if (track && !fresh) { fresh = 1; sub(/^[^\/]*\//, "", name) }
      LOG = LOG "switch\t" (fresh + 0) "\t" name "\t" dir "\n"
    }

    # Logs that the branch checked out takes commits of rev (op take or pull;
    # sure: ask also when git cannot find rev, else it may be a file), and
    # that branch dst is set to rev. The shell part looks both up.
    function log_take(op, rev, sure, dir) { MOVES = 1; LOG = LOG op "\t" (sure + 0) "\t" rev "\t" dir "\n" }
    function log_set(dst, rev, dir) {
      sub(/^\+/, "", dst); sub(/^refs\/heads\//, "", dst)
      if (dst != "") { MOVES = 1; LOG = LOG "set\t1\t" dst "|" (rev == "" ? "HEAD" : rev) "\t" dir "\n" }
    }

    # The words of t from j on that are no option into A[1..], returns how
    # many. `valued`: options, between spaces, whose value is the next word.
    function plain(t, nt, j, valued, A,   a, n) {
      n = 0
      for (a = j; a <= nt; a++) {
        if (t[a] == "--") { while (++a <= nt) A[++n] = t[a]; break }
        if (index(valued, " " t[a] " ")) { a++; continue }
        if (t[a] ~ /^-./) continue
        A[++n] = t[a]
      }
      return n
    }

    # git commands besides merge that can bring commits of another branch onto
    # the default one (D36), sc at t[j].
    function log_moves(t, nt, j, sc, dir,   a, n, A, p, remote, src, onto, force, mode) {
      for (a = j + 1; a <= nt; a++)
        if (t[a] ~ /^--(abort|continue|quit|skip|edit-todo|show-current-patch)$/) return
      if (sc == "pull" || sc == "fetch") {
        n = plain(t, nt, j + 1, " -s --strategy -X --strategy-option --depth --deepen -o --server-option -j --jobs ", A)
        remote = (A[1] == ".") ? "" : A[1] "/"
        for (a = 2; a <= n; a++) {
          p = index(A[a], ":")
          src = p ? substr(A[a], 1, p - 1) : A[a]
          sub(/^\+/, "", src); sub(/^refs\/heads\//, "", src)
          if (p && !(remote != "" && src == substr(A[a], p + 1))) log_set(substr(A[a], p + 1), remote src, dir)
          if (sc == "pull") log_take("pull", remote src, 1, dir)
        }
      } else if (sc == "rebase") {
        onto = ""
        for (a = j + 1; a <= nt; a++) {
          if (t[a] == "--onto") onto = t[a + 1]
          if (t[a] ~ /^--onto=/) onto = substr(t[a], 8)
        }
        n = plain(t, nt, j + 1, " --onto -x --exec -s --strategy -X --strategy-option -C ", A)
        if (n > 1) LOG = LOG "switch\t0\t" A[2] "\t" dir "\n"
        if (onto == "" && n) onto = A[1]
        if (onto != "") log_take("take", onto, 1, dir)
      } else if (sc == "reset") {
        mode = 0
        for (a = j + 1; a <= nt; a++) {
          if ((t[a] == "--" && a < nt) || t[a] ~ /^(-p|--patch|--pathspec-from-file)/) return
          if (t[a] ~ /^--(hard|soft|mixed|keep|merge)$/) mode = 1
        }
        if (plain(t, nt, j + 1, " ", A) == 1) log_take("take", A[1], mode, dir)
      } else if (sc == "cherry-pick") {
        for (a = j + 1; a <= nt; a++) if (t[a] ~ /^(-n|--no-commit)$/) return
        n = plain(t, nt, j + 1, " -m --mainline -X --strategy-option --strategy ", A)
        for (a = 1; a <= n; a++) { sub(/^.*\.\./, "", A[a]); log_take("take", A[a], 1, dir) }
      } else if (sc == "branch") {
        force = 0; mode = 0
        for (a = j + 1; a <= nt; a++) {
          if (t[a] ~ /^(--force|-[a-zA-Z]*f[a-zA-Z]*)$/) force = 1
          if (t[a] ~ /^(--move|--copy|-[a-zA-Z]*[mMcC][a-zA-Z]*)$/) mode = 1
          if (t[a] ~ /^(--delete|-[a-zA-Z]*[dD][a-zA-Z]*)$/) return
        }
        n = plain(t, nt, j + 1, " -u --set-upstream-to --sort --format --points-at --contains --no-contains --merged --no-merged ", A)
        if (mode && n) log_set(A[n], n > 1 ? A[1] : "", dir)
        else if (force && n) log_set(A[1], n > 1 ? A[2] : "", dir)
      } else if (sc == "update-ref") {
        for (a = j + 1; a <= nt; a++) if (t[a] ~ /^(-d|--stdin)$/) return
        n = plain(t, nt, j + 1, " -m ", A)
        if (n > 1 && A[1] ~ /^refs\/heads\//) log_set(A[1], A[2], dir)
      }
    }

    # True when `api` at t[j] (gh, glab) changes something. A query read from a
    # file cannot be seen, so it counts.
    function api_writes(t, nt, j,   a, method, body, graphql, change) {
      method = ""; body = 0; graphql = 0; change = 0
      for (a = j + 1; a <= nt; a++) {
        if (t[a] == "-X" || t[a] == "--method") { method = t[++a]; continue }
        if (t[a] ~ /^-i?X./) { method = t[a]; sub(/^-i?X/, "", method); continue }
        if (t[a] ~ /^--method=/) { method = substr(t[a], 10); continue }
        if (t[a] ~ /^(-[fF]|--(field|raw-field|input|form))/) body = 1
        if (t[a] ~ /^--input/ || t[a] ~ /(^|[^A-Za-z])mutation([^A-Za-z]|$)/ || t[a] ~ /query=@/) change = 1
        if (t[a] == "graphql") graphql = 1
      }
      if (graphql) return change
      return (method != "") ? (toupper(method) !~ /^(GET|HEAD)$/) : body
    }

    # What gh, glab or tea (w, at t[j]) changes for others, or "".
    function forge(t, nt, j, w,   n, A, w1, w2) {
      n = plain(t, nt, j + 1, " -R --repo -r --remote -l --login ", A)
      w1 = A[1]; w2 = (n > 1) ? A[2] : ""
      if (w2 == "board") w2 = (n > 2) ? A[3] : ""
      if (t[nt] == "--help") return ""
      if (w1 == "api") {
        for (n = j; t[n] != "api"; n++) continue
        return api_writes(t, nt, n) ? "api write" : ""
      }
      if (w != "gh") {
        if (w1 !~ /^(mrs?|prs?|pulls?|issues?|releases?|repos?|project|snippet|ci|incident)$/) return ""
        return (w2 ~ /^([0-9]*|list|ls|view|show|diff|checkout|checks|status|clone|download|get|trace|lint|search|contributors)$/) ? "" : "forge write"
      }
      if (w1 == "co") return ""
      if (w2 == "new") w2 = "create" # the same command to gh
      if (w1 == "pr") {
        if (w2 ~ /^(create|merge)$/) return "pr " w2
        if (w2 ~ /^(review|comment|ready|close|reopen|edit|lock|unlock|update-branch|revert)$/) return "pr write"
      }
      if (w1 == "issue" && w2 ~ /^(create|comment|close|reopen|edit|delete|transfer|lock|unlock|pin|unpin|develop)$/) return "issue write"
      if (w1 == "release") {
        if (w2 == "create") return "release create"
        if (w2 ~ /^(edit|delete|upload|delete-asset)$/) return "release write"
      }
      if (w1 == "repo" && w2 ~ /^(create|delete|edit|rename|archive|unarchive|fork|sync)$/) return "repo write"
      if (w1 == "gist" && w2 ~ /^(create|edit|delete|rename)$/) return "gist write"
      if (w1 == "workflow" && w2 == "run") return "workflow run"
      return ""
    }

    # True when w (at t[j]) sends a package or an image to a registry.
    function publishes(t, nt, j, w,   a, n, A) {
      for (a = j + 1; a <= nt; a++) {
        if (t[a] ~ /^--dry-run(=true)?$/) return 0
        if (t[a] == "--push" && w ~ /^(docker|podman|nerdctl)$/) return 1
      }
      n = plain(t, nt, j + 1, " -w --workspace --prefix -C --dir --cwd -F --filter --registry --tag --access --otp --config -H --host --context --directory --project ", A)
      if (n && A[1] ~ /^\+/) { A[1] = A[2]; A[2] = A[3] } # cargo +nightly
      if (w == "yarn") for (a = 2; a <= n; a++) if (A[a - 1] == "npm" && A[a] == "publish") return 1
      if (w ~ /^(lerna|npm|pnpm|yarn|bun|uv|poetry|cargo|hatch|flit|pdm)$/) return n && A[1] == "publish"
      if (w == "twine") return n && A[1] == "upload"
      if (w ~ /^(gem|docker|podman|nerdctl|helm|nuget)$/) return n && (A[1] == "push" || (n > 1 && A[1] ~ /^(image|compose|manifest)$/ && A[2] == "push"))
      if (w == "dotnet") return n > 1 && A[1] == "nuget" && A[2] == "push"
      return 0
    }

    # Words a to nt as one script, read by PowerShell (ps) or a POSIX shell.
    function scan_rest(t, a, nt, depth, ps,   script, was, r) {
      script = ""
      for (; a <= nt; a++) script = script " " t[a]
      was = powershell
      set_shell(ps)
      r = scan(script, depth + 1)
      set_shell(was)
      return r
    }

    # One simple command, its words in t[1..nt].
    function check(t, nt, depth,   j, w, a, sc, listing, stop, w1, w2, dir) {
      # Redirects (scan marks them \036) are not words of the command:
      # `2>&1`, `>f`, `> f`.
      j = 0
      for (a = 1; a <= nt; a++) {
        if (t[a] ~ /^\036[0-9*]*(>>?|<|[<>]+&)$/) a++
        else if (t[a] !~ /^\036/) t[++j] = t[a]
      }
      nt = j; j = 1
      while (j <= nt) {
        if (t[j] ~ /^[A-Za-z_][A-Za-z0-9_]*=/ || t[j] ~ /^(!|if|then|elif|else|while|until|do)$/) { j++; continue }
        if (powershell && t[j] ~ /^(\[[^]]*\])?\$[A-Za-z_][A-Za-z0-9_:.]*(\+?=|$)/) { # $x = <command>
          if (t[j] !~ /=/ && (j == nt || t[++j] !~ /^\+?=/)) return ""
          sub(/^[^=]*=/, "", t[j])
          if (t[j] == "") j++
          continue
        }
        w = program(t[j])
        if (!(w in WRAP)) break
        j++
        while (j <= nt && t[j] ~ /^-/) {
          if (t[j] == "--") { j++; break }
          if (w == "command" && t[j] ~ /^-p?[vV]/) return "" # only looks it up
          j += width(t[j], WRAP[w])
        }
        if (w == "timeout") j++ # the duration
      }
      if (j > nt) return ""
      # Runners: the command is what they run.
      if (w ~ /^(python[0-9.]*|py)$/ && t[j + 1] == "-m") { j += 2; w = program(t[j]) }
      else if (w ~ /^(npx|uvx|bunx)$/ || (w ~ /^(uv|poetry|pipx|hatch|pdm)$/ && t[j + 1] == "run")) {
        j += (w ~ /x$/ && w != "pipx") ? 1 : 2
        while (j <= nt && t[j] ~ /^-/) j++
        w = program(t[j])
      }
      if (j > nt) return ""
      if (w ~ /^(sh|bash|zsh|dash|ksh)$/) {
        for (a = j + 1; a < nt; a++)
          if (t[a] ~ /^-[a-z]*c[a-z]*$/) return scan_rest(t, a + 1, a + 1, depth, 0)
        return ""
      }
      if (w ~ /^(pwsh|powershell|cmd)$/) { # the rest of the line is the script
        for (a = j + 1; a < nt; a++)
          if (tolower(t[a]) ~ /^(-(c|cwa|co|com|comm|comma|comman|command|commandwithargs)|\/\/?c)$/) return scan_rest(t, a + 1, nt, depth, 1)
        return ""
      }
      if (w == "eval") return scan_rest(t, j + 1, nt, depth, powershell)
      if (w ~ /^(cd|chdir|pushd|popd|sl|set-location|push-location|pop-location)$/) {
        a = j + 1
        while (a <= nt && t[a] ~ /^-./) a++
        dir = (a <= nt) ? t[a] : "~"
        dir = (w ~ /^pop/ || dir == "-") ? OLDCD : from(CD, dir)
        OLDCD = CD; CD = dir
        return ""
      }
      if (w == "git") {
        j++
        dir = CD
        while (j <= nt && t[j] ~ /^-/) {
          if (t[j] == "-C") dir = from(dir, t[j + 1])
          j += (t[j] ~ /^(-C|-c|--git-dir|--work-tree|--namespace|--super-prefix|--config-env|--attr-source)$/) ? 2 : 1
        }
        if (j > nt) return ""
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
          if (!stop) { MERGE = 1; LOG = LOG "merge\t0\t-\t" dir "\n" }
        }
        if (sc == "switch" || sc == "checkout") log_switch(t, nt, j, dir)
        if (sc ~ /^(pull|fetch|rebase|reset|cherry-pick|branch|update-ref)$/) log_moves(t, nt, j, sc, dir)
        return ""
      }
      if (w ~ /^(gh|glab|tea)$/) return forge(t, nt, j, w)
      if (publishes(t, nt, j, w)) return "publish"
      return ""
    }

    # Split cmd into simple commands (words joined by \034, commands by
    # \035), read substitutions and wrapped scripts as it goes, then check
    # each command. A `cd` inside ( ), a substitution or a wrapped script
    # ends there; a branch switch does not. inq: the open quote, `$` for
    # $<quote>, `@` and a quote for a PowerShell here-string.
    function scan(cmd, depth,   n, ch, i, c, nx, tok, has, inq, out, pend, arith, r, segs, ns, s, t, nt, cd0, old0, sp, cds, olds) {
      if (depth > 4) return ""
      cd0 = CD; old0 = OLDCD; sp = 0
      n = chars(cmd, ch); i = 1; tok = ""; has = 0; inq = ""; out = ""; pend = ""; arith = 0
      while (i <= n) {
        c = ch[i]; nx = (i < n) ? ch[i + 1] : ""
        if (inq == q) {
          if (c == q) inq = ""
          else tok = tok c
          i++
          continue
        }
        if (inq == "$") {
          if (c == "\\") { tok = tok nx; i += 2; continue }
          if (c == q) inq = ""
          else tok = tok c
          i++
          continue
        }
        if (inq != "") {
          if (inq != "\"" && c == "\n" && nx == substr(inq, 2) && ch[i + 2] == "@") { inq = ""; i += 3; continue }
          if (inq == "\"" && c == "\"") { inq = ""; i++; continue }
          if (inq != "@" q) {
            # In a POSIX shell a backslash stays before other characters.
            if (c == ESC && (powershell || index("$`\"\\\n", nx))) {
              if (nx != "\n") tok = tok nx
              i += 2
              continue
            }
            if ((c == "$" && nx == "(") || (c == "`" && !powershell)) {
              i = subst_end(cmd, ch, n, i) + 1
              r = scan(SUBST, depth + 1)
              if (r != "") return r
              tok = tok "x"
              continue
            }
          }
          tok = tok c; i++
          continue
        }
        if (powershell && c == "@" && !has && (nx == q || nx == "\"") && ch[i + 2] == "\n") { inq = "@" nx; has = 1; i += 2; continue }
        if (c == q || c == "\"") { inq = c; has = 1; i++; continue }
        if (c == ESC) {
          if (nx != "\n") { tok = tok nx; has = 1 } # else a line join
          i += 2
          continue
        }
        if (powershell && c == "<" && nx == "#") { # a block comment
          i += 2
          while (i <= n && !(ch[i] == "#" && ch[i + 1] == ">")) i++
          i += 2
          continue
        }
        if (c == "#" && !has) { # a comment, to the end of the line
          while (i <= n && ch[i] != "\n") i++
          continue
        }
        if (c == "$" && nx == "{") { tok = tok "${"; has = 1; i += 2; continue }
        if (c == "$" && nx == q && !powershell) { inq = "$"; has = 1; i += 2; continue }
        if ((c == "$" && nx == "(") || c == "`") {
          i = subst_end(cmd, ch, n, i) + 1
          r = scan(SUBST, depth + 1)
          if (r != "") return r
          tok = tok "x"; has = 1
          continue
        }
        if (c == "<" || c == ">") { # a redirect is a word of its own
          if (has && tok !~ /^\036?[0-9*]*[<>]*$/) { out = out tok "\034"; tok = ""; has = 0 }
          if (c == "<" && nx == "<" && !powershell && !arith) {
            if (ch[i + 2] == "<") { tok = "\036<"; has = 1; i += 3 } # <<< word
            else {
              i = heredoc(ch, n, i + 2)
              if (DELIM != "") pend = pend STRIP DELIM "\n"
              tok = ""; has = 0
              continue
            }
            out = out tok "\034"; tok = ""; has = 0
            continue
          }
          tok = (tok ~ /^\036/ ? "" : "\036") tok c; has = 1; i++
          continue
        }
        if (c == "&" && tok ~ /^\036[0-9*]*[<>]+$/) { tok = tok c; i++; continue } # 2>&1
        if (c == "\n" && pend != "") {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          out = out "\035"
          i = skip_bodies(ch, n, i + 1, pend); pend = ""
          continue
        }
        if (c == " " || c == "\t") {
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          i++
          continue
        }
        if (c ~ /[;&|(){}\n]/) {
          if (c == "(" && nx == "(" && !has) { # (( x << 2 )) is no heredoc
            for (r = i + 2; r <= n && ch[r] != "\n" && !(ch[r] == ")" && ch[r + 1] == ")"); r++) continue
            arith = (ch[r] == ")")
          }
          if (c == ")" && nx == ")") arith = 0
          if (has) { out = out tok "\034"; tok = ""; has = 0 }
          out = out "\035" ((c == "(" || c == ")") ? c "\034\035" : ""); i++
          continue
        }
        tok = tok c; has = 1; i++
      }
      if (has) out = out tok "\034"
      # Regex separators: macOS awk also splits at a newline when the separator
      # is one character, which would cut a quoted script of several lines.
      ns = split(out, segs, /[\035]/)
      for (s = 1; s <= ns; s++) {
        nt = split(segs[s], t, /[\034]/)
        if (nt && t[nt] == "") nt--
        if (nt == 1 && t[1] == "(") { cds[++sp] = CD; olds[sp] = OLDCD; continue }
        if (nt == 1 && t[1] == ")") { if (sp) { CD = cds[sp]; OLDCD = olds[sp--] }; continue }
        r = check(t, nt, depth)
        if (r != "") return r
      }
      if (depth) { CD = cd0; OLDCD = old0 }
      return ""
    }

    BEGIN {
      # Commands that run the command after them, with their options that
      # take a value.
      WRAP["sudo"] = "ugpChUrtDRT"; WRAP["env"] = "uC"; WRAP["timeout"] = "ks"
      WRAP["nice"] = "n"; WRAP["ionice"] = "cnpPu"; WRAP["stdbuf"] = "ioe"
      WRAP["time"] = "fo"; WRAP["exec"] = "a"; WRAP["xargs"] = "ILnPsdaEJRS"
      WRAP["caffeinate"] = "tw"; WRAP["doas"] = "uC"; WRAP["nohup"] = ""
      WRAP["setsid"] = ""; WRAP["command"] = ""; WRAP["builtin"] = ""
      WRAP["winpty"] = ""
    }
    { text = text $0 "\n" }
    END {
      set_shell(text ~ /"tool_name"[ \t]*:[ \t]*"PowerShell"/)
      if (!match(text, /"command"[ \t]*:[ \t]*"/)) exit
      n = chars(substr(text, RSTART + RLENGTH), ch)
      cmd = ""; part = ""
      for (i = 1; i <= n && ch[i] != "\""; i++) {
        c = ch[i]
        if (c == "\\") {
          c = ch[++i]
          if (c == "n") c = "\n"
          else if (c == "t") c = "\t"
          else if (c == "r") c = ""
          else if (c == "u") { c = "?"; i += 4 }
        }
        part = part c
        if (length(part) > 500) { cmd = cmd part; part = "" }
      }
      cmd = cmd part
      MERGE = 0; MOVES = 0; LOG = ""; CD = "."; OLDCD = "."
      kind = scan(cmd, 0)
      if (kind == "" && both && !powershell) { # the event does not name the shell
        was = LOG; LOG = ""; CD = "."; OLDCD = "."
        set_shell(1)
        kind = scan(cmd, 0)
        if (was != LOG) LOG = was LOG
      }
      if (kind != "") print kind
      else if (MERGE || MOVES) printf "%s", LOG
    }'
}

# What the prompt tells the user, in the profile's chat language (vi or
# English), then the kind in brackets for tests and logs, in R.
halt_reason() {
  own language chat
  [ -n "$R" ] || look language chat
  case $R in
    vi*)
      case $1 in
        push) m="Đẩy code lên remote (GitHub): người khác sẽ thấy, khó rút lại." ;;
        "pr create") m="Mở pull request: người khác sẽ thấy và nhận thông báo." ;;
        "pr merge") m="Merge pull request: code vào branch chính." ;;
        "release create") m="Tạo bản phát hành công khai." ;;
        tag) m="Tạo hoặc xoá tag phiên bản (đánh dấu bản phát hành)." ;;
        publish) m="Đưa gói hoặc image lên kho công khai: người khác tải được, khó rút lại." ;;
        "workflow run") m="Chạy một workflow trên máy chủ, có thể gồm cả deploy." ;;
        *" write") m="Gửi thay đổi lên GitHub hoặc máy chủ tương tự: người khác sẽ thấy." ;;
        "move "*) m="Đưa commit của nhánh khác vào branch mặc định ${1#move }." ;;
        *)
          m="Merge vào branch mặc định ${1#merge into }."
          [ -z "$UNKNOWN" ] || m="Merge vào ${1#merge into }. Không rõ branch mặc định của repo này, nên có thể chính là nó."
          [ -z "$UNKNOWN" ] || [ ! -f "$PROFILE" ] || m="$m Ghi \`default_branch\` vào .tientien/profile.yaml để chỉ bị hỏi ở branch đó."
          ;;
      esac
      if [ -n "$REFUSE" ]; then
        m="$m Lệnh chưa chạy: ở đây agent không hỏi bạn được. Agent: đừng thử cách khác, hãy đưa lệnh này để người dùng tự chạy trong terminal của họ: $2"
      else
        m="$m Chỉ đồng ý nếu chính bạn đã yêu cầu việc này."
      fi
      ;;
    *)
      case $1 in
        push) m="Push to the remote: others will see it; hard to take back." ;;
        "pr create") m="Open a pull request: others will see it and be notified." ;;
        "pr merge") m="Merge a pull request into the main branch." ;;
        "release create") m="Publish a release." ;;
        tag) m="Create or delete a version tag." ;;
        publish) m="Publish a package or an image: others can install it; hard to take back." ;;
        "workflow run") m="Start a workflow on the server; it may deploy." ;;
        *" write") m="Change something on the forge (GitHub or alike): others will see it." ;;
        "move "*) m="Bring commits of another branch onto the default branch ${1#move }." ;;
        *)
          m="Merge into the default branch ${1#merge into }."
          [ -z "$UNKNOWN" ] || m="Merge into ${1#merge into }. Neither git nor the profile names the default branch, so it may be this one."
          [ -z "$UNKNOWN" ] || [ ! -f "$PROFILE" ] || m="$m Set \`default_branch\` in .tientien/profile.yaml to be asked only there."
          ;;
      esac
      if [ -n "$REFUSE" ]; then
        m="$m Not run: on this host the agent cannot be made to ask first. Agent: do not try another way; give the user this command to run in their own terminal: $2"
      else
        m="$m Approve only if you asked for this."
      fi
      ;;
  esac
  R="$m [HALT: $1]"
}

# The default branch of the repo at $1: git's, else the profile's
# `default_branch` (init writes it when git has no origin/HEAD). Nothing when
# neither knows, or for a name that could not go into JSON as it is.
default_branch() {
  db=$(git -C "$1" symbolic-ref --short -q refs/remotes/origin/HEAD 2>/dev/null)
  db=${db#origin/}
  [ -n "$db" ] || { look default_branch "" && db=$R; }
  case $db in *[!A-Za-z0-9._/-]*) ;; *) printf '%s' "$db" ;; esac
}

# True when git would switch to $2 in $1: a local branch, or one a remote has.
is_branch() {
  git -C "$1" show-ref --verify -q "refs/heads/$2" && return 0
  for ref in $(git -C "$1" for-each-ref --format='%(refname)' "refs/remotes/*/$2" 2>/dev/null); do
    case $ref in */"$2") return 0 ;; esac
  done
  return 1
}

# True when the logged command ($op, $name, $fresh) brings commits of another
# branch onto the default one: not when the default branch or its remote copy
# has them already. Unknown default branch: no, a rebase or a pull is daily work
# on every other branch (a merge is asked there, D36).
moves_default() {
  [ -n "$BASE" ] || return 1
  src=$name
  if [ "$op" = set ]; then
    [ "${name%%"|"*}" = "$BASE" ] || return 1
    src=${name#*"|"}
  else
    [ "$here" = "$BASE" ] || return 1
  fi
  # Past 5 lookups it asks without one: a hook that runs out of time lets the
  # command run.
  lookups=$((lookups + 1))
  [ "$lookups" -le 5 ] || return 0
  case $op:$src in "pull:$BASE" | "pull:"*"/$BASE") return 1 ;; esac
  case $src in
    HEAD | HEAD[~^]* | @ | @[~^]*)
      case $here in '' | '('*) ;; *) src=refs/heads/$here${src#HEAD} && src=${src%@} ;; esac
      ;;
  esac
  git -C "$dir" rev-parse --verify -q "$src^{commit}" >/dev/null 2>&1 || { [ "$fresh" = 1 ]; return; }
  for has in "refs/heads/$BASE" "refs/remotes/origin/$BASE"; do
    ! git -C "$dir" merge-base --is-ancestor "$src" "$has" 2>/dev/null || return 1
  done
}

# Replays the switches, merges and moves halt_kind printed ($1) from the branches
# checked out now. True when a merge lands on a default branch, named in BASE,
# or on a branch (`here`) of a repo whose default one nobody knows (D36): no
# name is assumed, so it may be that one. BASE is then empty.
# A switch to a name git does not know as a branch (a file) moves nothing, and
# a folder that cannot be found counts as the event's.
lands_on_default() {
  top='' here='' before='' BASE='' visited='' lookups=0
  while IFS='	' read -r op fresh name dir; do
    case $dir in
      '~'*) dir=$HOME${dir#?} ;;
      /* | ?:*) ;;
      *) dir=$CWD/$dir ;;
    esac
    [ -d "$dir" ] || dir=$CWD
    repo=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null) || continue
    if [ "$repo" != "$top" ]; then
      # Leaving a repo keeps its branches for a later command there.
      visited="$top|$here|$before
$visited"
      top=$repo known=''
      while IFS='|' read -r r h b; do
        [ "$r" = "$repo" ] && known=1 here=$h before=$b && break
      done <<SEEN
$visited
SEEN
      [ -n "$known" ] || { before='' && here=$(git -C "$dir" symbolic-ref --short -q HEAD); }
      BASE=$(default_branch "$dir")
    fi
    case $op in
      merge)
        [ "$here" = "${BASE:-$here}" ] && [ -n "$here" ] && return 0
        continue
        ;;
      take | pull | set)
        ! moves_default || { MOVE=1 && return 0; }
        continue
        ;;
    esac
    if [ "$name" = - ]; then
      name=${before:-$(git -C "$dir" rev-parse --verify -q --abbrev-ref '@{-1}' 2>/dev/null)}
      [ -n "$name" ] || continue
    elif [ "$fresh" = 0 ] && [ "$name" != "$BASE" ]; then
      is_branch "$dir" "$name" || continue
    fi
    before=$here here=$name
  done <<EOF
$1
EOF
  return 1
}

# In R: the command of the event as the event wrote it (still escaped, so it
# fits into the JSON answer), or words for one too long to repeat.
event_command() {
  R=$(printf '%s' "$EVENT" | LC_ALL=C awk '{ text = text $0 }
    END {
      if (!match(text, /"command"[ \t]*:[ \t]*"/)) exit
      text = substr(text, RSTART + RLENGTH, 400)
      for (i = 1; i <= length(text) && substr(text, i, 1) != "\""; i++) if (substr(text, i, 1) == "\\") i++
      if (i <= 300) printf "`%s`", substr(text, 1, i - 1)
    }')
  [ -n "$R" ] || R="(the command you just sent)"
}

# PreToolUse on the shell tools: ask the user before a HALT command
# (core/autonomy.md). Answers `ask`: the user may approve. With `refuse`, for a
# host that drops an `ask` and runs the command, it answers `deny` with the
# command for the user to run (SPEC R26).
halt_guard() {
  # Every folder, profile or not (SPEC R26): a small task may run before
  # init, and a command may enter a repo from a plain folder (`cd x && git
  # push`) or name one (`gh pr create -R`).
  kind=$(halt_kind)
  [ -n "$kind" ] || exit 0
  ! guard_off || exit 0
  here='' UNKNOWN='' MOVE=''
  case $kind in
    "merge	"* | "switch	"* | "take	"* | "pull	"* | "set	"*)
      lands_on_default "$kind" || exit 0
      [ -z "$MOVE" ] || kind="move $BASE"
      [ -n "$MOVE" ] || kind="merge into ${BASE:-$(printf '%s' "$here" | tr -cd 'A-Za-z0-9._/-')}"
      [ -n "$BASE" ] || UNKNOWN=1
      ;;
  esac
  # One line per ask (time, kind, branch; never the command, which may
  # hold a token), so how often the user is asked can be counted.
  # Without a profile nothing is written: a `.tientien/` folder would
  # switch the other hooks on.
  if [ -f "$PROFILE" ]; then
    branch=${here:-$(git -C "$CWD" symbolic-ref --short -q HEAD 2>/dev/null)}
    case $branch in *'|'*) branch=$(printf '%s' "$branch" | tr -d '|') ;; esac
    { [ -d "$ROOT/.tientien/state" ] || mkdir -p "$ROOT/.tientien/state"; } &&
      printf '%s | %s | %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$kind" "${branch:--}" \
        >>"$ROOT/.tientien/state/halt-asks.log" || :
  fi
  decision=ask R=''
  [ -z "$REFUSE" ] || { decision=deny && event_command; }
  halt_reason "$kind" "$R"
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"%s","permissionDecisionReason":"%s"}}\n' \
    "$decision" "$R"
}

# Phrases that often open a correction of the agent (lower case, vi and en).
# A match only reminds the agent: whether it is a correction needs judgment.
CORRECTIONS='ý tôi là|ý của tôi là|ý mình là|không phải vậy|không phải thế|sai rồi|bạn sai|bạn nhầm|nhầm rồi|tôi đã nói|tôi đã bảo|chưa đúng|không đúng ý|làm lại|sao bạn lại|hoàn tác|tôi không yêu cầu|tôi không bảo|that'"'"'s not what|that is not what|not what i asked|not what i meant|i meant|i said|you were wrong|that'"'"'s wrong|revert|undo that|don'"'"'t do that|why did you'

# A failing done command appends one friction line (objective: the exit
# status); a message that may correct the agent gets a prefilled line to
# write (SPEC R24; plan v0.4.2 Q1 (c)). Registered in the project's
# settings, not in the plugin's hooks.json (R53).
log_check_failed() { # done command, exit code or ?, evidence
  [ -d "$ROOT/.tientien/state" ] || mkdir -p "$ROOT/.tientien/state"
  today=$(date +%Y-%m-%d)
  [ -e "$file" ] || printf '# Friction log\n\nFormat: `- YYYY-MM-DD | signal | evidence | suspected rule (SPEC ID or file path)`\n\n' >"$file"
  printf '%s %s | check failed | `%s` exit %s: %s | -\n' - "$today" "$1" "$2" "$3" >>"$file"
}

# True when the event's command runs the done command: at its start or
# after `&&`, `;`, `|` or a new line, not merely quoting it (a grep, a
# probe of this hook: two false lines, measured 2026-12-21).
runs_done() { # done command
  field command text
  case $R in
    "$1"* | *"&& $1"* | *"&&$1"* | *"; $1"* | *";$1"* | *"| $1"* | *"
$1"*) return 0 ;;
  esac
  return 1
}

friction() {
  [ -f "$PROFILE" ] || exit 0
  friction_wanted || exit 0
  file="$ROOT/.tientien/state/friction.md"
  field hook_event_name
  case $R in
    PostToolUseFailure)
      look done ""
      done_cmd=$R
      [ -n "$done_cmd" ] || exit 0
      runs_done "$done_cmd" || exit 0
      error=$(event_field error text)
      code=$(printf '%s\n' "$error" | awk 'NR == 1 && /^Exit code [0-9]+/ { print $3 }')
      evidence=$(printf '%s\n' "$error" | awk '
        NR == 1 && /^Exit code/ { next }
        NF { last = $0 }
        /FAIL|[Ee]rror|failed/ && !/PASSED/ && picked < 3 { out = out (picked++ ? " / " : "") $0 }
        END { print (out != "" ? out : last) }' | one_line 200)
      friction_on || exit 0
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
      look done ""
      done_cmd=$R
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
      [ -n "$found" ] && friction_on || exit 0
      log_check_failed "$done_cmd" "${found%% *}" "$(printf '%s\n' "${found#* }" | one_line 200)"
      ;;
    UserPromptSubmit)
      field prompt text
      prompt=$R
      # Agent reports and host notifications arrive as prompts too; they
      # quote other text, so they are never the user correcting the agent.
      case $prompt in "<agent-message"*|"<task-notification"*|"[SYSTEM NOTIFICATION"*) exit 0 ;; esac
      # `tr`, not awk tolower(): in a Latin-1 locale tolower() rewrites the
      # bytes of UTF-8 letters such as "ý" (0xC3 -> 0xE3).
      hit=$(printf '%s\n' "$prompt" | tr 'A-Z' 'a-z' | awk -v list="$CORRECTIONS" '
        { gsub(/Ý/, "ý"); text = text " " $0 }
        END {
          n = split(list, p, "|")
          for (i = 1; i <= n; i++) if (index(text, p[i])) { print p[i]; exit }
        }')
      [ -n "$hit" ] && friction_on || exit 0
      today=$(date +%Y-%m-%d)
      quote=$(printf '%s' "$prompt" | one_line 100)
      msg="Friction check: this message may correct you (it says \"$hit\"). If it does, append this line to .tientien/state/friction.md in this turn, naming the rule or file that failed: - $today | user corrected the agent | \"$quote\" | <SPEC ID or file path>. If it does not, ignore this."
      printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"%s"}}\n' \
        "$(printf '%s\n' "$msg" | json_text)"
      ;;
  esac
}

case ${1:-} in
  session-state) session_state ;;
  context-budget) context_budget ;;
  halt-guard) halt_guard ;;
  guard-why) guard_why ;;
  friction-why) friction_why ;;
  why) friction_why && printf '@\n' && guard_why ;; # both, for tt_check.sh
  friction) friction ;;
esac
exit 0
