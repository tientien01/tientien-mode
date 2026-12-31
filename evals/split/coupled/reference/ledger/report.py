from ledger.money import Money
from ledger.tax import tax


def report(entries, percent, rates, home):
    sums = {}
    total = Money(0, home)
    for entry in entries:
        extra = tax(entry.amount, percent)
        zero = Money(0, entry.amount.currency)
        amount, taxes = sums.get(zero.currency, (zero, zero))
        sums[zero.currency] = (amount + entry.amount, taxes + extra)
        total += rates.convert(entry.amount + extra, home, entry.date)
    lines = [f"{c} {sums[c][0]} tax {sums[c][1]}" for c in sorted(sums)]
    return [*lines, f"total {total}"]
