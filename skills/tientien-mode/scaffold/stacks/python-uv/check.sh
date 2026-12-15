#!/usr/bin/env sh
# Done command: every check the project needs, in one place.
set -e
uv run pytest -q
