# Feature: nine skills, and replies a person can follow

This spec covers four waves of work. It says what each part must do for the person who uses
tientien-mode, and why. How wave 1 is built is in its [plan](../../plans/completed/clear-replies.md).
Each later wave gets a plan of its own when the wave before it has been tried by the user.

| Status | Created | Milestone |
|---|---|---|
| Draft: goal, scope and order agreed 2026-12-31; stories and acceptance wait for the user | 2026-12-31 | Own skills, waves 1 to 4 |

## Why

A person who uses coding agents, and is not an expert in everything the agent touches, meets
three problems today:

1. **They cannot follow the agent.** Replies and plans are short, full of internal names, and
   leave out the reason. The person has to ask again.
2. **They cannot say precisely what they want.** The agent then guesses the missing part.
3. **They cannot tell whether to trust the result.** A number, a pile of tests or a confident
   choice looks like proof and may not be.

The user named 21 needs. Nine become skills, because a person wants to call them by name. The
other needs improve parts that exist.

## User stories

### US1 (P1, wave 1): I understand what the agent tells me

As a person who did not follow every step, I want each reply, plan and choice explained in
plain words, so that I can decide without asking again.

Independent test: a fresh reader who sees only the reply answers questions about it.

1. Given any task, When the agent replies, Then the reply says first what the result means for
   the person, gives the reason, and explains a special term where it first appears.
2. Given a plan was written, When the agent hands it over, Then it explains the plan in the chat
   without being asked: what the person gets, the steps and their order, the cost, the risks,
   and what needs their yes.
3. Given something is not understood, When the person says so or calls `explain`, Then the agent
   explains it another way, with an example, and does not only repeat it.
4. Given an old project that still sets an explain level, When it is used, Then nothing fails,
   and one note says that the line can go.

### US2 (P1, wave 1): what was learned during the work is not lost

As the owner of the code, I want discoveries and decisions written down when they happen, and a
report when the work is done, so that I can still understand it a month later.

Independent test: stop a piece of work halfway; a new session names what was discovered.

1. Given the agent finds something unexpected that changes the work, When it finds it, Then the
   plan holds it, with its evidence, before the next change to the code. Small work without a plan
   says it in the commit message and the reply.
2. Given a finished piece of medium or large work, When the checks pass, Then a report is in the
   reports folder and uses what the plan recorded.
3. Given a project that already has reports in the old folder, When a new report is written, Then
   it joins them there, and every old report still opens.

### US3 (P1, wave 2): `rephrase` turns my words into a clear request

1. Given a vague request, When `rephrase` runs, Then the person sees their request with the right
   terms, what each term means, what was assumed, and one question for each missing fact that
   would change the result.
2. Given the request is already clear, Then the skill says so and changes nothing.
3. Given the person has not agreed, Then no work starts from the new wording.

### US4 (P1, wave 2): `research-decision` rests on sources, not on memory

1. Given a choice the person cannot judge, When the skill runs, Then it shows what the official
   documents say and what comparable projects chose, with links and the date they were read.
2. Given most projects choose X, Then the skill also says where their situation differs from this one.
3. Given the person chose, Then the record holds the reason, what was rejected, and what would
   make the choice worth another look.
4. Given nobody can tell when a decision is recorded, Then one written rule says it.

### US5 (P2, wave 2): `help` shows me where I am and what I can do

1. Given a person new to the project, When they call `help`, Then they see the state of the
   project, what is not set up, and the three most useful things to do next.
2. Given a need in the person's own words, Then `help` names the skill or route for it.

### US6 (P2, wave 2): `choose-model` keeps models and thinking levels up to date

1. Given no choice was made, When the skill runs, Then it proposes a table: kind of work, level,
   model and thinking level, with the source and the date of each.
2. Given the person approved the table, Then agents follow it without asking for each task.
3. Given the table is old or a named model is gone, Then the person is told, and nothing changes
   without their yes.

### US7 (P2, wave 3): `write-agents-md` writes the file agents really need

1. Given a project, When the skill runs, Then the file holds only what an agent cannot find by
   itself: commands, rules of this project, limits, traps.
2. Given a file that exists, Then the skill proposes what to remove as well, each with a reason.

### US8 (P2, wave 3): `make-verifier` proves that the product works

1. Given a project, When the skill runs, Then the project has a repeatable way to use the product
   as a person would, and the skill showed it failing on a seeded fault.
2. Given a property that a unit test cannot hold (looks, quality of an answer, stability), Then the
   verifier names another way to judge it, and says when a person must judge.

### US9 (P2, wave 3): tests, numbers and documents earn their place

1. Given the agent wants to add a test, Then the test can fail for a fault someone would notice.
2. Given a test guards nothing that exists any more, Then the agent proposes to remove it.
3. Given a reported number, Then the reply says how hard and how real the case behind it was.
4. Given a document, a README or a pull request text, Then it is written for a named reader.

### US10 (P3, wave 4): `improve-skill` looks after the skills I have

1. Given a sign that a skill is not used, used wrongly, skipped in part, out of date, a double of
   another, or no better than nothing, Then the agent says so in one line, with the evidence.
2. Given the person agrees, Then the old and the new text are tried on the case that went wrong,
   and the new one stays only when it did better.
3. Given a skill from an installed pack, Then the skill reports the problem and does not edit it.

### US11 (P3, wave 4): `review-workflow` learns how I work

1. Given the person calls it, Then it reads past sessions of this project only, and asks before
   it reads those of another.
2. Given a task came back and no route fits it, Then the skill proposes one.
3. Given a finding, Then it shows the sessions it rests on and changes nothing without a yes.

### US12 (P2, proposed 2027-01-01): `work-like-me` learns how I like to work

Waits for the yes in [its plan](../../plans/active/work-like-me.md).

1. Given the person calls it, Then it reads only what they typed in past sessions of this project, and says how many
   and from when to when.
2. Given a wish seen in two sessions, Then the page has a line for it that says when it holds; one seen once is left out.
3. Given a wish that would loosen a gate, a check or a question before an action, Then it is named and not written.
4. Given something the sessions leave open that would change a line, Then it asks, one question at a time, until nothing of
   that kind is left or the person says it is enough.
5. Given the whole page was shown, When the person says yes, Then it is saved in a private place that the host reads in
   every session, never committed, and the reply says how to remove it.
6. Given a page exists, When it is called again, Then it updates that page and shows what changed.

## Requirements

- FR-001: Every skill MUST work in any project, on both supported hosts, with no pack installed.
- FR-002: Clear replies MUST be the default. No setting makes them shorter or vaguer.
- FR-003: Every new skill MUST name what it was compared with, what was taken, what was left out,
  and the license, in the repository's research notes.
- FR-004: A skill stays only after a trial: three runs with it and three without, on a real case,
  against criteria written before the runs. The user reads one pair.
- FR-005: No skill MAY install anything, change a model, edit another skill or read another
  project's sessions without the person's yes.
- FR-006: Existing projects MUST keep working: old settings and old folders cause no failure.
- FR-007: Each wave ends in a report. With the user's yes to several waves at once, the next one starts
  without waiting for their try.

## Success criteria

- SC-001: A fresh reader who sees only the reply answers at least 4 of 5 questions about it, in at
  least 5 of the 6 runs that use the new text in wave 1.
- SC-002: The user says, after each wave, that they could follow it without asking again.
- SC-003: Each skill serves a need no other skill serves (R4; until 2027-01-01 a limit of 15 stood here).
- SC-004: The project's own check passes after every commit.

## Edge cases

- The person asks for a short answer: they get one. The rule sets the default, not a minimum length.
- The person writes in one language and the files are in another: chat follows the person.
- Past sessions hold a secret: it is not repeated in a finding.
- A trial shows no gain: the skill is repaired once and tried again, or it is dropped and the user
  is told.

## Clarifications

### 2026-12-31

- Q: 21 skills or fewer? → A: new skills where a person calls them by name, the rest improves
  existing parts. It began as six; `improve-skill`, `explain` and `choose-model` were added.
- Q: For whom? → A: for everyone who installs the plugin.
- Q: When is explaining active? → A: a rule for every reply, and the skill `explain`.
- Q: When is a skill good enough? → A: FR-004.
- Q: Who changes models? → A: the skill proposes a table, the user approves it once.
- Q: Which past sessions may be read? → A: this project's; others only after asking.
- Q: Where do notes go? → A: into the plan during the work; a report in `docs/reports/` at the end.
- The user dropped the explain level: "dù tôi có là expert thì cách giải quyết hiện tại cũng khá là
  khó hiểu, nên để cho skill giải thích lo thì hơn".

## Assumptions

- Skill names are English, like the ones that exist.
- Each wave is released only when the user asks for a release.
