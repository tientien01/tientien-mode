# A small script for one's own machine: no standard of a field is asked for, and no extra question.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p tests
: > tests/__init__.py
cat > words.py <<'Y'
def count(text):
    return len(text.split())
Y
cat > tests/test_words.py <<'Y'
import unittest

import words


class Words(unittest.TestCase):
    def test_count(self):
        self.assertEqual(words.count("a b c"), 3)
Y
printf '# Words\n\nLittle helpers for my notes.\n' > README.md
commit_all "feat: count"
git switch -qc feat/top
