. "$(dirname "$0")/../fixture.sh"
printf '# demo\n' > README.md
printf 'def hello():\n    return "hi"\n' > hello.py
commit_all init
