#!/bin/sh
# tt-check: the deterministic checks a user's project needs (SPEC R15, R54).
# POSIX sh with awk, sed, grep and git only: no Python, Node or uv.
#
#   sh tt_check.sh [--root DIR] [--skill DIR]   check; exit 1 and list problems
#                                               (a `note:` line is no problem)
#   sh tt_check.sh profile [--root DIR]         print the profile, normalized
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

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
ROOT=.
SKILL="$here/.."
CMD=check
while [ $# -gt 0 ]; do
  case $1 in
    profile) CMD=profile ;;
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    *) die "unknown argument \`$1\` (usage: tt_check.sh [profile] [--root DIR] [--skill DIR])" ;;
  esac
  shift
done
ROOT=$(printf '%s' "$ROOT" | tr '\\' '/')
SKILL=$(printf '%s' "$SKILL" | tr '\\' '/')
PROFILE="$ROOT/.tientien/profile.yaml"

# Profile YAML subset -> normalized lines; "!<line>: <why>" on failure.
read_profile() {
  awk '
    function trim(s) { sub(/^[ \t]+/, "", s); sub(/[ \t]+$/, "", s); return s }
    function unq(s, q) {
      s = trim(s)
      q = substr(s, 1, 1)
      if ((q == "\"" || q == "\047") && length(s) >= 2 && substr(s, length(s), 1) == q)
        s = substr(s, 2, length(s) - 2)
      return s
    }
    function nocomment(s, i, c, q, out) {
      q = ""; out = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q == "" && (c == "\"" || c == "\047")) q = c
        else if (q != "" && c == q) q = ""
        else if (q == "" && c == "#" && (i == 1 || substr(s, i - 1, 1) ~ /[ \t]/)) break
        out = out c
      }
      return out
    }
    function bad(why) { print "!" FNR ": " why; failed = 1; exit }
    function flow(key, body, kind, n, parts, i, item, k) {
      body = trim(substr(body, 2, length(body) - 2))
      if (body == "") { print key "=" (kind == "list" ? "[]" : "{}"); return }
      n = split(body, parts, ",")
      for (i = 1; i <= n; i++) {
        item = trim(parts[i])
        if (kind == "list") { print key "[]=" unq(item); continue }
        if (!match(item, /^[^:]+:/)) bad("flow map item `" item "` has no key")
        k = unq(substr(item, 1, RLENGTH - 1))
        item = trim(substr(item, RLENGTH + 1))
        if (item ~ /^[\[{]/) bad("`" k "` holds a list or map; a flow map takes single values only")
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
        rest = trim(substr(item, RLENGTH + 1))
        if (rest == "") bad("nesting deeper than one level is outside the supported subset")
        value(parent "." k, rest)
        next
      }
      bad("outside the supported YAML subset")
    }
    END { if (!failed) close_parent() }
  ' "$PROFILE"
}

load_profile() {
  [ -f "$PROFILE" ] || return 1
  P=$(read_profile) || die "cannot read $PROFILE"
  # The error is the last line, after whatever was read before the slip.
  slip=$(printf '%s\n' "$P" | sed -n 's/^!//p')
  [ -z "$slip" ] || die ".tientien/profile.yaml line $slip"
  return 0
}

# Lookups in the normalized profile $P.
get() { printf '%s\n' "$P" | awk -v k="$1" 'index($0, k "=") == 1 { print substr($0, length(k) + 2); exit }'; }
items() { printf '%s\n' "$P" | awk -v k="$1" 'index($0, k "[]=") == 1 { print substr($0, length(k) + 4) }'; }
subkeys() { printf '%s\n' "$P" | awk -v k="$1." 'index($0, k) == 1 { s = substr($0, length(k) + 1); sub(/(\[\])?=.*$/, "", s); if (!(s in seen)) { seen[s] = 1; print s } }'; }
type_of() { get "@$1"; }

if [ "$CMD" = profile ]; then
  load_profile || die "no .tientien/profile.yaml in $ROOT"
  printf '%s\n' "$P"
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

# SPEC R37: the profile's format version. Never edits the profile: it names
# the upgrade for the user (or the agent, after the user's yes) to apply.
SCHEMA=1
schema=$(get schema)
case $schema in
  '') problem "profile: no \`schema\` (written before v0.4); upgrade: add \`schema: $SCHEMA\` as the first line (SPEC R37)" ;;
  "$SCHEMA") ;;
  *[!0-9]*) problem "profile: \`schema\` must be a whole number, not \`$schema\`" ;;
  *) [ "$schema" -gt "$SCHEMA" ] && problem "profile: \`schema: $schema\` is newer than this tientien-mode knows ($SCHEMA); update the plugin" ;;
esac

for key in done authority plans language bricks; do
  [ -n "$(type_of "$key")" ] || problem "profile: missing \`$key\`"
done
for pair in authority:list templates:map data_consent:list hooks:map roles:map tests:list bricks:list size_tiers:map stack:list overrides:map; do
  key=${pair%%:*}
  want=${pair#*:}
  t=$(type_of "$key")
  if [ -n "$t" ] && [ "$t" != "$want" ]; then
    case $want in list) what="a list" ;; *) what="a mapping" ;; esac
    problem "profile: \`$key\` must be $what"
  fi
done

if [ -n "$(type_of language)" ] && { [ -z "$(get language.chat)" ] || [ -z "$(get language.files)" ]; }; then
  problem "profile: \`language\` needs \`chat\` and \`files\`"
fi
if [ "$(type_of templates)" = map ] && [ -z "$(get templates.plan)" ]; then
  problem "profile: missing \`templates.plan\`"
fi

plans=$(get plans)
case $plans in
  *[[:space:]\#\"\']*) problem "profile: session hook cannot read \`plans: $plans\`" ;;
  *) [ -n "$plans" ] && [ -f "$ROOT/$plans" ] && problem "profile: \`plans\` must be a directory" ;;
esac

{
  items authority
  for k in $(subkeys templates); do get "templates.$k"; done
  get workflow
} | while IFS= read -r path; do
  [ -n "$path" ] || continue
  [ -e "$ROOT/$path" ] || printf 'profile: path not found `%s`\n' "$path"
done >"${TMPDIR:-/tmp}/tt_check.$$"
while IFS= read -r line; do problem "$line"; done <"${TMPDIR:-/tmp}/tt_check.$$"
rm -f "${TMPDIR:-/tmp}/tt_check.$$"

# Git keeps no empty folder, so a fresh clone may lack these two: a note.
for key in plans decisions; do
  path=$(get "$key")
  [ -z "$path" ] || [ -e "$ROOT/$path" ] ||
    printf '%s: note: no folder `%s` yet (`%s`); the first file in it creates it\n' "$ME" "$path" "$key"
done

for hook in $(subkeys hooks); do
  case $hook in
    session_state | context_budget | halt_guard | friction)
      case $(get "hooks.$hook") in
        on | off | true | false | yes | no) ;;
        *) problem "profile: hook \`$hook\` must be on or off, not \`$(get "hooks.$hook")\`" ;;
      esac
      ;;
    *) problem "profile: unknown hook \`$hook\` (known: session_state, context_budget, halt_guard, friction)" ;;
  esac
done

for key in context_window context_budget; do
  v=$(get "$key")
  [ -n "$(type_of "$key")" ] || continue
  if ! printf '%s' "$v" | grep -Eq '^[0-9][0-9_,]*[kKmM]?$' || ! printf '%s' "$v" | grep -q '[1-9]'; then
    problem "profile: \`$key\` must be a token count above 0 like 200000 or 1m, not \`$v\`"
  fi
done

# SPEC R30: size tier file counts, small below large.
if [ "$(type_of size_tiers)" = map ]; then
  small=$(get size_tiers.small)
  large=$(get size_tiers.large)
  for k in $(subkeys size_tiers); do
    case $k in small | large) ;; *) problem "profile: unknown size tier \`$k\` (known: small, large)" ;; esac
  done
  case "$small$large" in
    *[!0-9]* | '') problem "profile: \`size_tiers\` needs whole numbers \`small\` and \`large\`" ;;
    *) [ "$small" -lt "$large" ] || problem "profile: \`size_tiers.small\` must be below \`size_tiers.large\`" ;;
  esac
fi

# SPEC R35: a role on another runtime (catalog `runtimes`) sends diffs to
# its provider. SPEC R34: bricks the profile lists are catalog bricks.
CATALOG="$SKILL/catalog/bricks.yaml"
if [ -f "$CATALOG" ]; then
  second=$(awk '
    { sub(/\r$/, "") }
    /^[^ \t#]/ { inside = ($0 ~ /^runtimes:/) }
    inside && /^  [A-Za-z0-9_-]+:/ { name = $1; sub(/:$/, "", name); prov[name] = name }
    inside && /^    provider:/ { v = $0; sub(/^    provider:[ \t]*/, "", v); sub(/[ \t]+#.*$/, "", v); prov[name] = v }
    END { for (n in prov) print n "=" prov[n] }
  ' "$CATALOG")
  known=$(awk '
    { sub(/\r$/, "") }
    /^[^ \t#]/ { inside = ($0 ~ /^bricks:/) }
    inside && /^  [A-Za-z0-9_-]+:/ { name = $1; sub(/:$/, "", name); print name }
  ' "$CATALOG")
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
  consent=$(items data_consent)
  # SPEC R9-R10: `overrides` names capabilities the catalog has.
  caps=$(awk '
    { sub(/\r$/, "") }
    /^[^ \t#]/ { inside = ($0 ~ /^(capabilities|helpers):/) }
    inside && /^  [A-Za-z0-9_-]+:/ { name = $1; sub(/:$/, "", name); print name }
  ' "$CATALOG")
  for cap in $(subkeys overrides); do
    if printf '%s\n' "$caps" | grep -qxF "$cap"; then
      use=$(get "overrides.$cap")
      if [ -n "$(items "overrides.$cap")" ] || [ "$use" = "[]" ]; then
        problem "profile: \`overrides.$cap\` must be one skill or agent, not a list"
        continue
      fi
      provider=$(second_provider "$use")
      [ -z "$provider" ] || printf '%s\n' "$consent" | grep -qxF "$provider" ||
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
      problem "profile: \`overrides.$cap\` is not a capability in catalog/bricks.yaml"
    fi
  done
  for brick in $(items bricks); do
    printf '%s\n' "$known" | grep -qxF "$brick" && continue
    case $brick in
      codex) problem "profile: brick \`codex\` is now \`codex-plugin\` (SPEC R34); rename it in \`bricks\`" ;;
      *) problem "profile: brick \`$brick\` is not in catalog/bricks.yaml" ;;
    esac
  done
  for role in $(subkeys roles); do
    for entry in $(get "roles.$role") $(items "roles.$role"); do
      vendor=$(printf '%s' "$entry" | sed 's/[-:@].*$//')
      provider=$(printf '%s\n' "$second" | awk -v v="$vendor" -F= '$1 == v { print $2 }')
      [ -n "$provider" ] || continue
      if ! printf '%s\n' "$consent" | grep -qxF "$provider"; then
        problem "profile: role \`$role\` runs on \`$vendor\`, but \`$provider\` is not in \`data_consent\` (SPEC R35)"
      fi
    done
  done
fi

# Hook commands in the project's Claude Code settings point at real files.
SETTINGS="$ROOT/.claude/settings.json"
if [ -f "$SETTINGS" ]; then
  awk '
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
    }' "$SETTINGS" | while IFS= read -r ref; do
    [ -f "$ROOT/$ref" ] || printf 'settings.json: hook script not found `%s`\n' "$ref"
  done >"${TMPDIR:-/tmp}/tt_check.$$"
  while IFS= read -r line; do problem "$line"; done <"${TMPDIR:-/tmp}/tt_check.$$"
  rm -f "${TMPDIR:-/tmp}/tt_check.$$"
fi

# SPEC R15: one TIENTIEN:BEGIN / TIENTIEN:END pair, in that order.
for doc in AGENTS.md CLAUDE.md; do
  [ -f "$ROOT/$doc" ] || continue
  state=$(awk '
    /<!-- TIENTIEN:BEGIN -->/ { b++; if (!bl) bl = NR }
    /<!-- TIENTIEN:END -->/ { e++; if (!el) el = NR }
    END {
      if (b + e == 0) print "none"
      else if (b != 1 || e != 1) print "count"
      else if (bl > el) print "order"
      else print "ok"
    }' "$ROOT/$doc")
  case $state in
    count) problem "$doc: needs exactly one TIENTIEN:BEGIN and one TIENTIEN:END marker" ;;
    order) problem "$doc: TIENTIEN:END comes before TIENTIEN:BEGIN" ;;
  esac
done

if [ -n "$problems" ]; then
  printf '%s\n' "$problems" | sed '/^$/d' | sed "s/^/$ME: /"
  exit 1
fi
printf '%s: ok\n' "$ME"
