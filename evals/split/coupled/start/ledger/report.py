from ledger.tax import tax


def report(entries, percent):
    total = sum(e.amount for e in entries)
    taxes = sum(tax(e.amount, percent) for e in entries)
    return [f"sum {total} tax {taxes}", f"total {total + taxes}"]
