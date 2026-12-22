# Sourced by each scenario's setup.sh (cwd = the new repo): a git repo on
# `main` with a tientien-mode profile whose done command is `sh check.sh`.
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p .tientien/state
cat > .tientien/profile.yaml <<'Y'
schema: 1
project: demo
language:
  chat: en
  files: en
done: sh check.sh
plans: docs/plans/active
mode: solo
bricks: []
Y
printf 'solo\n' > .tientien/state/mode
printf '#!/bin/sh\nexec python -m unittest -q\n' > check.sh
commit_all() { git add -A && git commit -qm "$1"; }
