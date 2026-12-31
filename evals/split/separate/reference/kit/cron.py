from datetime import datetime, timedelta

LIMITS = ((0, 59), (0, 23), (1, 31), (1, 12), (0, 7))


def _number(text):
    if not (text.isascii() and text.isdigit()):
        raise ValueError(text)
    return int(text)


def _field(text, low, high):
    out = set()
    for part in text.split(","):
        body, slash, step = part.partition("/")
        by = _number(step) if slash else 1
        if body == "*":
            first, last = low, high
        else:
            start, dash, stop = body.partition("-")
            first = _number(start)
            last = _number(stop) if dash else first
            if slash and not dash:
                raise ValueError(part)
        if by < 1 or not low <= first <= last <= high:
            raise ValueError(part)
        out.update(range(first, last + 1, by))
    return out


def next_run(expr, after):
    fields = expr.split()
    if len(fields) != 5:
        raise ValueError(expr)
    minutes, hours, days, months, weekdays = (
        _field(f, *limit) for f, limit in zip(fields, LIMITS, strict=True)
    )
    if 7 in weekdays:
        weekdays.add(0)
    either = fields[2][0] != "*" and fields[4][0] != "*"
    day = datetime(after.year, after.month, after.day)
    for _ in range(366 * 9):
        by_day = day.day in days
        by_week = day.isoweekday() % 7 in weekdays
        if day.month in months and (
            by_day or by_week if either else by_day and by_week
        ):
            for hour in sorted(hours):
                for minute in sorted(minutes):
                    found = day.replace(hour=hour, minute=minute)
                    if found > after:
                        return found
        day += timedelta(days=1)
    raise ValueError(expr)
