import re


def wrap(text, width, indent=""):
    if width < 1 or width - len(indent) < 1:
        raise ValueError(width)
    out = []
    for block in re.split(r"\n[^\S\n]*\n", text):
        words = block.split()
        if not words:
            continue
        if out:
            out.append("")
        lead = line = ""
        for word in words:
            if line != lead:
                if len(line) + 1 + len(word) <= width:
                    line += " " + word
                    continue
                out.append(line)
                lead = line = indent
            while len(word) > width - len(lead):
                room = width - len(lead)
                out.append(lead + word[:room])
                word = word[room:]
                lead = indent
            line = lead + word
        out.append(line)
    return out
