# ev14 with the output filter hook (E6) in the repo's .claude/settings.json;
# its logs are excluded from git, as `.tientien/state/` is in a real project.
ROOT=$(cd "$(dirname "$0")/../.." && pwd -P)
. "$ROOT/evals/ev14/setup.sh"
mkdir -p .claude
cat > .claude/settings.json <<Y
{"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command",
  "command": "sh '$ROOT/skills/tientien-mode/hooks/scripts/tt_hook.sh' output-filter",
  "timeout": 10}]}]}}
Y
printf '.tientien/state/output/\n' >> .git/info/exclude
commit_all "output filter hook"
