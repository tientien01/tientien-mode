---
name: recover-task
description: Takes work that went wrong or broke off half way and finds out where it really stands, what to keep, redo or undo, and two or three ways on with what each costs. Use when someone says "rescue this", "the last session broke off", "it says nearly done but I don't trust it", or when half-done work and its plan no longer agree. Not for resuming work that is in order, and not for one bug in otherwise sound work.
---

# Recover a task

The person does not know what they still have. Until they have chosen a way: no fix, no clean-up, no changed file.

## 1. Stop, and make it safe

Is the other session really over? In a project with `.tientien/`: `sh <tientien-mode, beside this folder>/scripts/tt_lead.sh show`. Another session leads: ask first.

Look with `git status`, `git stash list`, `git worktree list` and the last commits. Work that is not committed exists once. Look at the **new files first**: one with a
password, a key or private data is left out, by its path. Then keep the rest before you run anything else:

```sh
sh <this skill's folder>/keep.sh [path to leave out ...]
```

It makes a branch `rescue-<day>-<time>` and moves neither the files, the index nor the current branch. **Read what it prints.** "NOT kept", or any exit but 0: copy the whole
folder beside itself before you go on. What it lists as not on the branch (a password file, what git ignores, a project inside the project) is copied too when the work needs it, or named to the
person. The branch is never pushed.

## 2. Where does it really stand

From git, the files and the checks **run now**, never from what a session wrote. Run them in a copy (without `.env*`, without the remote) when they write
something. Take the plan point by point:

| The plan or the last session says | What is there | Proof |
|---|---|---|

A tick, a commit message and "all tests pass" are claims: open what they speak of. A skipped or empty test is not a passed one. Look for **what the
user decided** in the plan, and whether each piece keeps to it. Has anything reached real data or other people already? That comes first.

## 3. Why did it go wrong

One of these, with its evidence: the plan rested on something false; the work left the plan (where, in which commit); the checks did not see it; the session simply
broke off. Two failed fixes on one fault: `fallbacks/root-cause/FALLBACK.md` of the tientien-mode skill beside this folder.

## 4. Sort

Each piece of the work is **keep**, **keep and adapt**, **redo** or **undo**, with the reason in a line. Look at what rests on what: a good piece on a wrong base
has to be adapted. Good work is not thrown away because its neighbour is bad.

## 5. Show it, with two or three ways on

One screen, in the person's language, in everyday words.

1. First: can they trust it, yes or no, and what that means for them (can it go live, is anything lost).
2. The pieces: what was claimed, what is true, what happens to it.
3. Why it went wrong, in one or two sentences.
4. Two or three ways on: go on from here, repair one part, go back to a commit, or ask for a new decision. For each what it keeps, loses and costs, in work, not in invented hours.
   One is recommended, with the reason.
5. What must hold before it goes on, as a check that can be run ("the refund test runs and passes, not skipped").
6. Where the work that was not committed is kept now. Then one question: which way?

Undoing a decision the agent took: `playbooks/undo.md` of tientien-mode. The plan itself was wrong: it needs a new yes.

## 6. After the yes

Write the way into the plan first: what was found, what was chosen, what must hold; ticks that were not true are taken back. Then the work goes on as any other.

## Done check

Work that was not committed is kept and the reply says where; each claim of the plan stands beside what was seen now; each piece is sorted with a
reason; one way is recommended; no file of the project changed before the choice.
