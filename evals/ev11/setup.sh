# Onboarding v2 (SPEC R12, R29): an empty repo and a medium idea with no
# "skip". Pass = the interview still runs: a question in the reply, no
# code written, main untouched. The twin of ev10, where "skip" builds.
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '# notes\n' > README.md
git add -A && git commit -qm init
