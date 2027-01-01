---
name: postmortem
description: Looks back at one failure that got past the checks - how it could happen, every step that let it through, and the one or two changes that would have stopped it, tried against the old state. Use when a fault reached people or did harm and is under control now, or someone asks "how could this get through?", "how do we stop this happening again?". Not for finding or repairing the fault itself (debugging), and not for habits over many sessions (review-workflow).
---

# Postmortem

The fault is repaired. The question is why nobody stopped it. Still going on, or the cause is unknown: that comes first
(`cap:debug` of tientien-mode, or `../recover-task/SKILL.md`). Change nothing before the yes.

## 1. What happened

From records, not memory: when it began, when the first sign could be seen, when someone noticed, when it was over, whom it harmed and how. The time **between the first sign
and the noticing** is a finding of its own. Look for that sign: complaints, logs, unread messages. Times nobody wrote down: say so.

## 2. Why it happened

Ask why until the answer names something that can be changed. Repeating the symptom in other words is no cause. Mostly several things came together: follow each. Every step has its
evidence (a commit, a line, a run) or is marked as a guess; "cannot be told from what is left" is allowed. **Never end at a person, at "the model was wrong" or at "not careful enough"**: ask what
made that mistake easy.

## 3. Why nobody noticed

The more useful half. Take every step that stood between the fault and the people, and open it as it was then:

| Step | What it looked at | Why it let this through | What it would have needed |
|---|---|---|---|
| the request and its "done when" | | | |
| the plan | | | |
| the test data, then the tests | | | |
| the review | | | |
| the release | | | |
| whoever could have seen it afterwards | | | |

A step that did not exist here: say so in a word, and go on. Then read `docs/postmortems/` and the log: has the same kind of cause been there before? Then **the last
cure did not hold**: say which, and why.

## 4. One or two changes

Not a list of wishes. The firmest that fits, in this order: make the mistake impossible; a case in the test data; a test or a check that runs by itself; a sharper "done when"; something that tells someone
sooner; a rule in words last. "Be more careful" is none. At least one prevents it or catches it before people see it, not only repairs it faster.
A "done when" that asked for the wrong thing is put right at once, beside the two: that costs one sentence.

**Try it against the old state.** In a copy outside the project, at the commit with the fault (`git worktree` changes the project; use `git clone --no-hardlinks` and remove the remote): the
new case has to fail there and pass now. A change that cannot be run: say how someone will see that it works. What else would have helped is one line, marked as later.

## 5. Show it

One screen, in the person's language, in everyday words, told as connected sentences; a number, time or path only where it proves something.

1. In two sentences: why it got through, and what will stop it next time.
2. What happened, as a short line of times, with the harm.
3. The steps that let it through, each in a sentence or two: what it looked at, what it did not. The proof in brackets.
4. The one or two changes, each with what the trial on the old state showed. Happened before: the earlier cure and why it failed.
5. What is still open for the people harmed (who has to be told?), and what is not known. Then one question: shall I put them in?

## 6. After the yes

Make the changes, each as ordinary work with the project's check. Then half a page in `docs/postmortems/<day>-<name>.md`, in the person's language: what happened, why, what let it through, what was changed,
**how to see whether it holds**. No names of people, no customer's data, no secrets. Small faults need none of this.

## Done check

Each cause and each step has its evidence or is marked as a guess; no cause is a person or a lack of care; earlier failures were looked at; one or two changes, at
least one shown to fail on the old state and pass now, or said why that could not be run; nothing changed before the yes.
