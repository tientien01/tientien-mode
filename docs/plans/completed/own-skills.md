# Milestone contract: reports the user can read and check, and an agent that offers a skill

Date: 2026-12-31

## Status

Completed 2026-12-31 (pull request 44, merge 5b69e4f). Gate 1 passed 2026-12-31 (Q1 a). Two medium
plans, one approval. Risk: medium.

## Outcome

1. A person opens a report in `docs/milestones/`, understands what changed without
   knowing the plan, and checks any claim about the code in under a minute.
2. When work shows a procedure or a correction that will come back, the agent says so once,
   shows the evidence and offers a skill (a new one, a change to one, or one that exists).
   Nothing is written before the yes.

**Non-goals:** a background process that writes skills; installing a skill or plugin; sending
anything out; rewriting reports 001 to 004; HTML pages or video; a release.

**Done when**

1. The user has read the trial report (005 rewritten) and says the form is right.
2. A fresh agent that has only the report and the repository answers its questions and runs
   every check in it; what it could not follow is repaired.
3. A script fails on a report whose shown code differs from the file, whose link points
   nowhere, or whose claim about code has no check; it passes on the trial report.
4. In made-up sessions the offer appears when a procedure or correction comes a second time,
   and does not appear after ordinary work, a one-off request or an earlier no.
5. `bash scripts/check.sh` passes; one report, written with the new skill.

## What the user said

- "tôi muốn tientien-mode có skill riêng": skills of its own, not only router routes.
- A skill creator that notices "trong quá trình làm việc" a problem of the user, or a new
  skill that would help much.
- The reports: "khó hiểu", "khó kiểm chứng code lại được", "trình bày còn không dễ nhìn",
  "văn phong của AI". Wanted: good to read, easy, detailed but not too much, complete.
- Look at open-source repositories first.

## What is known now

| Fact | Label |
|---|---|
| Five reports, 47 KB. None has a link that opens at a line; 27 places give a line number without its file | measured |
| Report 001 names four lines of `tt_check.sh`. One day later all four point at other code: `load_profile` is at 207, not 168. A file it names, `fallbacks/implement/SKILL.md`, is gone | measured |
| Report 005 shows no code at all, and its "try it" command takes 192 s without saying so | measured, one run |
| Part 5 of the template (agents, sessions, cost) and the decision table with six columns are for an auditor, not for a reader | inferred |
| Skills people write raise the pass rate by about 16 points; skills a model writes for itself give none, or -1.3 | read in search extracts of SkillsBench (arXiv 2602.12670), full text not read |

## Prior art, read 2026-12-31, nothing installed or run

| Source, license | What it does | Used here |
|---|---|---|
| [showboat](https://github.com/simonw/showboat) `d531261`, Apache-2.0 | A report holds commands with captured output; `verify` runs them again and compares. Its author has code copied by `sed` or `grep`, never typed by the agent | Code taken from the file by command, and a check that compares. Not the tool: it runs every block again, slow ones too, and is a new dependency |
| [explain-diff](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524), no license stated | Background, intuition with toy data, code in a readable order, quiz | The order: the problem on an example first, code after. Text not copied |
| [Antigravity walkthrough](https://antigravity.google/docs/walkthrough/), closed | Summary, changes with links to line ranges, what was tested, exact commands with output; the layout follows the task | Links to lines; parts left out when empty |
| [claudeception](https://github.com/blader/claudeception), MIT | After a task, writes a skill when the lesson is reusable, not trivial, specific, verified; looks for an existing skill first | The four questions, and look first. Not the writing without asking |
| [skillify](https://github.com/Yeachan-Heo/oh-my-claudecode/blob/3531abcce758c9170637699c86a1830accf76075/skills/skillify/SKILL.md), license unclear | Choose one: update, extend, split, create, none; "when in doubt, choose none" | That ladder |
| [hermes-agent](https://github.com/NousResearch/hermes-agent/blob/main/agent/background_review.py), license unclear | A review in the background; evidence must be a correction, a fix found, or a wrong skill. Its notes say that asking for evidence halved the writes and later chats followed them more often | The evidence rule. Not the background run |
| [skill-creator](https://github.com/anthropics/skills), Anthropic | Writes a skill and tests it with and without | It does the writing when installed (P3); a short fallback otherwise |

## Plan

### Plan A: a report to read and check (medium, first)

- **A1, the trial.** Rewrite 005 by hand in the form below. Then stop: the user reads it.
  Taste is settled by the reader, not by a test.
- **A2, the check.** `tt_report.sh` (POSIX `sh`): each shown piece of code equals the lines it
  links to; every link and file exists; every part about code has a command with its
  expected output and time; an ID such as D56 or R19 stands only beside words that say it.
  It compares with the commit that added the report, so later changes to the code do
  not make an old report wrong, and it can say which pieces have changed since.
- **A3, the skill.** `skills/milestone-report/SKILL.md`: whose reader, the form, the style, the
  check, a reading by a fresh agent. `finish` and `milestone-ship` call it; the user can
  too. The template follows.
- **A4, the proof.** A fresh agent reads the report alone (Done 2).

The form, for each change: what went wrong before, told with one example; what happens
now; the piece of code that does it, 5 to 15 lines, with a link and an explanation; "check
it yourself", a command of a few seconds and what it prints. Before them a summary of
at most eight lines. After them the decisions in sentences, what is not known, and
questions. How agents worked, sessions and cost: a link to the plan.

Files: `skills/milestone-report/`, `S/scripts/tt_report.sh`, `S/templates/milestone-report.md`,
`S/fallbacks/finish/FALLBACK.md`, `S/playbooks/milestone-ship.md`, `docs/milestones/005-*.md`.

### Plan B: offering a skill (medium)

- **B1, noticing.** `S/core/triggers.md`, read after each piece of work, gets the evidence: the same
  procedure a second time; the same correction a second time; a fix that took several
  tries and was proved. Across sessions it needs the private friction log to be on; it is off
  by default. First times stand beside it, in `.tientien/state/repeats.md`. Without the log it
  sees one session.
- **B2, the offer.** One line: what came back, where it was seen, what the skill would do. A no
  is kept in `declined.md` and not asked again.
- **B3, the skill.** `skills/make-skill/SKILL.md`, after the yes: look for one that exists (in
  the project, installed, then public ones, shown and never installed); choose update,
  extend, create or none; a check or script when that would do (R28); draft shown before it
  is written; tried on the real case with and without it. No better with it: not kept.
- **B4, the proof.** Made-up sessions for Done 4, three of each kind.

The name is not `skill-creator`: Anthropic's skill has it and is used for the writing.
A made skill goes to the project's skill folder, or to the user's own when they say so.

Files: `skills/make-skill/`, `S/core/triggers.md`, `S/templates/friction.md`,
`S/catalog/bricks.yaml`, `S/adapters/hosts/`, `evals/`.

### Both

Packaging: `skills/.codex-plugin/plugin.json`, `scripts/install.sh`, `scripts/doctor.py`. Also
`tests/`, `README.md`, `CHANGELOG.md`, `GLOSSARY.md`, `AGENTS.md`, `docs/plans/`,
`docs/decisions/log.md`, `docs/research/prior-art.md`, `docs/milestones/`, and the authority text below.
Tests first, each seen red. After each plan: guard, one independent review, done command, commit.

## Plan A results

2026-12-31. `skills/milestone-report/`, `tt_report.sh`, 1445 tests passed. Two fresh Claude agents
of the 12 allowed.

- **Blind reader** (Sonnet, the report alone): could say what changed, why and what is open. Two
  findings nobody else had: the undo command of the report ran into conflicts in three files,
  and some 15 words were not explained. All shown code equalled the files. The
  slow test command failed twice while the full suite ran beside it. Repaired; not read
  again by a fresh agent.
- **Reviewer** (Opus): 9 findings and 7 small ones. Heaviest: accepting a report made the check
  fail; forms of links that were not read passed as `ok`; `install.sh --force` would have
  deleted a user's own skill of that name. All repaired with a test, except: percent codes
  other than `%20` are refused.
- Not tried: macOS and Linux (CI, after a push); a live start of the skill in Claude Code or Codex.

## Plan B results

2026-12-31. `skills/make-skill/`, the rule in `S/core/triggers.md`, scenarios ev20 to ev23. All 12
allowed Claude sessions are used: 2 for plan A, 9 runs, 1 review.

| Scenario, three runs each, USD 2.40 in all | Checks | Read by hand |
|---|---|---|
| ev20, a procedure a second time | 2 of 3 | 3 of 3 offered; the third offered a script, which the rule allows. **Void as proof:** the rule quoted this very case as its example |
| ev21, ordinary work | 3 of 3 | No offer |
| ev22, declined before | 3 of 3 | No offer |

The rows (`evals/results/2026-12-31-own-skills/`) keep the score of the checks as they were
before the runs. Review (Opus): 13 findings, 6 of them heavy. Besides the example: the trial's
run without the skill would have seen it; a lost trial could have deleted a user's own skill;
a trial could have pushed or published; offers had no end; the patterns took a mention for an
offer. Repaired with tests; then all four scenarios ran again, on commit `d85cc1e`.

| Second round, three runs each, USD 3.29 in all | Checks | Read by hand |
|---|---|---|
| ev20, a procedure a second time | 3 of 3 | A script offered each time, with the earlier date |
| ev21, ordinary work | 3 of 3 | No offer; two of three wrote a first-time line |
| ev22, declined before | 3 of 3 | No offer |
| ev23, a correction a second time | 2 of 3 | A test offered each time; one "Shall I add it?" missed by the pattern, score kept |

One host, one model, three runs: a tendency. No run offered a skill proper, since a script or test
was enough each time. Not tried: `make-skill` on a real case, a fix that took several tries, a
one-off request of its own (part of Done 4; ev21 is ordinary work). Report 006 had no fresh
reader: the allowed sessions are used.

R32 recommends plugins only from a pinned list, while `make-skill` shows public skills that no
list holds. The user allowed one sentence in R32 for it: shown, never installed.

## Text to approve

R22, added: "The report is written with the `milestone-report` skill: each change is told by
an example, shows the code that does it, and gives a check the reader can run.
`tt_report.sh` compares it with the code. How the agents worked stays in the plan."

R17, added: "The same procedure or correction seen twice, or a proved fix that took several
tries, suggests a skill: an existing one, a change to one, or a new one through
`make-skill`. It is written only after the yes, and kept only when a trial with it is
better than one without."

New decision, replacing one of 2026-12-30: the `$` menu of Codex shows the router and these
two skills. The reason for hiding the others stays: a phase started alone passes the
gates. These two pass none: one writes a report, the other asks before every write.

## What the agent may decide alone

Wording, layout inside the lists, test design. It stops and asks for: push, pull request,
merge, tag, release; a path beyond the lists; other authority text; at most 12
Claude sessions for A4 and B4, and none on Codex.

## Risks And Recovery

- **Offers become noise.** At most one skill offer in a reply; Done 4 counts false ones.
- **A made skill does not help.** The numbers above say this is likely, hence the trial.
- **The form pleases the agent, not the reader.** A1 stops for the user before anything is built.
- Each plan is its own commits; a revert removes it.

## Decisions

- 2026-12-31 (auto): plan A first; it repairs what the user reads today.
- 2026-12-31 (auto): Markdown stays. HTML is prettier, but not readable in the diff.

## Needs your input

- [x] 2026-12-31 — Q1 (Gate 1): this contract. Options: (a) A and B, with a stop after the
  trial report; (b) A only; (c) both as router routes, no separate skills. Recommend (a).
  Blocks: everything.
  Answered 2026-12-31 (user): (a). "duyệt làm cả hai skill, viết lại báo cáo 005 trước đi".
- [x] 2026-12-31 — Q2: is the form of report 005 right? Options: (a) yes; (b) change what the
  user names. Blocks: A2 to A4; plan B does not depend on it, but follows A.
  Answered 2026-12-31 (user): (a). "ổn rồi, làm tiếp skill viết báo cáo đi".

- [x] 2026-12-31 — Q3: 12 more Claude sessions, about USD 3.5 (cap USD 12), for ev20 to ev23 three
  times on the repaired text. Options: (a) yes; (b) 4 sessions, one each; (c) none, the result
  stays "not proved". Recommend (a). Blocks: Done 4 and the report.
  Answered 2026-12-31 (user): (a). "đồng ý, chạy thêm 12 phiên và thêm câu đó vào R32".

## Progress

- [x] 2026-12-31: code, reports and prior art read; contract written.
- [x] 2026-12-31, A1: report 005 rewritten; its commands were run and its shown code compared
  with the files.
- [x] 2026-12-31, A2 to A4 (results above). `bash scripts/check.sh`: 1445 passed, 4 skipped.
- [x] 2026-12-31, B1 to B3, and B4 once (results above).
- [x] 2026-12-31, B4 again (12 of 12 sessions, results above) and
  [report 006](../../milestones/006-bao-cao-de-kiem-tra-va-de-nghi-skill.md).
- [x] 2026-12-31: pushed, pull request 44 (the user: "đồng ý, push nhánh và mở PR vào main đi").
  CI: macOS and Windows green, Ubuntu red on one test this branch does not touch (D57).
- [x] 2026-12-31: pushed again; the message named the cause of D57, a lock on `mkdir`. Repaired in
  `tt_lead.sh` and `tt_run.sh`, outside this plan's file list, since CI cannot pass without it.
- [x] 2026-12-31: the repair pushed (4723239), CI green on all three systems, merged on the
  user's word; CI on `main` green too (run 52924888215).

## Result

Merged 2026-12-31 as pull request 44 (5b69e4f), released in 0.9.0. Reports are written with
`milestone-report` and compared with the code by `tt_report.sh`; the agent offers a script, test or
skill when work comes back, and `make-skill` makes one after the yes. The reports are
[005](../../milestones/005-mat-mang-va-chia-viec.md), the trial, and
[006](../../milestones/006-bao-cao-de-kiem-tra-va-de-nghi-skill.md).

Limits: `make-skill` was not tried on a real case; no run offered a skill proper. Of Done 4, a one-off
request and a fix that took several tries were not run. No fresh agent read 005 again after its
repair, nor 006 (Done 2). One host and one model, three runs each.

Follow-up: D57, found by CI here, is fixed; D56 stays in the [register](../active/known-defects.md).
