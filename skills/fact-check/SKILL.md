---
name: fact-check
description: Follows the statements of a text, a reply, a report or a project's own documents to their source and says which are right, wrong, or not what the source says, each with the passage and a corrected sentence. Use when someone asks "is this true?", "are these numbers right?", "are our docs still correct?", or before a text goes to people who will decide on it. Not for choosing between options (research-decision), and not for judging whether finished work is acceptable (review-work).
---

# Check the facts

Someone will rely on this text. Change nothing before their yes. Memory is no source, and neither is the text itself,
another sentence of the same author, or the line of a search result.

## 1. Pick the statements

Number them. First those a decision rests on; then numbers, quotes, dates, causes ("because", "thanks to") and superlatives ("the first", "the only").
Opinions and wishes are left out. Say how many there are and how many you check; a short text: all.

**No text was named, only the project:** take the facts an agent or a new colleague relies on: database, main libraries, commands to set up,
test and run, folders, versions, what is finished. Compare what `README.md`, the rules for agents, the spec and the code say. A page outside
the repository only when the person names it.

## 2. Go to the source of each

- **The project:** the code as it is, or the command, run again. A command is checked by running it, or by what it needs when running it would
  change something.
- **Own data:** computed again, from the rows.
- **A document:** the passage itself. Look for a newer one that changes it, and for what it does *not* say: two things that happened in the
  same month are not cause and effect.
- **The world:** the original page, opened, by the rules in `../research-decision/SKILL.md`, section 4.

Two places contradict each other: what *is*, the code says; what *should be*, the project's authority says (the `authority` files of its
tientien-mode profile, else the spec). A document that describes the code wrongly is corrected. A rule or a limit that the authority and the code give differently
(50 there, 100 here) is a question: show both, say what each answer would change, and correct neither.

A statement you wrote yourself in this session is checked by a fresh reader where one may be started; it gets the statement, not your
reasons.

## 3. One of four results

**Right** (rounding that misleads nobody is right) · **wrong** · **the source does not say this** · **could not be checked** (and what is missing).

## 4. Show it

One screen, in everyday words; several short findings fit a table.

1. One sentence: can the text go out as it is, how many of how many are wrong, and which one matters most, and why. Questions for the person
   are not counted as wrong.
2. The ones that are not right, the worst first. For each: the statement, what the source says with the passage and its place (`file:line` or a
   link), and **the corrected sentence**, ready to paste, in the language and tone of the text. For a project: who says what, which one
   holds and why, and what a reader would do wrong because of it.
3. The right ones, together, in a line or two with their sources. None is left out, so that the numbers add up.
4. Apart from these: what only the person can decide, with what each answer changes, and what could not be checked, and who could.

Then ask once whether to put the corrections in. A page outside the repository needs a yes of its own.

## Done check

Every statement has one of the four results; each that is not right has its passage, its place and a corrected sentence; no right one is
called wrong; the numbers add up; nothing was changed before the yes.
