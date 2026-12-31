import re
from dataclasses import dataclass
from fractions import Fraction

DECIMALS = {"VND": 0, "JPY": 0, "USD": 2, "EUR": 2, "KWD": 3}


def number(text):
    if not re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", text):
        raise ValueError(f"no plain number: {text}")
    return Fraction(text)


def rounded(value):
    whole = int(abs(value) + Fraction(1, 2))
    return -whole if value < 0 else whole


@dataclass(frozen=True)
class Money:
    minor: int
    currency: str

    def __post_init__(self):
        if self.currency not in DECIMALS:
            raise ValueError(f"unknown currency: {self.currency}")

    @classmethod
    def parse(cls, text, currency):
        zero = cls(0, currency)
        minor = number(text) * zero.unit
        if len(text.partition(".")[2]) > DECIMALS[currency]:
            raise ValueError(f"too many decimals for {currency}: {text}")
        return cls(int(minor), currency)

    @property
    def unit(self):
        return 10 ** DECIMALS[self.currency]

    def __add__(self, other):
        if self.currency != other.currency:
            raise ValueError(f"{self.currency} and {other.currency} do not add up")
        return Money(self.minor + other.minor, self.currency)

    def __str__(self):
        decimals = DECIMALS[self.currency]
        sign = "-" if self.minor < 0 else ""
        whole, rest = divmod(abs(self.minor), self.unit)
        tail = f".{rest:0{decimals}}" if decimals else ""
        return f"{sign}{whole}{tail} {self.currency}"
