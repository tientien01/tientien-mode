---
name: work-report
description: Write the report of a finished plan, wave or milestone in docs/reports/ so that the person who owns the code understands what changed and can check it against the code. Use when such a piece of work is done and its checks pass, or when the user asks for a report of it, or says that one is hard to read. Not for a changelog, a pull request text or a status update.
---

# Work report

One file, `docs/reports/<NNN>-<name>.md` (a project that has only `docs/milestones/` keeps that
folder), for one reader: the person who owns the code, was not there while it was written, and may not know the field. They must be able to say afterwards what
changed and why, and to check any of it without asking you.

## 1. Collect

- Read the plan's Decisions, Discoveries, Progress and results, and `git log` and `git diff` of the work. No
  fact from memory. What no record holds is listed as unknown.
- Find the two to four changes a user or owner would notice. Everything else is one line
  or a link. A change nobody would notice needs no part of its own.
- For each, find the few lines of code that do it. Open them now: line numbers
  in a plan are old.

## 2. Write

Start from `templates/work-report.md` in the folder of tientien-mode, beside this one
(the profile's `templates` win). In the profile's `language.chat`.

Open with what is different now, what the reader must do ("nothing" included), and which parts to read when
time is short. Then two parts that come before any change:

- **Background.** What this part of the project is for, how it works today, why it had to change. For someone who
  knows nothing of it; a reader who does can skip it.
- **What was done**, like the method section of a paper: the steps in order, each with its reason and what came
  out of it, no code. Say which steps matter most and why: those the results rest on.

Each change is a part of its own, in this order:

1. **What it is**, and when the reader meets it. Then one case from start to end: who did what, what happened,
   what it cost. Introduce the people, files and made-up projects of the case before they act; say when it is
   made up.
2. **What happens now**, on the same case, and why this way: what was rejected. A small drawing when things
   happen in order.
3. **The code that does it**, only where it helps to understand or check the change. Say in plain words what the lines do, then a line with the link,
   then the lines, copied by a command (`sed -n '12,20p' <file>`), never typed:
   `[run.sh, line 12](../../scripts/run.sh#L12)`, relative to the report. One to fifteen lines. Two short pieces beat a
   long one. Explain every name the reader needs.
4. **Check it yourself.** A command that ends in seconds, how long it takes, and what it
   prints. Best is one that runs the real function on a small input which the reader can
   change. A slow full test comes second, with its time. Say which shell and folder.
   Measure the time, and say when a busy computer can make a test fail.
   Nothing there may write to the project, send anything out or cost money. A rule for an
   agent cannot be proved by a command: say so, and add `<!-- no check: <reason> -->`.
5. **Tried for real?** What was run outside the tests, how often, with what result. Each number says what it
   counts, against what, and what it means; a lost point says what was missed. Several changes tried the same way
   may share one part for this.

The work has a yardstick (`references/yardstick.md` of tientien-mode): a part that answers its three questions, each
point met, not met or not checked with its proof, then the shortcuts and who should look at it.

Then the decisions the reader would question, each in a sentence or two with what it costs,
and how to undo the work (a command you tried in a temporary clone, conflicts included); **limits to know**, those of the trial and those in use, left out when there are none; for large work and milestones two or
three "what happens if" questions with folded answers. A part that has nothing: left out of
a medium report, said in one line in a large one. Who did what, sessions and cost stay in the plan: link it.

## 3. Style

- Short, everyday words, the way a colleague would tell it. Say who does what.
- First what it means for the reader, then the name of the script or function.
- A word from daily work with agents and git (session, worktree, exit code, review, replay) is
  explained too, or replaced by what it means here. Two equal numbers with different
  meanings ("5 minutes") each say what they count.
- A term of the project is explained where it first stands, or not used. An ID (`D12`) never
  carries the meaning: write the thing, the ID after it with a link.
- One thing has one name from start to end.
- Tables only for numbers or cases to compare, four columns at most.
- No praise of the work, no closing line that repeats, no "not only X but Y", no row of
  three for the sound of it, no bold in every line.
- When the session has a skill for natural writing in that language, use it on the draft, then
  compare numbers, names and negations with the text before.
- The report is understood without opening a link. Shorten by taking out what the reader would not miss,
  never background, a reason or what a number means.

Length follows from that. As a guide: medium work about 1000 to 1500 words, large work or a milestone 2000 to 3000.

## 4. Check

1. `sh <folder of tientien-mode>/scripts/tt_report.sh <report>`: the code shown is the code in the
   file, the links open, every part with code has a check. Fix the report until it says `ok`.
   A note is no error, but read it.
2. Run every command of the report as the reader would, copied from the file. Compare
   what it prints, and its time, with what you wrote.
3. Large work or a milestone, when the session can start an agent: give a fresh one, which may only
   read and run, the report and the repository and nothing else. It answers: what
   changed, why, and what is unknown; it runs each check; it lists each sentence it had to
   read twice or could not follow. Repair those. Otherwise say in the reply that nobody else read it.

## Done check

`tt_report.sh` says `ok`; every command was run and printed what the report says; the status line
still says that the user has not accepted it. Only the user changes that line.
