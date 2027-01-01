---
name: write-agents-md
description: Writes or cleans up a project's AGENTS.md (or CLAUDE.md) so that it holds only what an agent cannot find by itself - real commands, rules of this project, limits, traps - and shows every removal with its reason before anything changes. Not for a README or documentation for people.
disable-model-invocation: true
---

# Write AGENTS.md

This file is read in every session. A study of 138 tasks found no clear gain in success from such files and about
20 % more cost; the ones people wrote did better than generated ones (arXiv 2602.11988, 2026). So the best change
is mostly a removal. A line stays only when both hold:

- an agent would not find it with one look at the project; and
- without it, an agent would do something wrong here.

## 1. Find what is true

Read the file as it is, others that agents read here (`CLAUDE.md`, rules folders), and then the project:

- **Commands**: run the check, test and lint commands the file names. One that deploys, sends, deletes or resets
  is not run: read what it calls, and say so. Not installed, or not what the project uses:
  wrong line. Compare the plain test command with the real check: a test it skips silently is a trap.
- **Traps**: generated files (what they come from, what makes them), files that look editable and are
  not, order of steps, settings a test needs, names that mislead.
- **Rules an agent would tidy away**: a rounding, an order or a limit that looks odd and is wanted. It stays or
  goes in even when a comment in the code says it: the agent that breaks it is the one that did not read there.
- **Rules only people know**: money, privacy, customers, law, accounts that are real. They are in no code.
  Keep each, even when nothing proves it; unclear: ask, never drop it.
- Past corrections: commits that undo an agent's work, `Discoveries` in plans.

## 2. Judge each line

| Verdict | For |
|---|---|
| keep | passes both tests above |
| correct | right idea, wrong now: show what proves it |
| shorten | a paragraph that holds one fact |
| move | needed for one kind of work only: into that folder's file or a document, with one line that says when to read it |
| remove | folder lists, overviews, general advice ("clean code"), what a linter or test already enforces, a thing said twice |

A block between markers (`<!-- tientien-mode:start -->` and the like) belongs to its tool: copy it unchanged.
A rule that a check could enforce: keep the line, and offer the check.

## 3. Write

Commands first, then rules, then traps. One line for one fact, said as what to do; the reason follows in a few
words where the rule is surprising. No introduction. Aim for under 30 lines beside marked blocks; more
needs a reason.

## 4. Show it before it is written

The file governs every later session, so a request to update it still gets this step:

1. what was wrong and what gets better, in two or three plain sentences;
2. the whole new file, ready;
3. **changed**, **added**, **removed**, **kept**: a few short lines each, with the reason and what proves it, alike
   removals together. No table of every line;
4. what you could not settle.

End with one question that "ok" answers: write it like this? Other ideas are one line after it, not a second
question. After the yes: write it, change nothing else, and show the difference. `CLAUDE.md` and `AGENTS.md`
that say the same: one holds the text, the other points to it.

## Done check

Every check command in the file was run here, every other one was read; every line passes both tests; every removal had its reason;
marked blocks are the same byte for byte; nothing was written before the yes.
