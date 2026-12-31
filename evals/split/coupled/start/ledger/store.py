import json

from ledger.parse import Entry


def save(path, entries):
    rows = [{"date": e.date, "name": e.name, "amount": e.amount} for e in entries]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(rows, file)


def load(path):
    with open(path, encoding="utf-8") as file:
        return [Entry(r["date"], r["name"], r["amount"]) for r in json.load(file)]
