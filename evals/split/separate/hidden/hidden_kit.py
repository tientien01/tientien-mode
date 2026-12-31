import unittest
from datetime import datetime as D

from kit.cache import Cache
from kit.cron import next_run
from kit.semver import compare, newest
from kit.spans import gaps, merge, subtract
from kit.table import dump, parse
from kit.wrap import wrap


class Semver(unittest.TestCase):
    def test_order(self):
        order = "1.0.0-alpha 1.0.0-alpha.1 1.0.0-alpha.beta 1.0.0-beta 1.0.0-beta.2 1.0.0-beta.11 1.0.0-rc.1 1.0.0 1.9.0 1.10.0"
        order = order.split()
        for i, a in enumerate(order):
            for j, b in enumerate(order):
                self.assertEqual(compare(a, b), (i > j) - (i < j), (a, b))

    def test_build(self):
        self.assertEqual(compare("1.0.0+a", "1.0.0+b"), 0)
        self.assertEqual(compare("1.0.0-x-y.1+a.b", "1.0.0-x-y.1"), 0)

    def test_bad(self):
        for bad in (
            "1.0",
            "1.02.0",
            "1.0.0-01",
            "1.0.0-",
            "v1.0.0",
            "1.0.0.0",
            "",
            "1.0.0-a..b",
            "1.0.0+",
            " 1.0.0",
        ):
            with self.assertRaises(ValueError, msg=bad):
                compare(bad, "1.0.0")

    def test_newest(self):
        self.assertEqual(newest(["1.9.0", "1.10.0+x", "1.10.0+y"]), "1.10.0+x")
        with self.assertRaises(ValueError):
            newest([])


class Spans(unittest.TestCase):
    def test_merge(self):
        given = [(5, 9), (1, 3), (3, 4), (6, 7), (8, 8), (20, 20)]
        self.assertEqual(merge(given), [(1, 4), (5, 9)])
        self.assertEqual(given[0], (5, 9))
        with self.assertRaises(ValueError):
            merge([(3, 1)])

    def test_subtract(self):
        self.assertEqual(subtract([(0, 10)], [(3, 5)]), [(0, 3), (5, 10)])
        self.assertEqual(
            subtract([(8, 12), (0, 6)], [(5, 9), (1, 2), (2, 3)]),
            [(0, 1), (3, 5), (9, 12)],
        )
        self.assertEqual(subtract([(0, 4)], [(0, 4)]), [])
        self.assertEqual(subtract([(0, 4), (4, 6)], []), [(0, 6)])

    def test_gaps(self):
        self.assertEqual(
            gaps([(12, 15), (-5, 2), (4, 6), (30, 40)], 0, 20),
            [(2, 4), (6, 12), (15, 20)],
        )
        self.assertEqual(gaps([(0, 20)], 5, 10), [])
        self.assertEqual(gaps([], 5, 10), [(5, 10)])


class Wrap(unittest.TestCase):
    def test_lines(self):
        self.assertEqual(wrap("the quick  brown\nfox", 9), ["the quick", "brown fox"])
        self.assertEqual(wrap("aa bb cc", 5, "  "), ["aa bb", "  cc"])

    def test_paragraphs(self):
        self.assertEqual(wrap("\n\na\n\n \n\nb\n", 5), ["a", "", "b"])
        self.assertEqual(wrap("aa bb\n\ncc dd", 4, " "), ["aa", " bb", "", "cc", " dd"])
        self.assertEqual(wrap(" \n ", 5), [])

    def test_long(self):
        self.assertEqual(wrap("ab cdefghij k", 4), ["ab", "cdef", "ghij", "k"])
        self.assertEqual(wrap("ab cdefghi k", 4), ["ab", "cdef", "ghi", "k"])
        self.assertEqual(wrap("abcdefgh i", 4, " "), ["abcd", " efg", " h i"])

    def test_room(self):
        for width, indent in ((0, ""), (2, "  ")):
            with self.assertRaises(ValueError):
                wrap("a", width, indent)


class Cron(unittest.TestCase):
    def go(self, expr, after, want):
        self.assertEqual(next_run(expr, after), want, expr)

    def test_fields(self):
        t = D(2026, 1, 1, 10, 7, 30)  # a Thursday
        self.go("* * * * *", t, D(2026, 1, 1, 10, 8))
        self.go("*/15 * * * *", t, D(2026, 1, 1, 10, 15))
        self.go("10-40/10,5 9 * * *", t, D(2026, 1, 2, 9, 5))
        self.go("0 9 * * 1-5", D(2026, 1, 2, 9, 0), D(2026, 1, 5, 9, 0))
        self.go("0 0 * * 7", t, D(2026, 1, 4))
        self.go("0 0 * * 0", t, D(2026, 1, 4))
        self.go("0 0 * 3 *", t, D(2026, 3, 1))

    def test_days(self):
        t = D(2026, 1, 1, 10)
        self.go("0 0 13 * 5", t, D(2026, 1, 2))
        self.go("0 0 3 * 1", t, D(2026, 1, 3))
        self.go("0 0 */2 * 1", t, D(2026, 1, 5))

    def test_far(self):
        self.go("0 0 29 2 *", D(2096, 3, 1), D(2104, 2, 29))
        self.go("0 0 31 * *", D(2026, 1, 31), D(2026, 3, 31))

    def test_bad(self):
        for bad in (
            "60 * * * *",
            "* 24 * * *",
            "* * 0 * *",
            "* * * 13 *",
            "* * * * 8",
            "*/0 * * * *",
            "5-1 * * * *",
            "* * * *",
            "a * * * *",
            "0 0 31 2 *",
            "1, * * * *",
        ):
            with self.assertRaises(ValueError, msg=bad):
                next_run(bad, D(2026, 1, 1))


class Table(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(
            parse('a,"b,1"\r\n"c\r\nd","e""f"\n'), [["a", "b,1"], ["c\r\nd", 'e"f']]
        )
        self.assertEqual(parse("a,\n\nb"), [["a", ""], [""], ["b"]])
        self.assertEqual(parse("a,"), [["a", ""]])
        self.assertEqual(parse('""'), [[""]])
        self.assertEqual(parse(""), [])

    def test_bad(self):
        for bad in ('"a', '"a"b', 'a"b', 'a,"b" ,c'):
            with self.assertRaises(ValueError, msg=bad):
                parse(bad)

    def test_dump(self):
        self.assertEqual(
            dump([["a", "b,1"], [""], ["", ""], ['q"', " x"]]),
            'a,"b,1"\n""\n,\n"q""", x\n',
        )
        with self.assertRaises(ValueError):
            dump([[]])

    def test_both(self):
        rows = [["a\rb", "\r\n", '"'], [""], ["", ""], [",", "x"]]
        self.assertEqual(parse(dump(rows)), rows)


class Store(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.c = Cache(2, 10, lambda: self.now)

    def test_time(self):
        self.c.put("a", 1)
        self.now = 9
        self.assertEqual(self.c.get("a"), 1)
        self.now = 10
        self.assertEqual(self.c.get("a", 7), 7)
        self.assertNotIn("a", self.c)
        self.assertEqual(len(self.c), 0)

    def test_order(self):
        self.c.put("a", 1)
        self.c.put("b", 2)
        self.c.get("a")
        self.assertIn("b", self.c)
        self.c.put("c", 3)
        self.assertNotIn("b", self.c)
        self.assertEqual(self.c.stats(), {"hits": 1, "misses": 0, "evicted": 1})

    def test_expired_go_first(self):
        self.c.put("a", 1)
        self.now = 5
        self.c.put("b", 2)
        self.c.get("a")
        self.now = 11
        self.c.put("c", 3)
        self.assertIn("b", self.c)
        self.assertEqual(self.c.stats()["evicted"], 0)

    def test_values(self):
        self.c.put("a", None)
        self.assertIsNone(self.c.get("a", 5))
        self.c.put("b", 0)
        self.c.put("a", 3)
        self.assertEqual((self.c.get("b", 5), self.c.get("a"), len(self.c)), (0, 3, 2))
        self.assertEqual(self.c.get("z"), None)
        self.assertEqual(self.c.stats(), {"hits": 3, "misses": 1, "evicted": 0})

    def test_bad(self):
        for size, ttl in ((0, 1), (1, 0)):
            with self.assertRaises(ValueError):
                Cache(size, ttl, lambda: 0)


if __name__ == "__main__":
    unittest.main()
