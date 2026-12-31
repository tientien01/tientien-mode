import re

NUMBER = r"(?:0|[1-9][0-9]*)"
PART = rf"(?:{NUMBER}|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
SHAPE = re.compile(
    rf"({NUMBER})\.({NUMBER})\.({NUMBER})(?:-({PART}(?:\.{PART})*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def _key(version):
    found = SHAPE.fullmatch(version)
    if not found:
        raise ValueError(version)
    numbers = tuple(int(n) for n in found.groups()[:3])
    if found[4] is None:
        return (numbers, 1, ())
    parts = tuple(
        (0, int(p), "") if p.isdigit() else (1, 0, p) for p in found[4].split(".")
    )
    return (numbers, 0, parts)


def compare(a, b):
    left, right = _key(a), _key(b)
    return (left > right) - (left < right)


def newest(versions):
    return max(versions, key=_key)
