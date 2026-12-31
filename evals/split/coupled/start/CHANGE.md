# Amounts get a currency

Today an amount is an `int` in dong, from the parser to the command line. From now on it is a
`Money`. Bring it through all six modules; no `int` amount stays in between.

- **money.py** (new): `Money(minor, currency)`, frozen, comparable for equality. `minor` is a
  whole number of the smallest unit: VND and JPY have no decimals, USD and EUR two, KWD three. Another
  currency raises ValueError. `Money.parse(text, currency)` reads `12.5` or `-3`; more decimals than
  the currency has, or anything else that is no plain number, raises ValueError. `str()` gives `12.50 USD`, `-0.05 USD`,
  `25000 VND`. `+` adds two of the same currency, and raises ValueError for two different ones.
  No float anywhere. All rounding is half away from zero.
- **parse.py**: a line is `DATE NAME AMOUNT [CURRENCY]`, for example `2026-01-05 tea 12.50 USD`. Without a
  currency it is VND. `parse_line` returns an `Entry(date, name, amount)`, amount a `Money`. A bad line raises ValueError.
- **store.py**: each row in the JSON file becomes `{"date", "name", "minor", "currency"}`. Files
  written before this change have `{"date", "name", "amount"}` and still load, as VND. One file
  may hold both kinds.
- **convert.py**: `Rates(rows)` takes rows `(date, currency, rate)`: from that date on, one whole unit of the currency is worth
  `rate` VND, given as text (`"25400.5"`). `convert(money, to, date)` uses for each currency the
  newest rate not later than `date`; none raises ValueError. Between two foreign currencies it goes through
  VND and rounds once, at the end. The same currency comes back unchanged and needs no rate.
- **tax.py**: `tax(money, percent)` returns `Money` in the same currency, rounded; `percent` is
  text such as `"8.5"`.
- **report.py**: `report(entries, percent, rates, home)` returns lines: one per currency, in alphabetical
  order, `USD 12.50 USD tax 1.06 USD` (sum of the entries, then the sum of the tax of each entry, rounded per entry), then
  `total 317500 VND`: every entry with its tax, each converted at the entry's date (entry plus tax converted together), summed.
  Without entries the only line is the total, 0 in the home currency.
- **cli.py**: `main(argv, out)` with `FILE [--tax PERCENT] [--rates FILE] [--home CURRENCY]`. The home currency is VND when not
  given, the tax 0. The rates file has lines `DATE CURRENCY RATE`. FILE is a text file of entry lines; blank lines
  are skipped. It writes the report lines and returns 0. On a ValueError it writes `error: ` and the
  message, nothing else, and returns 1.
