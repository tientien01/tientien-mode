import unittest

from ledger.parse import parse_line


class Ledger(unittest.TestCase):
    def test_a_line(self):
        entry = parse_line("2026-01-05 tea 25000")
        self.assertEqual((entry.date, entry.name), ("2026-01-05", "tea"))
