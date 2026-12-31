#!/bin/sh
# tt-report: check that a report shows the code as it is (SPEC R22).
# POSIX sh with git, awk and sed (SPEC R54). Reads only; runs no command of the report.
#
#   sh tt_report.sh [--at COMMIT] <report.md>...
#
# Fails (exit 1) when
#   - a piece of code differs from the lines its link names: the link `(path#L12)` or
#     `(path#L12-L20)` is on the last line before the code block;
#   - a link names a file or a line that does not exist, or has a form not read here
#     (a title, `<...>`, brackets or a drive in the path);
#   - code in a language stands without such a link;
#   - a part (`## `) shows code and gives no command to check it (a `sh` block without
#     such a link), nor `<!-- no check: <reason> -->`;
#   - no number stands in the paragraph before a command: say how long it takes.
# Notes, which fail nothing: an ID such as D34 in a paragraph without a link, `a.sh:12`
# written as text, a `[text][name]` link, and code that has changed since the report.
# What it cannot see: a `text` block without a link that holds wrong code.
#
# A report with uncommitted changes is compared with the files of today, a committed
# one with its own last commit; what differs there is right when it holds at the commit
# that added the report. So neither later work nor the user's word on the status line makes
# an old report wrong. `--at` names one commit in place of these. Exit 2 on bad input.

ME=tt-report
die() {
  printf '%s: %s\n' "$ME" "$1" >&2
  exit 2
}

AT=
while [ $# -gt 0 ]; do
  case $1 in
    --at)
      [ -n "${2:-}" ] || die "--at needs a commit"
      AT=$2
      shift
      ;;
    -*) die "unknown option $1" ;;
    *) break ;;
  esac
  shift
done
[ $# -gt 0 ] || die "usage: sh tt_report.sh [--at COMMIT] <report.md>..."

TEMP=$(mktemp -d) || die "no temporary folder"
trap 'rm -rf "$TEMP"' EXIT
trap 'exit 2' HUP INT TERM

# One line per finding, fields split by a tab:
#   link <line> <path> <first> <last>    piece <line> <path> <first> <last> <file>
#   bad <line> <what>                    note <line> <what>
# The code of a piece goes to a file of its own.
read_report() {
  LC_ALL=C awk -v out="$TEMP/shown" '
    function para_end() {
      if (id != "" && !linked) print "note\t" idline "\t" id " without a link"
      id = ""; linked = 0
    }
    function part_end() {
      if (code && !command) print "bad\t" part "\tshows code and no check"
      code = command = 0
    }
    BEGIN { OFS = "\t" }
    { sub(/\r$/, "") }
    fence != "" {
      line = $0
      sub(/^[ \t]+/, "", line)
      if (index(line, fence) == 1 && line ~ /^(`+|~+)[ \t]*$/) { fence = ""; if (file != "") close(file); file = ""; next }
      if (file != "") { sub("^" pad, ""); print > file }
      next
    }
    # A list item may open with the block: its marker counts as indent.
    match($0, /^[ \t]*([-*+]|[0-9]+[.)])[ \t]+/) && substr($0, RLENGTH + 1) ~ /^(```|~~~)/ {
      pad = ""; for (i = 0; i < RLENGTH; i++) pad = pad " "
      $0 = pad substr($0, RLENGTH + 1)
    }
    /^[ \t]*>[> \t]*(```|~~~)/ { print "bad", NR, "a code block inside a quote is not read: take it out of the quote" }
    /^[ \t]*(```|~~~)/ {
      para_end()
      pad = $0; sub(/[`~].*/, "", pad)
      line = substr($0, length(pad) + 1)
      match(line, /^(`+|~+)/); fence = substr(line, 1, RLENGTH); opened = NR
      lang = substr(line, RLENGTH + 1); sub(/^[ \t]+/, "", lang); sub(/[ \t{].*/, "", lang)
      if (path != "") {
        n++; file = out "-" n; printf "" > file; code = 1
        print "piece", NR, path, first, last, file
      } else if (lang ~ /^(sh|bash|shell|console|powershell|pwsh)$/) {
        command = 1
        if (!timed) print "bad", NR, "a command without its time in the paragraph before it"
      } else if (lang !~ /^(text|txt|output|mermaid|diff|json|markdown|md)?$/)
        print "bad", NR, "code without a link on the line before it: [text](path#L<line>)"
      path = ""; timed = 0
      next
    }
    /^[ \t]*$/ { para_end(); blank = 1; next }
    {
      if (blank) timed = 0
      blank = 0; path = ""
    }
    /^## / { part_end(); part = NR }
    /<!-- no check: *[^ >-]/ { command = 1 }
    {
      if ($0 ~ /[0-9]/) timed = 1
      text = $0
      gsub(/`[^`]*`/, "", text)
      rest = text
      if (rest ~ /\][ ]?\[[^]]+\]/) print "note", NR, "a [text][name] link is not checked"
      while (i = index(rest, "](")) {
        rest = substr(rest, i + 2)
        linked = 1
        if (rest ~ /^([A-Za-z][A-Za-z0-9+.-]+:|#)/) continue
        if (!match(rest, /^[^()<> \t]+\)/)) {
          print "bad", NR, "a link not read here: write [text](path#L<line>), a space as %20"
          continue
        }
        target = substr(rest, 1, RLENGTH - 1)
        anchor = ""
        if (hash = index(target, "#")) { anchor = substr(target, hash + 1); target = substr(target, 1, hash - 1) }
        gsub(/%20/, " ", target)
        a = b = 0
        if (anchor ~ /^L[0-9]+(-L?[0-9]+)?$/) {
          a = substr(anchor, 2) + 0; b = a
          if (match(anchor, /-L?/)) b = substr(anchor, RSTART + RLENGTH) + 0
          path = target; first = a; last = (anchor ~ /-/) ? b : 0
        } else if (anchor ~ /^L[0-9]/) print "bad", NR, "a line not read here: #" anchor ", write #L12 or #L12-L20"
        print "link", NR, target, a, b
      }
      plain = text
      gsub(/\]\([^()]*\)/, "]", plain)
      if (id == "" && match(" " plain " ", /[^A-Za-z0-9_\/.-][DRP][0-9]+[^A-Za-z0-9_\/-]/)) {
        id = substr(" " plain " ", RSTART + 1, RLENGTH - 2); idline = NR
      }
      if (match($0, /[A-Za-z0-9_\/.-]*[A-Za-z0-9_]\.(sh|py|js|ts|tsx|go|rs|java|c|cpp|rb|yaml|yml|toml|json|md):[0-9]+/))
        print "note", NR, substr($0, RSTART, RLENGTH) " is no link: write [text](path#L<line>)"
    }
    END {
      para_end(); part_end()
      if (fence != "") print "bad", opened, "a code block is not closed"
    }
  ' "$1"
}

# Lines end in LF, the last one too. Not `sed`: BSD sed reads `\r` as the letter r.
plain() { LC_ALL=C awk '{ sub(/\r$/, ""); print }' "$@"; }
# The file a link names, as it was at $base, into $TEMP/then.
get() {
  : >"$TEMP/then"
  if [ "$base" = today ]; then
    [ -e "$dir/$1" ] || return 1
    [ -d "$dir/$1" ] || plain "$dir/$1" >"$TEMP/then"
  else
    # `./` makes git count from this folder; the variables keep Git Bash off the path.
    if (CDPATH='' cd "$dir" >/dev/null && MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' git show "$base:./$1") >"$TEMP/raw" 2>/dev/null; then
      plain "$TEMP/raw" >"$TEMP/then"
    else
      [ -d "$dir/$1" ] # the folder of the repository itself has no name in git
    fi
  fi
}
plural() { [ "$1" -eq 1 ] && printf '1 %s' "$2" || printf '%s %ss' "$1" "$2"; }

# What is wrong with a link or a piece at $base, in $say (empty: nothing).
look() { # kind path first last file
  say=
  if ! get "$2"; then
    say="no file $2"
  elif [ "$1" = link ]; then
    has=$(awk 'END { print NR }' "$TEMP/then")
    [ "$4" -le "$has" ] || say="$2 has $has lines, not $4"
  else
    long=$(awk 'END { print NR }' "$5")
    end=$(($3 + long - 1))
    if [ "$4" -gt 0 ] && [ "$long" -ne $(($4 - $3 + 1)) ]; then
      say="shows $(plural "$long" line), the link names $(($4 - $3 + 1))"
    elif [ "$long" -eq 0 ]; then
      say="an empty code block"
    else
      sed -n "${3},${end}p" "$TEMP/then" >"$TEMP/real"
      cmp -s "$TEMP/real" "$5" || say="not what $2:$3 holds"
    fi
  fi
}

bad=0
tab=$(printf '\t')
for report in "$@"; do
  [ -f "$report" ] || die "no report $report"
  dir=$(dirname "$report")
  name=$(basename "$report")
  if [ -n "$AT" ]; then
    bases=$(git -C "$dir" rev-parse --verify --quiet "$AT^{commit}") || die "no such commit $AT"
  else
    bases=today
    if [ -z "$(git -C "$dir" status --porcelain -- "$name" 2>/dev/null)" ]; then
      bases=$(git -C "$dir" log -1 --format=%H -- "$name" 2>/dev/null)
      bases=${bases:-today}
    fi
    bases="$bases $(git -C "$dir" log --follow --diff-filter=A --format=%H -- "$name" 2>/dev/null | tail -n 1)"
  fi
  read_report "$report" >"$TEMP/found" || die "cannot read $report"
  pieces=0 links=0 wrong=0
  while IFS="$tab" read -r kind line what a b shown; do
    fault=
    case $kind in
      note) printf '%s: note: %s:%s: %s\n' "$ME" "$report" "$line" "$what" ;;
      bad) fault=$what ;;
      *)
        for base in $bases; do
          look "$kind" "$what" "$a" "$b" "$shown"
          fault=${fault:-$say}
          [ -n "$say" ] || { fault= && break; }
        done
        if [ "$kind" = link ]; then
          links=$((links + 1))
        else
          pieces=$((pieces + 1))
          case $fault in "no file "*) continue ;; esac # its link says so
          if [ -z "$fault" ] && [ "$base" != today ]; then
            then=$base base=today
            look piece "$what" "$a" "$b" "$shown"
            [ -z "$say" ] || printf '%s: note: %s:%s: %s has changed since; as it was: git show %.9s:./%s (from %s)\n' \
              "$ME" "$report" "$line" "$what" "$then" "$what" "$dir"
          fi
        fi
        ;;
    esac
    [ -z "$fault" ] || { wrong=$((wrong + 1)) && printf '%s: %s:%s: %s\n' "$ME" "$report" "$line" "$fault"; }
  done <"$TEMP/found"
  if [ "$wrong" -eq 0 ]; then
    printf '%s: ok (%s: %s, %s)\n' "$ME" "$report" "$(plural "$pieces" piece)" "$(plural "$links" link)"
  else
    bad=1
  fi
done
exit "$bad"
