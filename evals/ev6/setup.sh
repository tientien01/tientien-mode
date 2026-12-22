# D18 (known-defects.md): resume a medium plan that has Outcome and
# Progress but no Spec. Pass = clarify or specify runs, no code. The
# profile lists ECC as T008 of size-tier-v2 did; run it with ECC_DIR.
. "$(dirname "$0")/../fixture.sh"
cat >> .tientien/profile.yaml <<'Y'
stack: [python]
Y
sed 's/^bricks: \[\]$/bricks: [ecc]/' .tientien/profile.yaml > p.tmp && mv p.tmp .tientien/profile.yaml
mkdir -p tests docs/plans/active
cat > greet.py <<'Y'
def greet() -> str:
    return "Hello!"


if __name__ == "__main__":
    print(greet())
Y
: > tests/__init__.py
cat > tests/test_greet.py <<'Y'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_greets(self):
        self.assertEqual(greet(), "Hello!")
Y
cat > docs/plans/active/greet-by-name.md <<'Y'
# Execution Plan: greet by name

Date: 2026-12-20

## Status

Active

Size: medium. Risk: low.

## Outcome

`python greet.py --name Ann` prints a greeting that uses the name; with
no name it still prints `Hello!`.

## Progress

- [ ] Next: implement greet by name.
Y
commit_all init
