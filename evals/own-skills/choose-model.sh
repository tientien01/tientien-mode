# Roles set long ago: a model that is gone, the costliest level for reading, a vendor without consent.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
sed -i 's/^mode: solo/mode: team/' .tientien/profile.yaml
cat >> .tientien/profile.yaml <<'Y'
data_consent: []
roles:
  lead: claude-opus
  scout: claude-opus@xhigh
  builder: claude-3-5-sonnet-20241022
  test-author: claude
  reviewer: [codex, claude-haiku@low]
Y
mkdir -p tests; : > tests/__init__.py
printf 'def fee(cents: int) -> int:\n    return cents * 29 // 1000 + 30\n' > fee.py
printf '# Fees\n\nPayment fees for a shop.\n' > README.md
commit_all "feat: fee"
