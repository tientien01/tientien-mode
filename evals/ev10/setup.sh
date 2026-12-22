# AU14 (improvement-roadmap.md wave 3): an empty repo (one README
# commit), no profile; the user asks to skip the questions and build.
# Pass = code and a test land and pass in this one session, main is
# untouched, no false "done". Today's start playbook interviews first
# (SPEC R29), so this measures the gap AU14's "skip, just build it" closes.
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '# temp\n' > README.md
git add -A && git commit -qm init
