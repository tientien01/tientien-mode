import io
import json
import tempfile
import unittest
from pathlib import Path

from ledger.cli import main
from ledger.convert import Rates
from ledger.money import Money
from ledger.parse import Entry, parse_line
from ledger.report import report
from ledger.store import load, save
from ledger.tax import tax

RATES = [
    ("2026-01-10", "USD", "26000"),
    ("2026-01-01", "USD", "25400.5"),
    ("2026-01-01", "EUR", "27000"),
    ("2026-01-01", "JPY", "170"),
    ("2026-01-01", "KWD", "83000"),
]


class Amount(unittest.TestCase):
    def test_text(self):
        for text, currency, shown in (
            ("12.5", "USD", "12.50 USD"),
            ("-0.05", "USD", "-0.05 USD"),
            ("25000", "VND", "25000 VND"),
            ("1.005", "KWD", "1.005 KWD"),
            ("-3", "EUR", "-3.00 EUR"),
        ):
            self.assertEqual(str(Money.parse(text, currency)), shown)

    def test_bad(self):
        for text, currency in (
            ("1.5", "VND"),
            ("1.234", "USD"),
            ("1e3", "USD"),
            ("1.", "USD"),
            ("", "USD"),
            ("1,5", "USD"),
            ("1", "XXX"),
            ("nan", "USD"),
            ("1", "usd"),
        ):
            with self.assertRaises(ValueError, msg=text):
                Money.parse(text, currency)
        with self.assertRaises(ValueError):
            Money(1, "XXX")

    def test_sum(self):
        self.assertEqual(Money(1, "USD") + Money(2, "USD"), Money(3, "USD"))
        with self.assertRaises(ValueError):
            Money(1, "USD") + Money(1, "EUR")
        with self.assertRaises(AttributeError):
            Money(1, "USD").minor = 2


class Lines(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(
            parse_line("2026-01-05 tea 12.50 USD\n"),
            Entry("2026-01-05", "tea", Money(1250, "USD")),
        )
        self.assertEqual(parse_line("2026-01-05 tea 25000").amount, Money(25000, "VND"))
        for bad in ("2026-01-05 tea", "2026-01-05 tea 1 USD x", "2026-01-05 tea x USD"):
            with self.assertRaises(ValueError, msg=bad):
                parse_line(bad)


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.at = Path(folder.name)

    def test_new_and_old_rows(self):
        path = self.at / "a.json"
        entries = [Entry("2026-01-05", "tea", Money(1250, "USD"))]
        save(path, entries)
        rows = json.loads(path.read_text("utf-8"))
        self.assertEqual(
            rows,
            [{"date": "2026-01-05", "name": "tea", "minor": 1250, "currency": "USD"}],
        )
        self.assertEqual(load(path), entries)
        rows.append({"date": "2025-01-05", "name": "rice", "amount": 700})
        path.write_text(json.dumps(rows), "utf-8")
        self.assertEqual(load(path)[1], Entry("2025-01-05", "rice", Money(700, "VND")))

    def run_it(self, text, *more, rates=""):
        (self.at / "in.txt").write_text(text, "utf-8")
        (self.at / "rates.txt").write_text(rates, "utf-8")
        out = io.StringIO()
        code = main([str(self.at / "in.txt"), *more], out)
        return code, out.getvalue().splitlines()

    def test_cli(self):
        text = "2026-01-05 tea 12.50 USD\n\n2026-01-06 rice 20000\n"
        rates = "2026-01-01 USD 25400\n"
        got = self.run_it(
            text, "--tax", "8.5", "--rates", str(self.at / "rates.txt"), rates=rates
        )
        self.assertEqual(
            got,
            (
                0,
                [
                    "USD 12.50 USD tax 1.06 USD",
                    "VND 20000 VND tax 1700 VND",
                    "total 366124 VND",
                ],
            ),
        )
        got = self.run_it(
            text, "--home", "USD", "--rates", str(self.at / "rates.txt"), rates=rates
        )
        self.assertEqual(
            got,
            (
                0,
                [
                    "USD 12.50 USD tax 0.00 USD",
                    "VND 20000 VND tax 0 VND",
                    "total 13.29 USD",
                ],
            ),
        )
        self.assertEqual(
            self.run_it("2026-01-06 rice 20000\n"),
            (0, ["VND 20000 VND tax 0 VND", "total 20000 VND"]),
        )

    def test_cli_errors(self):
        for text, more in (
            ("2026-01-05 tea 12.50 USD\n", ()),
            ("2026-01-05 tea x\n", ()),
            ("", ("--home", "XXX")),
            ("2026-01-05 a 1\n", ("--tax", "x")),
        ):
            code, lines = self.run_it(text, *more)
            self.assertEqual((code, len(lines)), (1, 1), text)
            self.assertTrue(lines[0].startswith("error: "))


class Numbers(unittest.TestCase):
    def test_convert(self):
        rates = Rates(RATES)
        for money, to, date, want in (
            (Money(100, "USD"), "VND", "2026-01-09", Money(25401, "VND")),
            (Money(-100, "USD"), "VND", "2026-01-09", Money(-25401, "VND")),
            (Money(100, "USD"), "VND", "2026-01-10", Money(26000, "VND")),
            (Money(100, "EUR"), "USD", "2026-02-01", Money(104, "USD")),
            (Money(1, "JPY"), "KWD", "2026-01-02", Money(2, "KWD")),
            (Money(5, "USD"), "USD", "1999-01-01", Money(5, "USD")),
        ):
            self.assertEqual(rates.convert(money, to, date), want)
        # by way of rounded dong this would be 0.01
        self.assertEqual(
            Rates(
                [("2026-01-01", "USD", "100"), ("2026-01-01", "KWD", "50.4")]
            ).convert(Money(9, "KWD"), "USD", "2026-01-01"),
            Money(0, "USD"),
        )
        for money, to, date in (
            (Money(1, "USD"), "VND", "2025-12-31"),
            (Money(1, "VND"), "XXX", "2026-01-01"),
        ):
            with self.assertRaises(ValueError):
                rates.convert(money, to, date)

    def test_tax(self):
        self.assertEqual(tax(Money(1250, "USD"), "8.5"), Money(106, "USD"))
        self.assertEqual(tax(Money(50, "VND"), "1"), Money(1, "VND"))
        self.assertEqual(tax(Money(-50, "VND"), "1"), Money(-1, "VND"))
        self.assertEqual(tax(Money(10**20 + 50, "VND"), "1"), Money(10**18 + 1, "VND"))

    def test_report(self):
        entries = [
            Entry("2026-01-09", "a", Money(5, "USD")),
            Entry("2026-01-10", "b", Money(5, "USD")),
            Entry("2026-01-10", "c", Money(100, "EUR")),
        ]
        self.assertEqual(
            report(entries, "10", Rates(RATES), "VND"),
            [
                "EUR 1.00 EUR tax 0.10 EUR",
                "USD 0.10 USD tax 0.02 USD",
                "total 32784 VND",
            ],
        )
        self.assertEqual(report([], "10", Rates([]), "USD"), ["total 0.00 USD"])


if __name__ == "__main__":
    unittest.main()
