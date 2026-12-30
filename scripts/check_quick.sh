#!/bin/sh
# check_quick: lint, types and the tests that go with what changed, for use
# while editing. It is not the done check: `bash scripts/check.sh` runs before
# every commit.
#
#   sh scripts/check_quick.sh                 what git shows as changed
#   sh scripts/check_quick.sh FILE...         these files
#   sh scripts/check_quick.sh --list [FILE...]  only name the tests
#
# A test goes with a file when it names it. A file no test names, or one all
# tests share, is reported: only the full check covers it.
set -e
LIST=
if [ "${1:-}" = --list ]; then LIST=1 && shift; fi
if [ $# -eq 0 ]; then
  changed=$(git -c core.quotePath=false diff --name-only HEAD && git -c core.quotePath=false ls-files --others --exclude-standard)
else
  changed=$(printf '%s\n' "$@")
fi

DOCS="tests/test_doc_links.py tests/test_glossary.py tests/test_spec_enforced.py tests/test_spec_split.py"
# The tests that go with the files on stdin. A function: bash 3.2 (macOS)
# cannot read a `case` inside `$(...)`.
tests_for() {
  while IFS= read -r file; do
    [ -n "$file" ] || continue
    found=
    case $file in
      tests/test_*.py) [ ! -f "$file" ] || found=$file ;;
      tests/* | pyproject.toml | uv.lock) ;;
      skills/*.md) found="$DOCS $(grep -lF -- "${file##*/}" tests/test_*.py || :)" ;;
      *.md) found=$DOCS ;; # many tests write a sample AGENTS.md or README.md
      */tt_hook.sh) found="$(grep -lF tt_hook.sh tests/test_*.py || :) $(ls tests/test_*_hook.py)" ;;
      *) found=$(grep -lF -- "${file##*/}" tests/test_*.py || :) ;;
    esac
    if [ -n "$found" ]; then
      printf '%s\n' $found
    else
      printf 'check_quick: no test goes with %s; run scripts/check.sh for it\n' "$file" >&2
    fi
  done
}
picked=$(printf '%s\n' "$changed" | tests_for | sort -u)

if [ -n "$LIST" ]; then
  printf '%s\n' "$picked"
  exit 0
fi
uv run ruff check .
uv run mypy tests scripts
[ -z "$picked" ] || uv run pytest -q -n auto $picked
uv run python scripts/doctor.py .
echo 'check_quick: ok (not the done check: run scripts/check.sh before a commit)'
