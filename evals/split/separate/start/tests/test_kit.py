import unittest
from datetime import datetime

from kit import cache, cron, semver, spans, table, wrap


class Kit(unittest.TestCase):
    def test_the_simple_cases(self):
        self.assertEqual(semver.compare("1.2.3", "1.2.4"), -1)
        self.assertEqual(spans.merge([(1, 3), (2, 5)]), [(1, 5)])
        self.assertEqual("".join(wrap.wrap("one", 10)).strip(), "one")
        after = datetime(2026, 1, 1, 0, 0)
        self.assertEqual(cron.next_run("5 * * * *", after), datetime(2026, 1, 1, 0, 5))
        self.assertEqual(table.parse("a,b")[0], ["a", "b"])
        store = cache.Cache(2, 10, lambda: 0)
        store.put("a", 1)
        self.assertEqual(store.get("a"), 1)
