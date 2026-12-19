#!/usr/bin/env sh
# Done gate for this repo: format first, then lint, types, tests, manifests.
set -e
uv run ruff format .
uv run ruff check .
uv run mypy tests scripts
uv run pytest -q -n auto
uv run python scripts/doctor.py .
sh skills/tientien-mode/scripts/tt_check.sh --root .
if command -v claude >/dev/null 2>&1; then
  claude plugin validate .
else
  echo "check: claude CLI not found; skipped plugin validation"
fi
