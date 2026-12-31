from ledger.money import Money, number, rounded


def tax(money, percent):
    return Money(rounded(money.minor * number(percent) / 100), money.currency)
