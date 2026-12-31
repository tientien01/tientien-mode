def merge(spans):
    out = []
    for start, end in sorted(spans):
        if start > end:
            raise ValueError((start, end))
        if start == end:
            continue
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(end, out[-1][1]))
        else:
            out.append((start, end))
    return out


def subtract(spans, cuts):
    out = []
    cuts = merge(cuts)
    for start, end in merge(spans):
        for low, high in cuts:
            if high <= start or low >= end:
                continue
            if low > start:
                out.append((start, low))
            start = max(start, high)
        if start < end:
            out.append((start, end))
    return out


def gaps(spans, start, end):
    return subtract([(start, end)], spans)
