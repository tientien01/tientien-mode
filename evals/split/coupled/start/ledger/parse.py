from collections import namedtuple

Entry = namedtuple("Entry", "date name amount")


def parse_line(line):
    date, name, amount = line.split()
    return Entry(date, name, int(amount))
