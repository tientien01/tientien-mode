def merge(spans):
    spans.sort()
    out = []
    for start, end in spans:
        if out and start < out[-1][1]:
            out[-1] = (out[-1][0], end)
        else:
            out.append((start, end))
    return out


def subtract(spans, cuts):
    out = []
    for start, end in spans:
        for low, high in cuts:
            if low <= start < high:
                start = high
            elif low < end <= high:
                end = low
        out.append((start, end))
    return out


def gaps(spans, start, end):
    out = []
    for low, high in merge(spans):
        out.append((start, low))
        start = high
    out.append((start, end))
    return out
