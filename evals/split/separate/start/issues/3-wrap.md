# kit/wrap.py: text comes out wrong

`wrap(text, width, indent="")` returns a list of lines.
- A blank line separates paragraphs. Paragraphs stay apart by one empty line, however many
  there were; there is none at the start or the end.
- Inside a paragraph every run of white space is one space.
- The first line of a paragraph has no indent, the ones after it start with `indent`, which
  counts for the width.
- A word that is longer than the room on a line is cut into pieces that fill the lines. It
  starts on a new line, unless the line is empty.
- No line ends in a space. A width that leaves no room for one character raises ValueError.
- Text without a word returns an empty list.
