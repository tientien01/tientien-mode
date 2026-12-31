# kit/table.py: quotes break it

Comma-separated text (RFC 4180), without the `csv` module.
- `parse(text)` returns a list of rows, each a list of strings. A field in quotes may hold
  commas, line ends and `""` for a quote. Rows end in `\n` or `\r\n`; the last end is optional.
  Line ends inside quotes stay as they are. An empty line is a row with one empty field. Empty text is no row.
- ValueError for a quote that is never closed, for text after a closing quote, and for a quote
  in the middle of a field without quotes.
- `dump(rows)` writes `\n` after each row and puts quotes only where a field has a comma, a
  quote, `\r` or `\n`, or where the row is one empty field (written `""`). `parse(dump(rows)) == rows` for every list of rows
  that are not empty; an empty row raises ValueError.
