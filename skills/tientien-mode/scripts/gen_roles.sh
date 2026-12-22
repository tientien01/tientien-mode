#!/bin/sh
# gen_roles: write per-vendor subagent files from tientien-mode's roles/.
# POSIX sh with awk and sed (SPEC R54).
#
# roles/<name>.md (vendor-free: name, description, tools level, body) becomes
# .claude/agents/tt-<name>.md (Claude Code) and .codex/agents/tt-<name>.toml
# (Codex). The profile's `roles` picks each vendor's model and reasoning
# effort per role (`claude`, `claude-<model>`, `codex`, `codex:<model>`, any
# with `@<effort>`; a list tries entries in order).
#
#   sh gen_roles.sh [--root DIR] [--skill DIR] [--check]   write (or check)
#   sh gen_roles.sh runtime <role> <vendor> [--root DIR]   "<model|-> <effort|->"
#   sh gen_roles.sh role-text <role> [--root DIR] [--skill DIR]
#
# --check writes nothing and exits 1 when a generated file is missing or
# stale. Bad input is one line on stderr, exit 2.

ME=gen_roles
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

here=$(dirname "$(printf '%s' "$0" | tr '\\' '/')")
ROOT=.
SKILL="$here/.."
CMD=generate
CHECK=""
ARG1=""
ARG2=""
while [ $# -gt 0 ]; do
  case $1 in
    --root) ROOT=${2:?--root needs a folder} && shift ;;
    --skill) SKILL=${2:?--skill needs a folder} && shift ;;
    --check) CHECK=1 ;;
    runtime | role-text) CMD=$1 ;;
    -*) die "unknown option \`$1\`" ;;
    *)
      if [ -z "$ARG1" ]; then
        ARG1=$1
      elif [ -z "$ARG2" ]; then
        ARG2=$1
      else
        die "unknown argument \`$1\`"
      fi
      ;;
  esac
  shift
done
abs() { (cd "$(printf '%s' "$1" | tr '\\' '/')" 2>/dev/null && pwd -P); }
ROOT_IN=$ROOT
ROOT=$(abs "$ROOT") || die "no folder $ROOT_IN"
SKILL_IN=$SKILL
SKILL=$(abs "$SKILL") || die "no folder $SKILL_IN"

PROFILE_LINES=""
if [ -f "$ROOT/.tientien/profile.yaml" ]; then
  PROFILE_LINES=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
fi

# "<model|-> <effort|->" of the role's first entry for `vendor`; nothing when
# no entry is for that vendor; "!<why>" when an entry cannot be read. A role
# the profile's `roles` leaves out runs as `lead` (short form).
runtime() {
  rt_role=$1
  printf '%s\n' "$PROFILE_LINES" | awk -v role="$1" '
    index($0, "roles." role "=") == 1 || index($0, "roles." role "[]=") == 1 { found = 1; exit }
    END { exit found ? 0 : 1 }' || rt_role=lead
  printf '%s\n' "$PROFILE_LINES" | awk -v role="$rt_role" -v vendor="$2" '
    index($0, "roles." role "=") == 1 || index($0, "roles." role "[]=") == 1 {
      entry = $0; sub(/^[^=]*=/, "", entry)
      if (entry == "" || entry == "[]") next
      if (entry !~ /^(claude|codex)([-:][A-Za-z0-9_.-]+)?(@[A-Za-z0-9_]+)?$/) {
        print "!profile roles: cannot read runtime `" entry "`"; exit
      }
      v = entry; sub(/[-:@].*$/, "", v)
      rest = substr(entry, length(v) + 1)
      effort = "-"
      if ((at = index(rest, "@")) > 0) { effort = substr(rest, at + 1); rest = substr(rest, 1, at - 1) }
      if (effort != "-" && effort !~ /^(none|minimal|low|medium|high|xhigh)$/) {
        print "!profile roles: effort in `" entry "` not in none, minimal, low, medium, high, xhigh"; exit
      }
      model = (rest == "") ? "-" : substr(rest, 2)
      if (v == vendor) { print model " " effort; exit }
    }'
}

# Front matter value of roles/<name>.md.
meta() {
  awk -v key="$2" '{ sub(/\r$/, "") }
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { exit }
    index($0, key ":") == 1 { v = substr($0, length(key) + 2); sub(/^[ \t]+/, "", v); print v; exit }' "$1"
}

# Lines of stdin without leading and trailing blank lines.
strip() {
  awk '{ sub(/\r$/, "") } NF { started = 1 } started { lines[++n] = $0 }
    END { while (n > 0 && lines[n] ~ /^[ \t]*$/) n--; for (i = 1; i <= n; i++) print lines[i] }'
}

body() { awk '{ sub(/\r$/, "") } n >= 2 { print; next } $0 == "---" { n++ }' "$1" | strip; }

role_problem() {
  [ "$(sed -n '1p' "$1" | tr -d '\r')" = "---" ] || {
    echo "$1: no front matter between --- lines"
    return
  }
  keys=$(awk '{ sub(/\r$/, "") } NR == 1 { next } $0 == "---" { exit }
    /^[A-Za-z_]+:/ { k = $0; sub(/:.*/, "", k); print k }' "$1" | sort | tr '\n' ' ')
  case "$keys|$(meta "$1" tools)" in
    "description name tools |read-only" | "description name tools |run-only") ;;
    "description name tools |tests-only" | "description name tools |write-own-scope") ;;
    *) echo "$1: need name, description, tools in [read-only, run-only, tests-only, write-own-scope]" ;;
  esac
}

claude_tools() {
  case $1 in
    read-only | run-only) echo "Read, Grep, Glob, Bash" ;; # read-only: git diff (R19)
    *) echo "Read, Grep, Glob, Edit, Write, Bash" ;;
  esac
}

permissions() {
  case $1 in
    read-only) echo "read-only. Run only commands that read (git diff, git log, git status, ls); do not edit files or run commands that change state." ;;
    run-only) echo "run commands to gather evidence; do not edit files." ;;
    tests-only) echo "edit test files only; run the tests." ;;
    write-own-scope) echo "edit files in the task card's scope only; run the done command." ;;
  esac
}

# The role text every vendor's file carries.
role_text() {
  case "$SKILL/" in
    "$ROOT"/*) printf 'Read `%s` before anything else.\n' "${SKILL#"$ROOT"/}/worker.md" ;;
    # installed as a plugin, outside the project: copy the worker rules in
    *) printf 'Worker rules:\n\n' && strip <"$SKILL/worker.md" ;;
  esac
  printf '\nPermissions: %s\n\n' "$(permissions "$(meta "$1" tools)")"
  body "$1"
}

json() { printf '"%s"' "$(printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g')"; }

case $CMD in
  runtime)
    [ -n "$ARG1" ] && [ -n "$ARG2" ] || die "usage: gen_roles.sh runtime <role> <vendor>"
    rt=$(runtime "$ARG1" "$ARG2")
    case $rt in '!'*) die "${rt#!}" ;; esac
    printf '%s\n' "$rt"
    exit 0
    ;;
  role-text)
    file="$SKILL/roles/$ARG1.md"
    [ -f "$file" ] || die "unknown role \`$ARG1\`"
    why=$(role_problem "$file")
    [ -z "$why" ] || die "$why"
    role_text "$file"
    exit 0
    ;;
esac

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
stale=0
for file in "$SKILL"/roles/*.md; do
  [ -f "$file" ] || continue
  why=$(role_problem "$file")
  [ -z "$why" ] || die "$why"
  name=$(meta "$file" name)
  description=$(meta "$file" description)
  role_text "$file" >"$TMP/text"
  if grep -q "'''" "$TMP/text"; then die "$file: body may not contain ''' (TOML literal string)"; fi
  header="Generated by tientien-mode scripts/gen_roles.sh from roles/$name.md; edit that file."

  rt=$(runtime "$name" claude)
  case $rt in '!'*) die "${rt#!}" ;; esac
  model=${rt%% *}
  [ -n "$model" ] && [ "$model" != - ] || model=inherit
  {
    printf -- '---\nname: tt-%s\ndescription: %s\ntools: %s\nmodel: %s\n---\n\n' \
      "$name" "$(json "$description")" "$(claude_tools "$(meta "$file" tools)")" "$model"
    printf '<!-- %s -->\n\n' "$header"
    cat "$TMP/text"
  } >"$TMP/claude"

  rt=$(runtime "$name" codex)
  case $rt in '!'*) die "${rt#!}" ;; esac
  model=${rt%% *}
  effort=${rt#* }
  {
    printf '# %s\nname = %s\ndescription = %s\n' "$header" "$(json "tt-$name")" "$(json "$description")"
    [ -z "$model" ] || [ "$model" = - ] || printf 'model = %s\n' "$(json "$model")"
    [ -z "$rt" ] || [ "$effort" = - ] || printf 'model_reasoning_effort = %s\n' "$(json "$effort")"
    printf "developer_instructions = '''\n"
    cat "$TMP/text"
    printf "'''\n"
  } >"$TMP/codex"

  for pair in "claude:.claude/agents/tt-$name.md" "codex:.codex/agents/tt-$name.toml"; do
    src="$TMP/${pair%%:*}"
    rel=${pair#*:}
    if [ -f "$ROOT/$rel" ] && cmp -s "$src" "$ROOT/$rel"; then continue; fi
    if [ -n "$CHECK" ]; then
      printf '%s: stale %s\n' "$ME" "$rel"
      stale=1
      continue
    fi
    mkdir -p "$(dirname "$ROOT/$rel")"
    cp "$src" "$ROOT/$rel"
    printf '%s: wrote %s (%s bytes)\n' "$ME" "$rel" "$(wc -c <"$src" | tr -d ' ')"
  done
done
exit "$stale"
