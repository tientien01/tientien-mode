from fractions import Fraction

from ledger.money import Money, number, rounded


class Rates:
    def __init__(self, rows):
        self.rows = sorted(
            (date, currency, number(rate)) for date, currency, rate in rows
        )

    def _rate(self, currency, date):
        if currency == "VND":
            return Fraction(1)
        known = [r for d, c, r in self.rows if c == currency and d <= date]
        if not known:
            raise ValueError(f"no rate for {currency} on {date}")
        return known[-1]

    def convert(self, money, to, date):
        if money.currency == to:
            return money
        target = Money(0, to)
        dong = (
            money.minor
            * self._rate(money.currency, date)
            / Money(0, money.currency).unit
        )
        return Money(rounded(dong * target.unit / self._rate(to, date)), to)
