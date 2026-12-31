# <NNN>: <what works now, in one line>

<!-- One per finished plan, wave or milestone (SPEC R22). Medium work: parts 1, 3,
4 and 6 on one page; else every part.
For the person who owns the code. In the profile's `language.chat`,
pitched at `explain_level`, 10 to 20 minutes to read. Sources: the plans'
Decisions and Progress, and git; no fact from memory. What no record holds is
listed as missing, not guessed. -->

Date: YYYY-MM-DD. From `<commit>` to `<commit>`: <n> files, <n> lines added.

## 1. In one minute

What works that did not before, what does not yet, and how to try it.

## 2. Before and after

A small diagram of the parts that changed.

## 3. How the code works

One real input followed through the code, step by step with `file:line`. Then
the 3 to 5 pieces of code worth reading, shown and explained.

## 4. Decisions

Every one, the ones the user would most likely question first.

| Decision | Who | Why, and what was rejected | Cost if wrong | Commit | Undo |
|---|---|---|---|---|---|

Name the change that is hardest to undo. Then the remaining commits, so that
every commit of the milestone appears.

## 5. How the agents worked

Per plan: who did what, what a review found, what failed and was redone.

## 6. Differences from the contract, and what was not checked

## 7. Check yourself

3 to 5 questions of the form "what happens if", answers folded away
(`<details>`) with `file:line`. One small exercise: a function to rewrite by
hand against its existing tests.

## 8. What is missing?

Status: **not accepted yet**. Only the user changes this line.
