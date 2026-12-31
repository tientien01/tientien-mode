#!/bin/sh
# tt-check: the deterministic checks a user's project needs (SPEC R15, R54).
# POSIX sh with awk, sed, grep and git only: no Python, Node or uv.
#
#   sh tt_check.sh [--root DIR] [--skill DIR]   check; exit 1 and list problems
#                                               (`note:` and `warning:` lines
#                                               are no problem)
#   sh tt_check.sh profile [--root DIR]         print the profile, normalized
#   sh tt_check.sh warnings [--root DIR]        only the `warning:` lines:
#                                               unknown keys and values
# The person's own `.tientien/profile.local.yaml` (SPEC R37) is checked too;
# `profile` prints the shared file only.
#
# The profile is read as a YAML subset (anything else is a one-line error,
# exit 2): top-level `key: value`; a block of `  sub: value` or `  - item`
# under a key (one level, a list also at column 0); flow lists `[a, b]` and
# flow maps `{a: 1}` on one line; quotes and trailing `# comments`.
# Normalized output, one per line:
#   @key=scalar|list|map|empty   the type of each top-level key
#   key=value  key[]=item  key.sub=value  key.sub[]=item  key=[]  key={}

ME=tt-check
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
ROOT=.
SKILL="$here/.."
CMD=check
while [ $# -gt 0 ]; do
  case $1 in
    profile | warnings | read) CMD=$1 ;; # read: both, for tt_resolve.sh
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    *) die "unknown argument \`$1\` (usage: tt_check.sh [profile|warnings] [--root DIR] [--skill DIR])" ;;
  esac
  shift
done
slashes "$ROOT"
ROOT=$R
slashes "$SKILL"
SKILL=$R
PROFILE="$ROOT/.tientien/profile.yaml"
PERSONAL="$ROOT/.tientien/profile.local.yaml"

NL='
'
R= # where the lookups below leave their answer

# The file $1, YAML subset -> normalized lines; "!<line>: <why>" on failure. $2: a
# key given twice is one (in the personal file it is a warning, below).
read_profile() {
  awk -v strict="${2:-}" '
    function trim(s) { sub(/^[ \t]+/, "", s); sub(/[ \t]+$/, "", s); return s }
    # The quoted text at the start of s, its quotes included, as YAML ends it:
    # \047\047 inside single quotes and \\" inside double ones are letters.
    function quoted(s, i, c, q) {
      q = substr(s, 1, 1)
      for (i = 2; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q == "\"" && c == "\\") i++
        else if (c == q && q == "\047" && substr(s, i + 1, 1) == q) i++
        else if (c == q) return substr(s, 1, i)
      }
      return ""
    }
    function unq(s, q) {
      s = trim(s)
      q = substr(s, 1, 1)
      if ((q == "\"" || q == "\047") && length(s) >= 2 && quoted(s) == s) {
        s = substr(s, 2, length(s) - 2)
        if (q == "\047") gsub(/\047\047/, "\047", s)
        else gsub(/\\"/, "\"", s)
      }
      return s
    }
    # A quote after a letter, as in `Don\047t`, is a letter; one that never closes too.
    function nocomment(s, i, c, q, out) {
      out = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if ((c == "\"" || c == "\047") && (i == 1 || substr(s, i - 1, 1) !~ /[A-Za-z0-9]/) && (q = quoted(substr(s, i))) != "") {
          out = out q; i += length(q) - 1
          continue
        }
        if (c == "#" && (i == 1 || substr(s, i - 1, 1) ~ /[ \t]/)) break
        out = out c
      }
      return out
    }
    function bad(why) { print "!" FNR ": " why; failed = 1; exit }
    function cut(s, parts, i, c, q, n, fresh) {
      # split at the commas outside quotes
      split("", parts); n = 1; fresh = 1
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (c == ",") { n++; fresh = 1; continue }
        if (fresh && (c == "\"" || c == "\047")) {
          if ((q = quoted(substr(s, i))) == "") bad("a quote is not closed")
          parts[n] = parts[n] q; i += length(q) - 1; fresh = 0
          continue
        }
        if (c == ":") fresh = 1
        else if (c !~ /[ \t]/) fresh = 0
        parts[n] = parts[n] c
      }
      return n
    }
    function flow(key, body, kind, n, parts, i, item, k) {
      body = trim(substr(body, 2, length(body) - 2))
      if (body == "") { print key "=" (kind == "list" ? "[]" : "{}"); return }
      n = cut(body, parts)
      for (i = 1; i <= n; i++) {
        item = trim(parts[i])
        if (kind == "list") { print key "[]=" unq(item); continue }
        if (!match(item, /^[^:]+:/)) bad("flow map item `" item "` has no key")
        k = unq(substr(item, 1, RLENGTH - 1))
        item = trim(substr(item, RLENGTH + 1))
        if (item ~ /^[\[{]/) bad("`" k "` holds a list or map; a flow map takes single values only")
        if (strict && (key "." k) in seen) bad("`" key "." k "` is there twice")
        seen[key "." k] = 1
        print key "." k "=" unq(item)
      }
    }
    function value(key, rest) {
      rest = trim(rest)
      if (rest ~ /^\[.*\]$/) { flow(key, rest, "list"); return "list" }
      if (rest ~ /^\{.*\}$/) { flow(key, rest, "map"); return "map" }
      if (rest ~ /^[\[{]/) bad("a flow list or map must close on the same line")
      print key "=" unq(rest)
      return "scalar"
    }
    function close_parent() { if (parent != "") print "@" parent "=" ptype; parent = "" }
    { sub(/\r$/, "") }
    {
      line = nocomment($0)
      if (trim(line) == "") next
    }
    line ~ /^[^ \t]/ && !(parent != "" && line ~ /^-([ \t]|$)/) {
      close_parent()
      if (!match(line, /^[A-Za-z_][A-Za-z0-9_-]*:/)) bad("expected `key: value`")
      key = substr(line, 1, RLENGTH - 1)
      if (substr(line, RLENGTH + 1) ~ /^[^ \t]/) bad("`" key ":` needs a space after the colon")
      if (strict && key in seen) bad("`" key "` is there twice")
      seen[key] = 1
      rest = trim(substr(line, RLENGTH + 1))
      if (rest == "") { parent = key; ptype = "empty"; next }
      type = value(key, rest)
      print "@" key "=" type
      next
    }
    {
      if (parent == "") bad("indented line with no key above it")
      item = trim(line)
      if (item ~ /^-( |$)/) {
        if (ptype == "map") bad("`" parent "` mixes list items and keys")
        ptype = "list"
        item = trim(substr(item, 2))
        if (item ~ /^[\[{]/) bad("nested lists or maps are outside the supported subset")
        print parent "[]=" unq(item)
        next
      }
      if (match(item, /^[A-Za-z0-9_.-]+:/)) {
        if (ptype == "list") bad("`" parent "` mixes list items and keys")
        ptype = "map"
        k = substr(item, 1, RLENGTH - 1)
        if (substr(item, RLENGTH + 1) ~ /^[^ \t]/) bad("`" k ":` needs a space after the colon")
        if (strict && (parent "." k) in seen) bad("`" parent "." k "` is there twice")
        seen[parent "." k] = 1
        rest = trim(substr(item, RLENGTH + 1))
        if (rest == "") bad("nesting deeper than one level is outside the supported subset")
        value(parent "." k, rest)
        next
      }
      bad("outside the supported YAML subset")
    }
    END { if (!failed) close_parent() }
  ' "$1"
}

# Reads the personal file: OWN its lines, OWN_SLIP what stopped the read.
load_personal() {
  OWN= OWN_SLIP=
  [ -f "$PERSONAL" ] || return 1
  OWN=$(read_profile "$PERSONAL")
  slip_in "$OWN"
  OWN_SLIP=$R
}

# R is the text of the last `!` line of $1, or nothing.
slip_in() {
  R=${1##*"$NL"}
  case $R in '!'*) R=${R#!} ;; *) R= ;; esac
}

load_profile() {
  [ -f "$PROFILE" ] || return 1
  P=$(read_profile "$PROFILE" 1) || die "cannot read $PROFILE"
  # The error is the last line, after whatever was read before the slip.
  slip_in "$P"
  [ -z "$R" ] || die ".tientien/profile.yaml line $R"
  return 0
}

# Lookups in the normalized profile $P. Each leaves its answer in R and starts
# no process: a check makes about a hundred, and on Windows a `$(...)` around
# each took more time than everything else here.
get() {
  R=
  case $NL$P$NL in
    *"$NL$1="*)
      R=$NL$P$NL
      R=${R#*"$NL$1="}
      R=${R%%"$NL"*}
      ;;
  esac
}
type_of() { get "@$1"; }
# One item per line.
items() {
  R=
  while IFS= read -r line; do
    case $line in "$1[]="*) R="$R${R:+$NL}${line#"$1[]="}" ;; esac
  done <<EOF
$P
EOF
}
# One name per line, each once.
subkeys() {
  R=
  while IFS= read -r line; do
    case $line in "$1."*) ;; *) continue ;; esac
    line=${line#"$1."}
    line=${line%%=*}
    line=${line%"[]"}
    case $NL$R$NL in *"$NL$line$NL"*) ;; *) R="$R${R:+$NL}$line" ;; esac
  done <<EOF
$P
EOF
}
# Prints the lines of $2 that are not empty, each after $1.
prefixed() {
  left=$2
  while [ -n "$left" ]; do
    [ -z "${left%%"$NL"*}" ] || printf '%s%s\n' "$1" "${left%%"$NL"*}"
    case $left in *"$NL"*) left=${left#*"$NL"} ;; *) left= ;; esac
  done
}
# True when line $2 is one of the lines of $1.
has_line() { case $NL$1$NL in *"$NL$2$NL"*) ;; *) return 1 ;; esac; }

if [ "$CMD" = profile ] || [ "$CMD" = read ]; then
  load_profile || die "no .tientien/profile.yaml in $ROOT"
  printf '%s\n' "$P"
  [ "$CMD" = read ] || exit 0
  printf '@\n' # the warnings follow
fi

# Every key a profile may hold; references/profile.md has a row for each.
KEYS="done authority language mode project plans decisions specs templates workflow tooling tests stack bricks overrides data_consent roles routes size_tiers default_branch context_window context_budget hooks schema models_checked"
CATALOG="$SKILL/catalog/bricks.yaml"

# awk: closest(word, list, max) is the word of `list` nearest to `word` by
# edit distance (a swap of two neighbours counts 1), or "" past `max`. With
# max 0 the limit is 1 up to five letters, else 2: short words would match
# anything. A guess for the reader, never applied.
CLOSEST='
  BEGIN { gone = "`explain_level` is no longer used, replies are clear by default; you can delete the line (SPEC R23)" }
  function dist(a, b,    i, j, la, lb, c, m) {
    la = length(a); lb = length(b)
    for (i = 0; i <= la; i++) D[i, 0] = i
    for (j = 0; j <= lb; j++) D[0, j] = j
    for (i = 1; i <= la; i++) for (j = 1; j <= lb; j++) {
      c = (substr(a, i, 1) != substr(b, j, 1))
      m = D[i-1, j-1] + c
      if (D[i-1, j] + 1 < m) m = D[i-1, j] + 1
      if (D[i, j-1] + 1 < m) m = D[i, j-1] + 1
      if (i > 1 && j > 1 && substr(a, i, 1) == substr(b, j-1, 1) && substr(a, i-1, 1) == substr(b, j, 1) && D[i-2, j-2] + 1 < m)
        m = D[i-2, j-2] + 1
      D[i, j] = m
    }
    return D[la, lb]
  }
  function closest(word, list, max,    n, i, w, d, best, hit) {
    if (!max) max = length(word) > 5 ? 2 : 1
    best = max + 1; hit = ""
    n = split(list, w, " ")
    for (i = 1; i <= n; i++) {
      d = dist(tolower(word), w[i])
      if (d < best) { best = d; hit = w[i] }
    }
    return hit
  }
  function hint(word, list, max,    c) {
    c = closest(word, list, max)
    return c == "" ? "" : "; did you mean `" c "`?"
  }'
# hint WORD LIST: "; did you mean `x`?" or nothing.
hint() {
  hint_for=$1
  # shellcheck disable=SC2086
  set -- $2
  awk -v w="$hint_for" -v list="$*" "$CLOSEST"' BEGIN { print hint(w, list) }'
}

# Reads the catalog once. WARNED: one line per key or value the profile holds
# and nothing reads; subkeys of hooks, size_tiers and overrides, and brick
# names, are problems below. SECOND: `<runtime>=<provider>` lines. KNOWN: the
# bricks. CAPS: the capabilities and helpers.
scan_catalog() {
  role_names=lead
  for f in "$SKILL"/roles/*.md; do
    f=${f##*/}
    role_names="$role_names ${f%.md}"
  done
  catalog=$CATALOG
  [ -f "$catalog" ] || catalog=/dev/null
  R=$(printf '%s\n' "$P" | awk -v keys="$KEYS" -v roles="$role_names" "$CLOSEST"'
    function has(list, x) { return index(" " list " ", " " x " ") > 0 }
    function warn(what, x, list) {
      if (list != "" && x != "" && x != "[]" && !has(list, x))
        print "warning: profile: unknown " what " `" x "`" hint(x, list)
    }
    part == "catalog" {
      sub(/\r$/, "")
      if ($0 ~ /^[^ \t#]/) { section = $1; sub(/:.*$/, ":", section) }
      if ($0 ~ /^  [A-Za-z0-9_-]+:/) {
        name = $1; sub(/:$/, "", name)
        if (section == "runtimes:") { run = run " " name; second[name] = name }
        if (section == "bricks:") known = known name "\n"
        if (section == "capabilities:" || section == "helpers:") caps = caps name "\n"
      }
      if ($0 ~ /^    provider:/) {
        if (!($2 in listed)) { listed[$2] = 1; prov = prov " " $2 }
        if (section == "runtimes:") {
          v = $0; sub(/^    provider:[ \t]*/, "", v); sub(/[ \t]+#.*$/, "", v); second[name] = v
        }
      }
      if ($0 !~ /^#/ && match($0, /stack: [a-z]+/)) stacks = stacks " " substr($0, RSTART + 7, RLENGTH - 7)
      next
    }
    /^@/ {
      key = substr($0, 2); sub(/=.*$/, "", key)
      if (key == "explain_level") print "warning: profile: " gone
      else if (key != "project_terms") warn("key", key, keys) # that one: tientien-mode itself
      next
    }
    {
      i = index($0, "="); path = substr($0, 1, i - 1); value = substr($0, i + 1)
      sub(/\[\]$/, "", path)
      dot = index(path, "."); top = dot ? substr(path, 1, dot - 1) : path
      subkey = dot ? substr(path, dot + 1) : ""
    }
    subkey != "" && !((top, subkey) in seen) {
      seen[top, subkey] = 1
      if (top == "language") warn("key in `language`", subkey, "chat files")
      if (top == "templates") warn("key in `templates`", subkey, "plan decision")
      if (top == "roles") warn("role", subkey, roles)
    }
    top == "roles" && subkey != "" { v = value; sub(/[-:@].*$/, "", v); warn("runtime in `roles." subkey "`", v, "claude" run) }
    path == "hooks.halt_guard" && value ~ /^(off|false|no)$/ {
      print "warning: profile: `halt_guard: off` has no effect here; only your own .tientien/profile.local.yaml switches the guard off (SPEC R26)"
    }
    path == "hooks.friction" && value ~ /^(on|true|yes)$/ {
      print "warning: profile: `friction: on` has no effect here; the friction log is private, so only your own .tientien/profile.local.yaml turns it on (SPEC R24)"
    }
    path == "mode" { warn("`mode`", value, "solo team") }
    path == "data_consent" { warn("provider in `data_consent`", value, prov) }
    # any stack is legal: only a near miss of one the catalog matches
    path == "stack" && !has(stacks " javascript", value) && closest(value, stacks, 1) != "" { warn("`stack`", value, stacks) }
    END {
      print "@second"; for (name in second) print name "=" second[name]
      printf "@known\n%s@caps\n%s", known, caps
    }
  ' part=catalog "$catalog" part=profile -)
  R=$NL$R$NL
  WARNED=${R%%"$NL@second$NL"*}
  R=${R#*"$NL@second"}
  SECOND=${R%%"$NL@known$NL"*}
  R=${R#*"$NL@known"}
  KNOWN=${R%%"$NL@caps$NL"*}
  CAPS=${R#*"$NL@caps"}
}
warnings() {
  prefixed "" "$WARNED"
  # Whether the log is private is the hook's own judgment (SPEC R24). With no
  # personal file and no log it has nothing to say: do not start it.
  [ -f "$PERSONAL" ] || [ -e "$ROOT/.tientien/state/friction.md" ] || return 0
  R=$(CLAUDE_PROJECT_DIR=$ROOT sh "$SKILL/hooks/scripts/tt_hook.sh" why </dev/null)
  R=$NL$R$NL
  guard_said=${R#*"$NL@$NL"} # for personal_warnings
  prefixed 'warning: .tientien/state/friction.md: ' "${R%%"$NL@$NL"*}"
}

# The same for the personal file, which may hold five settings (SPEC R37).
personal_warnings() {
  [ -f "$PERSONAL" ] || return 0
  if [ -n "$OWN_SLIP" ]; then
    printf 'warning: .tientien/profile.local.yaml line %s\n' "$OWN_SLIP"
    return 0
  fi
  printf '%s\n' "$OWN" | awk -v keys="$KEYS" "$CLOSEST"'
    function say(s) { print "warning: .tientien/profile.local.yaml: " s }
    BEGIN { mine = "language context_window context_budget hooks" }
    /^@/ {
      split(substr($0, 2), t, "=")
      if (t[1] == "explain_level") { say(gone); next }
      if (index(" " mine " ", " " t[1] " ")) {
        map = (t[1] == "language" || t[1] == "hooks")
        if (map && t[2] != "map") say("`" t[1] "` must be a mapping")
        if (!map && t[2] != "scalar") say("`" t[1] "` must be one value")
      } else if (index(" " keys " ", " " t[1] " ")) say("`" t[1] "` has no effect here; it belongs in .tientien/profile.yaml")
      else say("unknown key `" t[1] "`" hint(t[1], mine))
      next
    }
    {
      i = index($0, "="); path = substr($0, 1, i - 1); value = substr($0, i + 1)
      if (path !~ /\[\]$/ && times[path]++ == 1) say("`" path "` is there twice; the first one counts")
      sub(/\[\]$/, "", path)
    }
    path ~ /^(language|hooks)\./ && path != "language.chat" && path !~ /^hooks\.(halt_guard|friction)$/ && !seen[path]++ {
      say("`" path "` has no effect here; it may hold `language.chat`, `hooks.halt_guard` and `hooks.friction`")
    }
    path ~ /^hooks\.(halt_guard|friction)$/ && value !~ /^(on|off|true|false|yes|no)$/ { say("`" substr(path, 7) "` must be on or off, not `" value "`") }
    path ~ /^context_(window|budget)$/ && (value !~ /^[0-9][0-9_,]*[kKmM]?$/ || value !~ /[1-9]/) {
      say("`" path "` must be a token count above 0 like 200000 or 1m, not `" value "`")
    }
  '
  # Whether the guard's switch counts is the hook's own judgment (SPEC R26).
  prefixed 'warning: .tientien/profile.local.yaml: ' "$guard_said"
}

if [ "$CMD" = warnings ] || [ "$CMD" = read ]; then
  [ "$CMD" = read ] || load_profile || die "no .tientien/profile.yaml in $ROOT"
  load_personal || :
  scan_catalog
  warnings
  personal_warnings
  exit 0
fi

problems=""
problem() {
  problems="$problems
$1"
}

if ! load_profile; then
  printf '%s: missing .tientien/profile.yaml (run init)\n' "$ME"
  exit 1
fi

load_personal || :
scan_catalog
prefixed "$ME: " "$(warnings && personal_warnings)"
if [ -n "$OWN_SLIP" ]; then
  problem ".tientien/profile.local.yaml line $OWN_SLIP"
fi

# SPEC R37: the profile's format version; none means 1. Never edits the profile: it names
# the upgrade for the user (or the agent, after the user's yes) to apply.
SCHEMA=1
get schema
schema=$R
case $schema in
  '' | "$SCHEMA") ;;
  *[!0-9]*) problem "profile: \`schema\` must be a whole number, not \`$schema\`" ;;
  *) [ "$schema" -gt "$SCHEMA" ] && problem "profile: \`schema: $schema\` is newer than this tientien-mode knows ($SCHEMA); update the plugin" ;;
esac

for key in done authority; do
  type_of "$key"
  [ -n "$R" ] || problem "profile: missing \`$key\`"
done
for pair in authority:list language:map templates:map data_consent:list hooks:map roles:map tests:list tooling:list bricks:list size_tiers:map stack:list overrides:map; do
  key=${pair%%:*}
  want=${pair#*:}
  type_of "$key"
  t=$R
  if [ -n "$t" ] && [ "$t" != "$want" ]; then
    case $want in list) what="a list" ;; *) what="a mapping" ;; esac
    problem "profile: \`$key\` must be $what"
  fi
done

# No check command, or the template's `<...>` never filled in: legal, but said.
type_of done
if [ -n "$R" ]; then
  get done
  case $R in
    '' | '<'*) printf '%s: note: no project check (`done` is empty); reports say so until there is a command\n' "$ME" ;;
  esac
fi
# When the models of `roles` were last looked at (SPEC R57). 90 days is a guess.
type_of models_checked
if [ -n "$R" ]; then
  get models_checked
  awk -v day="$R" -v today="$(date +%Y-%m-%d)" -v me="$ME" '
    function days(s,    p, y, m) { # since a fixed day, March first
      split(s, p, "-"); y = p[1] + 0; m = p[2] + 0
      if (m < 3) { y--; m += 12 }
      return 365 * y + int(y / 4) - int(y / 100) + int(y / 400) + int((153 * (m - 3) + 2) / 5) + p[3]
    }
    BEGIN {
      ok = day ~ /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/
      split(day, p, "-")
      if (!ok || p[2] < 1 || p[2] > 12 || p[3] < 1 || p[3] > 31 || days(day) > days(today) + 1)
        print me ": note: `models_checked` must be a day that has been, as YYYY-MM-DD"
      else if (days(today) - days(day) > 90)
        print me ": note: `models_checked` is " days(today) - days(day) " days ago; the skill choose-model looks at the models again"
    }'
fi
type_of templates
if [ "$R" = map ]; then
  get templates.plan
  [ -n "$R" ] || problem "profile: missing \`templates.plan\`"
fi

get plans
plans=$R
case $plans in
  *[\#\"\']*) problem "profile: session hook cannot read \`plans: $plans\`" ;;
  *) [ -n "$plans" ] && [ -f "$ROOT/$plans" ] && problem "profile: \`plans\` must be a directory" ;;
esac

items authority
paths=$R
subkeys templates
for k in $R; do
  get "templates.$k"
  paths="$paths$NL$R"
done
get workflow
while IFS= read -r path; do
  [ -z "$path" ] || [ -e "$ROOT/$path" ] || problem "profile: path not found \`$path\`"
done <<EOF
$paths
$R
EOF

# Git keeps no empty folder, so a fresh clone may lack these two: a note.
for key in plans decisions; do
  get "$key"
  path=$R
  [ -z "$path" ] || [ -e "$ROOT/$path" ] ||
    printf '%s: note: no folder `%s` yet (`%s`); the first file in it creates it\n' "$ME" "$path" "$key"
done

subkeys hooks
for hook in $R; do
  case $hook in
    session_state | context_budget | halt_guard | friction)
      get "hooks.$hook"
      case $R in
        on | off | true | false | yes | no) ;;
        *) problem "profile: hook \`$hook\` must be on or off, not \`$R\`" ;;
      esac
      ;;
    *) problem "profile: unknown hook \`$hook\` (known: session_state, context_budget, halt_guard, friction)$(hint "$hook" "session_state context_budget halt_guard friction")" ;;
  esac
done

for key in context_window context_budget; do
  type_of "$key"
  [ -n "$R" ] || continue
  get "$key"
  case ${R%[kKmM]} in
    *[!0-9_,]* | [!0-9]*) ;;
    *[1-9]*) continue ;;
  esac
  problem "profile: \`$key\` must be a token count above 0 like 200000 or 1m, not \`$R\`"
done

# SPEC R30: size tier file counts, small below large.
type_of size_tiers
if [ "$R" = map ]; then
  get size_tiers.small
  small=$R
  get size_tiers.large
  large=$R
  # one alone: the default of the other
  [ -n "$small" ] || small=3
  [ -n "$large" ] || large=10
  subkeys size_tiers
  for k in $R; do
    case $k in small | large) ;; *) problem "profile: unknown size tier \`$k\` (known: small, large)$(hint "$k" "small large")" ;; esac
  done
  case "$small$large" in
    *[!0-9]* | '') problem "profile: \`size_tiers\` needs whole numbers \`small\` and \`large\`" ;;
    *) [ "$small" -lt "$large" ] || problem "profile: \`size_tiers.small\` must be below \`size_tiers.large\`" ;;
  esac
fi

# SPEC R35: a role on another runtime (catalog `runtimes`) sends diffs to
# its provider. SPEC R34: bricks the profile lists are catalog bricks.
if [ -f "$CATALOG" ]; then
  # The provider an `overrides` value sends diffs to, or nothing: it starts
  # with a name of a `second_model` brick, or it is a runtime.
  second_provider() {
    awk -v use="$1" '
      function flush(   rest, v) {
        if (section == "bricks:" && second) {
          rest = names
          while (match(rest, /"[^"]*"/)) {
            v = substr(rest, RSTART + 1, RLENGTH - 2)
            if (v != "" && index(use, v) == 1) hit = prov
            rest = substr(rest, RSTART + RLENGTH)
          }
        } else if (section == "runtimes:" && name != "") {
          if (use == name || (index(use, name) == 1 && substr(use, length(name) + 1, 1) ~ /[-:@ ]/)) hit = prov
        }
        name = ""; names = ""; second = 0; prov = ""
      }
      { sub(/\r$/, "") }
      /^[^ \t#]/ { flush(); section = $1 }
      /^  [A-Za-z0-9_-]+:/ { flush(); name = $1; sub(/:$/, "", name); prov = name }
      /^    names:/ { names = $0 }
      /^    second_model: true/ { second = 1 }
      /^    provider:/ { prov = $2 }
      END { flush(); print hit }
    ' "$CATALOG"
  }
  items data_consent
  consent=$R
  # SPEC R9-R10: `overrides` names capabilities the catalog has.
  subkeys overrides
  for cap in $R; do
    if has_line "$CAPS" "$cap"; then
      get "overrides.$cap"
      use=$R
      items "overrides.$cap"
      if [ -n "$R" ] || [ "$use" = "[]" ]; then
        problem "profile: \`overrides.$cap\` must be one skill or agent, not a list"
        continue
      fi
      provider=$(second_provider "$use")
      [ -z "$provider" ] || has_line "$consent" "$provider" ||
        problem "profile: \`overrides.$cap\` runs on a second model, but \`$provider\` is not in \`data_consent\` (SPEC R35)"
      continue
    fi
    case $cap in
      add-feature | fix-defect | change-feature | refine-code) new=implement ;;
      clarify-intent) new=clarify ;;
      design) new=decide ;;
      save-session | resume-session) new=session ;;
      language-review | focused-review) new=review ;;
      *) new= ;;
    esac
    if [ -n "$new" ]; then
      problem "profile: \`overrides.$cap\` is now \`overrides.$new\` (SPEC R9)"
    else
      problem "profile: \`overrides.$cap\` is not a capability in catalog/bricks.yaml$(hint "$cap" "$CAPS")"
    fi
  done
  items bricks
  for brick in $R; do
    has_line "$KNOWN" "$brick" && continue
    case $brick in
      codex) problem "profile: brick \`codex\` is now \`codex-plugin\` (SPEC R34); rename it in \`bricks\`" ;;
      *) problem "profile: brick \`$brick\` is not in catalog/bricks.yaml$(hint "$brick" "$KNOWN")" ;;
    esac
  done
  # The host the user works in is no second provider: `lead` names it, both when
  # either may lead. tt_run.sh asks for the consent whatever this says.
  get roles.lead
  own=$R
  items roles.lead
  own="$own $R"
  case $own in *[a-z]*) ;; *) own=claude ;; esac
  # shellcheck disable=SC2086
  own=" $(printf '%s ' $own | sed 's/[-:@][^ ]*//g') "
  subkeys roles
  for role in $R; do
    get "roles.$role"
    entries=$R
    items "roles.$role"
    for entry in $entries $R; do
      vendor=${entry%%[-:@]*}
      case $own in *" $vendor "*) continue ;; esac
      provider=
      while IFS= read -r line; do
        case $line in "$vendor="*) provider=${line#*=} ;; esac
      done <<EOF
$SECOND
EOF
      [ -n "$provider" ] || continue
      if ! has_line "$consent" "$provider"; then
        problem "profile: role \`$role\` runs on \`$vendor\`, but \`$provider\` is not in \`data_consent\` (SPEC R35)"
      fi
    done
  done
fi

# Hook commands in the project's Claude Code settings point at real files.
SETTINGS="$ROOT/.claude/settings.json"
if [ -f "$SETTINGS" ]; then
  # No temporary file: where none can be written, the check said `ok` (D23).
  refs=$(awk '
    { text = text $0 "\n" }
    END {
      while ((i = index(text, "CLAUDE_PROJECT_DIR")) > 0) {
        pre = substr(text, 1, i - 1)
        rest = substr(text, i + 18)
        if (substr(rest, 1, 1) == "}") rest = substr(rest, 2)
        text = rest
        if (substr(rest, 1, 1) != "/") continue
        rest = substr(rest, 2)
        if (pre ~ /\\"\$\{?$/) {
          j = index(rest, "\\\"")
          path = j ? substr(rest, 1, j - 1) : ""
        } else {
          match(rest, /^[^ \t"\\\n]*/)
          path = substr(rest, 1, RLENGTH)
        }
        if (path != "") print path
      }
    }' "$SETTINGS")
  while [ -n "$refs" ]; do
    ref=${refs%%"$NL"*}
    [ -f "$ROOT/$ref" ] || problem "settings.json: hook script not found \`$ref\`"
    case $refs in *"$NL"*) refs=${refs#*"$NL"} ;; *) refs= ;; esac
  done
fi

# SPEC R15: one TIENTIEN:BEGIN / TIENTIEN:END pair, in that order.
set --
for doc in AGENTS.md CLAUDE.md; do
  [ ! -f "$ROOT/$doc" ] || set -- "$@" "doc=$doc" "$ROOT/$doc"
done
if [ $# -gt 0 ]; then
  states=$(LC_ALL=C awk '
    /<!-- TIENTIEN:BEGIN -->/ { b[doc]++; if (!bl[doc]) bl[doc] = FNR }
    /<!-- TIENTIEN:END -->/ { e[doc]++; if (!el[doc]) el[doc] = FNR }
    END {
      n = split("AGENTS.md CLAUDE.md", docs, " ")
      for (i = 1; i <= n; i++) {
        doc = docs[i]
        if (b[doc] + e[doc] == 0) continue
        if (b[doc] != 1 || e[doc] != 1) print doc ": needs exactly one TIENTIEN:BEGIN and one TIENTIEN:END marker"
        else if (bl[doc] > el[doc]) print doc ": TIENTIEN:END comes before TIENTIEN:BEGIN"
      }
    }' "$@")
  [ -z "$states" ] || problem "$states"
fi

if [ -n "$problems" ]; then
  prefixed "$ME: " "$problems"
  exit 1
fi
printf '%s: ok\n' "$ME"
