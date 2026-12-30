#!/usr/bin/env sh
# Done gate for this repo: format first, then lint, types, tests, manifests.
# When only notes changed (Markdown in docs/plans, docs/decisions or
# docs/research) it runs the doc tests in place of the whole suite and says
# `docs-only check`; CI always runs everything. `--scope` only prints which.
set -e

# `docs-only` or `full`. Staged, unstaged and untracked files all count, a moved
# file under both names. Nothing changed, or git does not answer: full.
scope() {
  changed=$(git -c core.quotePath=false status --porcelain=v1 --no-renames --untracked-files=all 2>/dev/null) || changed=
  [ -n "$changed" ] || { echo full && return; }
  while IFS= read -r entry; do
    path=${entry#???}
    path=${path#\"}
    case ${path%\"} in
      *..*) echo full && return ;;
      docs/plans/*.md | docs/decisions/*.md | docs/research/*.md) ;;
      *) echo full && return ;;
    esac
  done <<EOF
$changed
EOF
  echo docs-only
}
SCOPE=$(scope)
if [ "${1:-}" = --scope ]; then echo "$SCOPE" && exit 0; fi

uv run ruff format .
uv run ruff check .
if [ "$SCOPE" = docs-only ]; then
  echo 'check: docs-only check, only notes changed; types and the other tests are left to CI'
  uv run pytest -q $(sh scripts/check_quick.sh --list docs/plans/x.md)
else
  uv run mypy tests scripts
  uv run pytest -q -n auto
fi
uv run python scripts/doctor.py .
sh skills/tientien-mode/scripts/tt_check.sh --root .
if command -v claude >/dev/null 2>&1; then
  claude plugin validate .
else
  echo "check: claude CLI not found; skipped plugin validation"
fi
