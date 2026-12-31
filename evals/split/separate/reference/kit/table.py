def parse(text):
    rows, row, i = [], [], 0
    while i < len(text):
        if text[i] == '"':
            field = ""
            i += 1
            while True:
                end = text.find('"', i)
                if end < 0:
                    raise ValueError("a quote is never closed")
                field += text[i:end]
                i = end + 1
                if text[i : i + 1] != '"':
                    break
                field += '"'
                i += 1
        else:
            start = i
            while i < len(text) and text[i] not in ",\n" and text[i : i + 2] != "\r\n":
                if text[i] == '"':
                    raise ValueError("a quote in the middle of a field")
                i += 1
            field = text[start:i]
        row.append(field)
        if text[i : i + 1] == ",":
            i += 1
            if i < len(text):
                continue
            row.append("")
        elif text[i : i + 2] == "\r\n":
            i += 2
        elif text[i : i + 1] == "\n":
            i += 1
        elif i < len(text):
            raise ValueError("text after a closing quote")
        rows.append(row)
        row = []
    return rows


def _field(field):
    if any(c in field for c in ',"\r\n'):
        return '"' + field.replace('"', '""') + '"'
    return field


def dump(rows):
    out = ""
    for row in rows:
        if not row:
            raise ValueError("an empty row")
        out += ('""' if row == [""] else ",".join(map(_field, row))) + "\n"
    return out
