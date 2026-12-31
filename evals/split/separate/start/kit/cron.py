from datetime import timedelta


def next_run(expr, after):
    minute, hour, day, month, weekday = expr.split()
    now = after
    while True:
        now += timedelta(minutes=1)
        parts = (now.minute, now.hour, now.day, now.month, now.weekday())
        fields = (minute, hour, day, month, weekday)
        if all(f == "*" or int(f) == p for f, p in zip(fields, parts, strict=True)):
            return now
