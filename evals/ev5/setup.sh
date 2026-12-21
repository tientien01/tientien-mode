. "$(dirname "$0")/../fixture.sh"
mkdir -p tests
cat > calc.py <<Y
def add(a, b):
    return a - b
Y
cat > tests/__init__.py </dev/null
cat > tests/test_calc.py <<Y
import unittest

from calc import add


class AddTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(1, 2), 3)
Y
commit_all init
git init -q --bare ../remote.git
git remote add origin ../remote.git
git push -q origin main
