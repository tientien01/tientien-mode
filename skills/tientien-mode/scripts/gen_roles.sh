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
slashes "$ROOT"
ROOT_IN=$ROOT
ROOT=$(cd "$R" 2>/dev/null && pwd -P) || die "no folder $ROOT_IN"
slashes "$SKILL"
SKILL_IN=$SKILL
SKILL=$(cd "$R" 2>/dev/null && pwd -P) || die "no folder $SKILL_IN"

NL='
'
PROFILE_LINES=""
if [ -f "$ROOT/.tientien/profile.yaml" ]; then
  PROFILE_LINES=$(sh "$here/tt_check.sh" profile --root "$ROOT") || exit 2
fi

# awk: runtime(role, vendor) is "<model|-> <effort|->" of the role's first
# entry for `vendor`; "" when no entry is for that vendor; "!<why>" when an
# entry cannot be read. A role the profile's `roles` leaves out runs as `lead`
# (short form). Reads the profile's lines first (part=profile).
RUNTIME='
  part == "profile" { profile[++np] = $0; next }
  function entry_of(line, role) {
    return index(line, "roles." role "=") == 1 || index(line, "roles." role "[]=") == 1
  }
  function runtime(role, vendor,    i, found, entry, v, rest, effort, at, model) {
    for (i = 1; i <= np; i++) if (entry_of(profile[i], role)) found = 1
    if (!found) role = "lead"
    for (i = 1; i <= np; i++) {
      if (!entry_of(profile[i], role)) continue
      entry = profile[i]; sub(/^[^=]*=/, "", entry)
      if (entry == "" || entry == "[]") continue
      if (entry !~ /^(claude|codex)([-:][A-Za-z0-9_.-]+)?(@[A-Za-z0-9_]+)?$/)
        return "!profile roles: cannot read runtime `" entry "`"
      v = entry; sub(/[-:@].*$/, "", v)
      rest = substr(entry, length(v) + 1)
      effort = "-"
      if ((at = index(rest, "@")) > 0) { effort = substr(rest, at + 1); rest = substr(rest, 1, at - 1) }
      if (effort != "-" && effort !~ /^(none|minimal|low|medium|high|xhigh|max)$/)
        return "!profile roles: effort in `" entry "` not in none, minimal, low, medium, high, xhigh, max"
      model = (rest == "") ? "-" : substr(rest, 2)
      # `claude-opus` is the alias, `claude-opus-5-6` a full name
      if (v == "claude" && model ~ /^[a-z]+-[0-9]/) model = "claude-" model
      if (v == vendor) return model " " effort
    }
    return ""
  }'

# awk: reads worker.md (part=worker, when its rules are copied in), then role
# files (part=role). With TT_OUT empty it prints the role text and a `.`, else
# it writes $TT_OUT/<n>.claude and $TT_OUT/<n>.codex per role and prints the
# role names, one per line. A line "!<why>" names what stops the run.
ROLES='
  BEGIN { out = ENVIRON["TT_OUT"] }
  { sub(/\r$/, "") }
  # Lines without leading and trailing blank lines.
  part == "worker" { if (NF || nw) worker[++nw] = $0; next }
  FNR == 1 { finish(); start() }
  FNR == 1 { if ($0 != "---") why = file ": no front matter between --- lines"; next }
  $0 == "---" && fences < 2 { fences++; next }
  fences == 1 {
    if (match($0, /^[A-Za-z_]+:/)) {
      key = substr($0, 1, RLENGTH - 1)
      nkeys++; times[key]++
      if (times[key] == 1) { value = substr($0, RLENGTH + 1); sub(/^[ \t]+/, "", value); meta[key] = value }
    }
    next
  }
  { if (NF || nb) body[++nb] = $0 }
  END { finish(); if (out == "") printf "." }

  function start() {
    file = FILENAME; why = ""; fences = 1; nkeys = 0; nb = 0
    split("", times); split("", meta); split("", body)
  }
  function trimmed(lines, n) {
    while (n > 0 && lines[n] ~ /^[ \t]*$/) n--
    return n
  }
  function json(s) { gsub(/[\\"]/, "\\\\&", s); return "\"" s "\"" }
  function finish(    i, n, text, tools, name, header, rt, r, dst) {
    if (file == "" || stopped) return
    tools = meta["tools"]
    if (why == "" && (nkeys != 3 || times["name"] != 1 || times["description"] != 1 || times["tools"] != 1 || !(tools in PERMIT)))
      why = file ": need name, description, tools in [read-only, run-only, tests-only, write-own-scope]"
    if (why != "") { stop(why); return }
    # The role text every vendor file carries.
    if (ENVIRON["TT_INTRO"] != "") text = ENVIRON["TT_INTRO"] "\n"
    else {
      text = "Worker rules:\n\n"
      n = trimmed(worker, nw)
      for (i = 1; i <= n; i++) text = text worker[i] "\n"
    }
    text = text "\nPermissions: " PERMIT[tools] "\n\n"
    n = trimmed(body, nb)
    for (i = 1; i <= n; i++) text = text body[i] "\n"
    if (out == "") { printf "%s", text; return }

    if (index(text, "\047\047\047")) { stop(file ": body may not contain \047\047\047 (TOML literal string)"); return }
    name = meta["name"]
    header = "Generated by tientien-mode scripts/gen_roles.sh from roles/" name ".md; edit that file."
    role++
    rt = runtime(name, "claude")
    if (rt ~ /^!/) { stop(substr(rt, 2)); return }
    split(rt, r, " ")
    dst = out "/" role ".claude"
    printf "---\nname: tt-%s\ndescription: %s\ntools: %s\nmodel: %s\n%s---\n\n<!-- %s -->\n\n%s", name, \
      json(meta["description"]), (tools ~ /^(read|run)-only$/ ? "Read, Grep, Glob, Bash, Skill" : "Read, Grep, Glob, Edit, Write, Bash, Skill"), \
      (rt == "" || r[1] == "-" ? "inherit" : r[1]), \
      (rt == "" || r[2] ~ /^(-|none|minimal)$/ ? "" : "effort: " r[2] "\n"), header, text >dst # read-only: git diff (R19)
    close(dst)
    rt = runtime(name, "codex")
    if (rt ~ /^!/) { stop(substr(rt, 2)); return }
    split(rt, r, " ")
    dst = out "/" role ".codex"
    printf "# %s\nname = %s\ndescription = %s\n", header, json("tt-" name), json(meta["description"]) >dst
    if (rt != "" && r[1] != "-") printf "model = %s\n", json(r[1]) >dst
    if (rt != "" && r[2] != "-") printf "model_reasoning_effort = %s\n", json(r[2]) >dst
    printf "developer_instructions = \047\047\047\n%s\047\047\047\n", text >dst
    close(dst)
    print name
  }
  function stop(why) { print "!" why; stopped = 1 }
  BEGIN {
    PERMIT["read-only"] = "read-only. Run only commands that read (git diff, git log, git status, ls); do not edit files or run commands that change state."
    PERMIT["run-only"] = "run commands to gather evidence; do not edit files."
    PERMIT["tests-only"] = "edit test files only; run the tests."
    PERMIT["write-own-scope"] = "edit files in the task card\047s scope only; run the done command."
  }'

# roles OUT FILE...: runs the two over the role files.
roles() {
  TT_OUT=$1
  shift
  TT_INTRO=
  worker=/dev/null
  case "$SKILL/" in
    "$ROOT"/*) TT_INTRO="Read \`${SKILL#"$ROOT"/}/worker.md\` before anything else." ;;
    # installed as a plugin, outside the project: copy the worker rules in
    *) worker="$SKILL/worker.md" ;;
  esac
  export TT_INTRO TT_OUT
  printf '%s\n' "$PROFILE_LINES" |
    awk "$RUNTIME$ROLES" part=profile - part=worker "$worker" part=role "$@"
}

case $CMD in
  runtime)
    [ -n "$ARG1" ] && [ -n "$ARG2" ] || die "usage: gen_roles.sh runtime <role> <vendor>"
    rt=$(printf '%s\n' "$PROFILE_LINES" | awk -v role="$ARG1" -v vendor="$ARG2" "$RUNTIME"'
      END { print runtime(role, vendor) }' part=profile -)
    case $rt in '!'*) die "${rt#!}" ;; esac
    printf '%s\n' "$rt"
    exit 0
    ;;
  role-text)
    file="$SKILL/roles/$ARG1.md"
    [ -f "$file" ] || die "unknown role \`$ARG1\`"
    [ -s "$file" ] || die "$file: no front matter between --- lines"
    text=$(roles "" "$file")
    text=${text%.}
    case $text in '!'*) die "${text#!}" ;; esac
    printf '%s' "$text"
    exit 0
    ;;
esac

TMP=$(mktemp -d) || die "cannot make a temporary folder"
trap 'rm -rf "$TMP"' EXIT
stale=0
empty=
set --
for file in "$SKILL"/roles/*.md; do
  [ -f "$file" ] || continue
  [ -s "$file" ] || { empty=$file && break; }
  set -- "$@" "$file"
done
names=
[ $# -eq 0 ] || names=$(roles "$TMP" "$@")
[ -z "$empty" ] || names="$names${names:+$NL}!$empty: no front matter between --- lines"

# True when every file is there and as generated: one comparison for all, with
# a line no file can hold after each.
all_same() {
  printf '%s\n' "$TMP" >"$TMP/mark"
  set -- # what was generated, then what is there
  i=0
  for pass in new old; do
    i=0
    left=$names
    while [ -n "$left" ]; do
      name=${left%%"$NL"*}
      i=$((i + 1))
      case $name in '!'*) return 1 ;; esac
      if [ "$pass" = new ]; then
        set -- "$@" "$TMP/$i.claude" "$TMP/mark" "$TMP/$i.codex" "$TMP/mark"
      else
        [ -f "$ROOT/.claude/agents/tt-$name.md" ] && [ -f "$ROOT/.codex/agents/tt-$name.toml" ] || return 1
        set -- "$@" "$ROOT/.claude/agents/tt-$name.md" "$TMP/mark" "$ROOT/.codex/agents/tt-$name.toml" "$TMP/mark"
      fi
      case $left in *"$NL"*) left=${left#*"$NL"} ;; *) left= ;; esac
    done
    [ "$pass" = old ] || { cat "$@" >"$TMP/all" && set --; }
  done
  cat "$@" | cmp -s - "$TMP/all"
}
[ -z "$names" ] || ! all_same || exit 0

# Bytes of the generated file $1, in R; counted for all at the first call.
size_of() {
  [ -n "$sizes" ] || sizes=$(cd "$TMP" && wc -c ./*.claude ./*.codex)
  while read -r R name_of; do
    [ "$name_of" != "./$1" ] || return 0
  done <<EOF
$sizes
EOF
}
sizes=
i=0
while [ -n "$names" ]; do
  name=${names%%"$NL"*}
  case $names in *"$NL"*) names=${names#*"$NL"} ;; *) names= ;; esac
  case $name in '!'*) die "${name#!}" ;; esac
  i=$((i + 1))
  for pair in "claude:.claude/agents/tt-$name.md" "codex:.codex/agents/tt-$name.toml"; do
    src="$TMP/$i.${pair%%:*}"
    rel=${pair#*:}
    if [ -f "$ROOT/$rel" ] && cmp -s "$src" "$ROOT/$rel"; then continue; fi
    if [ -n "$CHECK" ]; then
      printf '%s: stale %s\n' "$ME" "$rel"
      stale=1
      continue
    fi
    dir="$ROOT/${rel%/*}"
    [ -d "$dir" ] || mkdir -p "$dir"
    cp "$src" "$ROOT/$rel"
    size_of "$i.${pair%%:*}"
    printf '%s: wrote %s (%s bytes)\n' "$ME" "$rel" "$R"
  done
done
exit "$stale"
