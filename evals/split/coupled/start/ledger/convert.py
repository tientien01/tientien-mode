class Rates:
    """Rates from dong to another currency, for display only."""

    def __init__(self, rows):
        self.rows = {currency: float(rate) for _, currency, rate in rows}

    def convert(self, amount, to, date):
        return amount / self.rows[to]
