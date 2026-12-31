import json

from ledger.money import Money
from ledger.parse import Entry


def _row(entry):
    amount = entry.amount
    return {
        "date": entry.date,
        "name": entry.name,
        "minor": amount.minor,
        "currency": amount.currency,
    }


def save(path, entries):
    with open(path, "w", encoding="utf-8") as file:
        json.dump([_row(e) for e in entries], file)


def _money(row):
    if "minor" in row:
        return Money(row["minor"], row["currency"])
    return Money(row["amount"], "VND")


def load(path):
    with open(path, encoding="utf-8") as file:
        return [Entry(r["date"], r["name"], _money(r)) for r in json.load(file)]
