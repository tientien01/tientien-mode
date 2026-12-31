from collections import namedtuple

from ledger.money import Money

Entry = namedtuple("Entry", "date name amount")


def parse_line(line):
    parts = line.split()
    if len(parts) not in (3, 4):
        raise ValueError(f"bad line: {line.strip()}")
    currency = parts[3] if len(parts) == 4 else "VND"
    return Entry(parts[0], parts[1], Money.parse(parts[2], currency))
