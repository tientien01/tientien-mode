# kit/cron.py: only stars and numbers work

`next_run(expr, after)` returns the first datetime strictly later than `after`, with 0 seconds.
Five fields: minute (0-59), hour (0-23), day of the month (1-31), month (1-12), day of the
week (0-7, 0 and 7 are Sunday).
- Each field takes `*`, a number, a range `1-5`, a step `*/15` or `10-40/10`, and lists of
  those with commas.
- When both day fields are restricted (do not start with `*`), a day counts if either one fits.
  Otherwise both must fit.
- A value outside its range, a step of 0, a range that runs backwards or another number of
  fields raises ValueError. So does an expression that never comes (`0 0 31 2 *`).
- `0 0 29 2 *` finds the next leap year, also from 2096 (the next one is 2104).
