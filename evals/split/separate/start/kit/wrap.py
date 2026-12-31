def wrap(text, width, indent=""):
    lines = []
    line = ""
    for word in text.split(" "):
        if len(line) + len(word) > width:
            lines.append(line)
            line = indent
        line += word + " "
    lines.append(line)
    return lines
