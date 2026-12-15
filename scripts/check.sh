#!/usr/bin/env sh
# Done gate for this repo: format first, then lint, types, tests, manifests.
set -e
uv run ruff format .
uv run ruff check .
uv run mypy skills tests scripts
uv run pytest -q
uv run python skills/tientien-mode/scripts/doctor.py .
if command -v claude >/dev/null 2>&1; then
  claude plugin validate .
else
  echo "check: claude CLI not found; skipped plugin validation"
fi
