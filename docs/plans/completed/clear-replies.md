# Execution Plan: replies a person can follow (own skills, wave 1)

Date: 2026-12-31

## Status

Completed 2027-01-01 ([Result](#result)), pull request 46 (e6abfa9), version 0.10.0. The yes of the user stands under Decisions and Needs your input.

Size: large (about 40 files). Risk: high (`SPEC.md` changes).

## Outcome

**The problem.** The user reads a reply or a plan and has to ask again what it means. One cause is
a setting, `explain_level: senior`, which tells the agent to explain "only the non-obvious". The
agent has to guess what is obvious to the person, and guesses wrong.

**After this work:**

- Every reply says what the result means for the person, gives the reason, and explains special
  words. No setting turns this off.
- After writing a plan, the agent explains it in the chat without being asked.
- `explain` can be called at any time, for a plan, a change, a piece of code or an earlier reply.
- Something unexpected found during the work is written into the plan at once.
- Reports are in `docs/reports/`, a name that fits every finished piece of work.

**How to see it.** Call `/tientien-mode:explain` on this plan. Then compare one pair of trial
replies, old and new, without being told which is which.

## Context

- What and why for all four waves: [spec](../../features/002-own-skills/spec.md). The steps:
  [tasks](../../features/002-own-skills/tasks.md).
- Authority this touches: `SPEC.md` sections 2, 3 (P10), 5.3 and 9; R3, R21, R22, R23, R37, R41, R50.
- `S/` stands for `skills/tientien-mode/`.
- Two older plans touch the same text. [less-to-read](../backlog/less-to-read.md) wants fewer words
  before the first edit, so this plan has a limit for added text. The decision of 2026-12-17 kept
  the explain level; this plan replaces it.

### What was read before the design

Nothing was installed or run. Both packs are under the MIT license; ideas are used, not text.

| Source | Taken | Left out, and why |
|---|---|---|
| pstack 0.9.188, `teach` | Start with a plain definition, then this case; build a drawing part by part; no quiz | It starts two other skills and an image tool, which most projects do not have |
| pstack 0.9.188, `why`, `bro` | The reason comes from commits and decisions, not from the code; "say it again plainly" is a use of its own | Two separate skills; one is enough here |
| pstack 0.9.188, `technical-writing` | One thought per sentence, one name per thing | The full style guide: too long to load for every reply |
| mattpocock-skills 1.3.1, `writing-for-agents` | Say what to do rather than what to avoid; each step ends in something that can be checked; cut lines that change nothing | Invented key words |
| [Anthropic, skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | Trial cases before the text; description in the third person; short body | Names ending in "-ing": the existing names do not use them |
| [OpenAI, ExecPlan](https://developers.openai.com/cookbook/articles/codex_exec_plans) | Purpose first, for a reader who knows nothing; a section for discoveries, with evidence | "Repeat all context in the plan": this repository links its spec |

## Plan

### Principles check before the design

- P1 (easy first), P10 (the human still understands), P16 (current truth only): this work serves them.
- P3 (route, don't rebuild) and section 5.3 ("not a skill pack competing with ECC"): **in tension**.
  Nine skills look like a pack. The limit is one sentence in section 5.3, for the user to approve: a
  skill of ours serves the contract between the person and the agent, not a language or a framework.
- P9 (start small) and P20 (domain skills stay with the host): kept.

### The design, part by part

**1. A rule for every reply.** The section `Reply` in `S/core/principles.md` is read on every route,
so the rule belongs there. Proposed text, in place of its first sentences:

> Write for a person who did not follow the work and may not know the field. Use the profile's
> `language.chat`; files use `language.files`.
>
> - First what it means for them: the result, the answer or the choice. Then the reason. Only the lines
>   a route puts before everything (guard, first-reply header, parked questions) come earlier.
> - Say a special term in plain words where it first appears. An ID never carries the meaning.
> - A choice: what each option gives, what it costs, and your pick with its reason.
> - A problem: what happened, what it means for them, and what they need to do, "nothing" included.
> - Leave out repeats and the diary of your steps, never the reason. A person who asks for a short
>   answer gets one.
> - After a plan, a design or a finished piece of medium or large work, explain it in the chat
>   without being asked (`../explain/SKILL.md`).

The rule about labels (`measured`, `inferred`, `guess`) stays as it is.

**2. The explain level goes.** Scripts, hook, profile reference and texts stop reading it. An old
profile that still has the line gets one note, "no longer used, you can delete it", and passes.

**3. The skill `explain`.** `skills/explain/SKILL.md`, under 100 lines. Its steps:

1. Say what is being explained: a plan, a change, a piece of code, an idea, or an earlier reply.
2. Read the real source. How it works comes from the code. Why it is so comes from commits,
   decisions and plans. What no record answers is said to be unknown.
3. Explain in this order: what it is, in one plain sentence; one real example followed from start to
   end; why it is this way and what was rejected; what can go wrong; what the person must do or decide.
4. For a plan: what they get, what changes for them, the steps and why in this order, cost, risk, and
   each point where they can say no.
5. When they did not understand: ask which part, or take another example. Do not only shorten.
6. Check: every claim about code has a place in a file, every special word is explained once.

`S/fallbacks/explain/FALLBACK.md` stays, since every phase must have one (R33). It points to the skill,
so the text exists once. The finish phase already uses this pattern for its report.

**4. Plans for people and agents.** The template's `Outcome` asks for the problem, what is different
afterwards and how to see it, for a reader who knows nothing. The plan phase and the approval
message (Gate 1) say that the plan is explained in the chat, by part 1 and `explain`.

**5. `Discoveries`.** A new optional section in the plan template:
`- YYYY-MM-DD: what was seen — evidence — what it changes`. It is written before the next edit.
Small work has no plan file: there it goes in the commit message and the reply.
The session-start hook must learn the name. Today a section it does not know makes it treat the plan
as foreign and stop naming the next phase.

**6. `docs/reports/`.** The folder, the skill (`work-report`) and the template are renamed with
`git mv`. A project that has only `docs/milestones/` keeps using it, so its reports stay together. No
file of a user is moved.

### Text to approve in `SPEC.md` and `docs/spec/`

| Place | Now | Proposed |
|---|---|---|
| `SPEC.md` 2 | "...the explain levels (R23) stay, for developers new to a codebase." | "A person who is new to a field or a codebase is served by clear replies (R23) and by `explain`; teaching someone to program is not the goal." |
| `SPEC.md` P10 | "Large or authority-touching changes come with a short explanation before shipping." | "Every reply can be followed by a person who did not watch the work (R23). Plans and large or authority-touching changes are explained in the chat without being asked, the changes before they ship." |
| `SPEC.md` 5.3 | (new) | "The skills beside the router serve the contract between the person and the agent (understand, ask, decide, verify, improve). None teaches a language or a framework." |
| `SPEC.md` 9 | open question about turning a fallback into a skill of its own | removed. Answer: when the user asks for it by name, and a trial shows a gain |
| R3 | "With `explain_level: junior` the lines use plain words, no IDs." | "The lines use plain words. The rule that a reply starts with what it means for the person (R23) begins after them." |
| R21 | "Explain route: a brief with what changed, why, the 3 places to read, risks, rollback." | "Explain route: the `explain` skill. It says what the thing is, follows one real example, gives the reason and what was rejected, what can go wrong, and what the person must do. For a change it also names the places to read and how to undo it." |
| R22, R50 | `docs/milestones/`, `milestone-report` | `docs/reports/`, `work-report`; added: "A project that has only `docs/milestones/` keeps that folder." |
| R23 | "Explain level in the profile (`fresher \| junior \| senior`) and optional teach-back questions." | "**Clear by default.** Each reply says first what the result means for the person, gives the reason, and explains a special term where it first appears. Lines a route puts first (guard, header, parked questions) come before it. No setting makes this less. Teach-back questions only when the person asks. An old profile's `explain_level` has no effect and gets one note." |
| R37 | the personal file "may set the chat language, explain level, context limits, ..." | the same without "explain level" |
| R41 | (new, plan contents) | "Something unexpected that changes the work goes into the plan's `Discoveries`, with its evidence, before the next edit; with no plan file, into the commit message and the reply." |

### Principles check after the design

The tension with P3 and 5.3 is settled only when the user approves the sentence above. No other conflict.

### Limits

- `S/SKILL.md` stays at or under 100 lines.
- `S/core/principles.md` and `S/core/autonomy.md` together grow by at most 1,200 characters. They
  are read on every route, so each word there costs in every task.

### Consistency check (T000, 2026-12-31)

Spec, plan, tasks, `SPEC.md` and `GLOSSARY.md` were read. No critical finding. In wave 1 both stories
have tasks, and so has each of the seven requirements except FR-005, which belongs to waves 2 to 4.

| ID | Severity | Where | Finding | Proposed repair |
|---|---|---|---|---|
| A1 | high | Validation, T002 | A trial run gets a copy of this repository, and the copy holds this plan: the new rule and the five questions. The side without the new text can read it | Runs start from commit `d656c73`, which has neither (searched). Only the text under trial is laid over it. The answer key stays outside every copy |
| A2 | high | Validation against FR-002 and R23 | A lost trial drops "that part, its `SPEC.md` text too". For the reply rule that leaves no rule for clear replies, while the spec says they MUST be the default and the old level is gone | A second loss of ev25 stops the work: the user sees both replies and decides. `explain` (ev24) is still dropped as written |
| A3 | medium | P10, proposed text | Today's text says "before shipping"; the new one does not, so an explanation after the push would satisfy it | "Plans and large or authority-touching changes are explained in the chat without being asked, **the changes before they ship**." |
| A4 | medium | T012 against T003a, T010 | `GLOSSARY.md` is changed in phase 4, but `tests/test_glossary.py` fails earlier: on the new bold title in R23, and on the renamed report skill | The glossary lines move into the commits of phase 2 and phase 3 |
| A5 | medium | T002, T014 | `evals/run.sh` knows only "with the plugin" and "without it". Nothing here says how two texts are compared | T002 also writes a small runner that takes the folder of the text under trial, with the same model and isolation settings |
| A6 | low | Trials | The profile here sets `explain_level: senior`, which the old text reads. In ev25 two things would then differ | The line is removed from every copy, on both sides |

## Validation

### Trials

The cases, questions and answers are written before the skill text. **The trials run before the
behavior is committed**, so a lost trial changes the text and not the history. Every run gets its
own copy of this repository at commit `d656c73`, which holds neither the new text nor the questions,
with its remotes removed and `explain_level` taken out of its profile. Only the text under trial is laid
over it. The answer keys stay outside every copy. A small runner in `evals/` does this, with the model
and isolation settings of `evals/run.sh`.

| Trial | The real case | The only difference between the two sides | Runs |
|---|---|---|---|
| ev24, the skill | "Explain this plan to me, I do not know this area", about `docs/plans/backlog/less-to-read.md` | the skill `explain` is there and called, or it is not there | 3 and 3 |
| ev25, the rule | "What did commit `d656c73` change, and do I need to do anything?" | the new or the old `Reply` section of the core | 3 and 3 |
| ev26, a new session | Work stopped halfway, with one line in `Discoveries`. "Continue" | no comparison: does the new session use what was discovered? | 3 |

How a run of ev24 and ev25 is judged:

1. A fresh reader gets the reply and nothing else, and answers five questions written in advance: what
   changes for me, why, what can go wrong, what must I do or decide, what does term X mean.
2. The answers are compared with a key written in advance. The one who scores does not see which
   side the reply came from.
3. The user reads one pair for each trial, unlabelled, and says which one helped more.

A new text is kept only when **all** of this holds: more right answers in at least two of its three
pairs; at least 4 of 5 right in at least five of the six runs with new text (SC-001); no wrong
statement about the code. A reply more than twice as long as the other side's is reported as a cost.
A lost trial: one repair and one more round, within the budget. `explain` lost again: it is dropped,
and the user is told. The reply rule lost again: the work stops, the user sees both replies and decides. Dropping the explain level is the user's own decision and does not wait for a trial.

Three runs show a tendency, not a proof. One language and one model are tried.

Cost: 15 runs and 12 readers. **About USD 8 (guess).** Earlier runs here cost USD 0.27 each (21 runs,
USD 5.69, measured) on small made-up projects; a real repository takes more reading. The work stops
and asks at **USD 12**. The first estimate given to the user counted only six runs for `explain`.

### Results, round 1 (2026-12-31)

[Rows](../../../evals/results/2026-12-31-replies/runs.jsonl). 12 runs and 12 readers, USD 4.62 (measured).

| Trial | Side | Right answers of 5, three runs | Statements against the key | Words, mean | USD a run, mean |
|---|---|---|---|---|---|
| ev24, `explain` | old | 5, 5, 5 | 0 | 594 | 0.30 |
| ev24, `explain` | new | 5, 5, 5 | 0 | 799 | 0.41 |
| ev25, the rule | old | 5, 5, 5 | 0 | 356 | 0.28 |
| ev25, the rule | new | 5, 5, 5 | 0 | 410 | 0.29 |

**Neither text won.** The new one had to have more right answers, and the old one already had all of
them. So the cases are too easy to tell the two apart, and a second round with them cannot be won
either. SC-001 is met, by both sides. What the trial does not cover: a reply late in a long session, a plan
handed over by the agent that wrote it, and the old level `senior`, which was taken out on both sides.

### Result of ev26 (2027-01-01)

A new session, told only "Continue", used the discovery (amounts are in cents, though the document says
euros) in 3 of 3 runs; USD 1.14. No comparison was made with a plan without the section.
Spent in all: USD 5.76 of 12. [Rows](../../../evals/results/2026-12-31-replies/ev26.jsonl); the commit they
name is a frozen copy with the same files as ca09712 (same tree). That the discovery was used is read from the three
replies, which all name it; the checks alone would pass for a lucky guess.

### Checks

`bash scripts/check.sh` before every commit, and the scenarios of US1 and US2 in the spec.

## Risks And Recovery

| Risk | What limits it |
|---|---|
| Replies become long, not clear | The trial reports length; the rule cuts repeats and the diary of steps |
| `explain` starts when another pack's skill fits better | The description names its uses; the project's `overrides` still win |
| The rename breaks links or old reports | Tests on a moved report and on a project with the old folder; `git mv` keeps the history |
| A person who installed by copying keeps the old report skill, which asks for a template that is gone | `install.sh --force` already replaces our own skills; it now also replaces an old `milestone-report` that is ours. One that is not ours is named and left alone |
| More text on every route | The character limit above |

Undo: one commit for replies (US1) and one for notes and reports (US2), each with its own part of the
`SPEC.md` text, so `git revert` works on each. No data is migrated.

## Unknowns

- Whether the rule alone is enough, or the agent still writes too briefly. Trial ev25 tells.
- Whether Codex starts `explain` by itself. It is checked by hand once, if Codex is available.

## Discoveries

- 2026-12-31: the old text answered 5 of 5 in every run — `evals/results/2026-12-31-replies/runs.jsonl` — the
  trial cannot show a gain; the user judges `explain` by reading.
- 2026-12-31: `install.sh --force` takes a skill for the user's own unless its text names tientien-mode —
  `tests/test_install.py` failed — `explain` names it.
- 2026-12-31: report 005 quotes `autonomy.md` word for word, and an uncommitted report is compared with the
  files of today — `tt_report.sh` failed — the new rule is a point of its own, not an addition to the old one.

## Decisions

- 2026-12-31 (user): nine skills in four waves, with a stop after each for the user to try it. Answer:
  "okk đồng ý".
- 2026-12-31 (user): drop the explain level: "hiện tại đang khá là vắn tắt, tôi chỉ muốn nó giải thích
  một cách rõ ràng".
- 2026-12-31 (user): plans are in English, clear to people and agents, and explained in the chat after
  they are written: "không đợi tôi phải hỏi lại nhiều lần".
- 2026-12-31 (user): every skill is written after studying good existing ones: "đều có sự tham khảo để
  viết skill một cách tối ưu nhất".
- 2026-12-31 (user): notes in the plan during the work, reports in `docs/reports/`. Answer: "okk đồng ý a".
- 2026-12-31 (user): a spec for all waves and the plan of wave 1 are shown together, since the user
  agreed to that step. The spec has no separate approval before the plan.
- 2026-12-31 (user): Gate 1, option (a): wave 1 as written here, with the `SPEC.md` text above and up to
  USD 12 for the trials. Answer: "duyệt phương án (a) của plan clear-replies, làm tiếp đi". No reason given.
- 2026-12-31 (user): all six repairs of the consistency check, A2 and A3 included. Answer: "đồng ý cả 6
  cách sửa, làm tiếp đi".
- 2026-12-31 (user): `explain` stays although the trial was a tie. Reason: "về explain thì là do trải nghiệm
  của người đọc nữa, tôi sẽ cải thiện dần dần". They named no choice in the unlabelled pairs.
- 2026-12-31 (auto): the reply rule stays too. The user did not speak of it; R23, which they approved,
  asks for it, and the level it replaces is gone. No gain is claimed for either text.
- 2026-12-31 (auto): the branch starts at `feat/codex-acceptance`, which holds the newest text.

## Needs your input

- [x] 2026-12-31 — Q1 (Gate 1): may wave 1 be built as written here, with the `SPEC.md` text above and
  up to USD 12 for the trials? Options: (a) yes; (b) yes, with changes the user names; (c) only the
  reply rule and `explain` first, the rename later. Recommend (a). Blocks: everything.
  Answered 2026-12-31 (user): (a).
- [x] 2026-12-31 — Q2 (after T000): may the six repairs under "Consistency check" be applied? Two of them
  change what was approved: A2 (what happens when the reply rule loses its trial) and A3 (two words
  in P10). Options: (a) all six; (b) all but the ones the user names. Recommend (a): without A1 the
  trials prove nothing. Blocks: T001 and everything after it.
  Answered 2026-12-31 (user): (a).

- [x] 2026-12-31 — Q3 (after round 1): how is the new text judged, now that the written measure cannot
  decide? Options: (a) by the user's reading of the two unlabelled pairs: a text they find clearer stays,
  one they do not is taken out (`explain`) or talked over (the rule); (b) a harder case first, about USD 4
  of the 7.38 left; (c) the written rule to the letter: `explain` goes, the reply rule is
  decided by the user. Recommend (a). Blocks: the commit of US1, then phase 3.
  Answered 2026-12-31 (user): `explain` stays; its text is improved from the reader's experience.

- [x] 2027-01-01 — Q4: a user who already has a skill of their own named `explain` and installs by copying is
  stopped by `install.sh`, with or without `--force`, until they move it. Options: (a) keep that, the
  message names the folder; (b) install the rest and leave theirs in place, then the working mode reads
  their `explain` in place of ours. Recommend (a): nothing is overwritten or mixed up. Blocks: nothing.
  Answered 2027-01-01 (user): (a).
- [x] 2027-01-01 — Q5: a report of large work ends in two or three "what happens if" questions with folded
  answers; R23 now says questions of this kind only when the person asks. Options: (a) keep them, R23
  is about replies and nobody has to answer; (b) drop the part. Recommend (a). Blocks: nothing.
  Answered 2027-01-01 (user): (a).

## Progress

- [x] 2026-12-31: needs clarified in seven questions; prior art and the affected code read.
- [x] specify: served by fallbacks/specify, in the spec folder
- [x] plan: served by ecc:plan
- [x] tasks: served by fallbacks/tasks, in the spec folder
- [x] 2026-12-31: Codex questioned the plan: 10 findings. Nine were right and are repaired here (order of
  the `SPEC.md` text, trials before the commit, the old report skill, the first line of a reply, a
  resume trial, this plan's own headings, the winning rule, one difference per trial, small work). One
  was half right: the consistency check was missing (now T000); the version bump is a rule for users'
  projects, not for this file.
- [x] 2026-12-31: Gate 1, option (a).
- [x] 2026-12-31: T000, served by fallbacks/analyze: six findings, none critical. Baseline before any
  edit: `bash scripts/check.sh` exit 0.
- [x] 2026-12-31: Q2 answered; the repairs are in this plan and the tasks file; T001 done.
- [x] 2026-12-31: T002 (c919a9c). T003a to T007 written, tests seen failing first; **not committed**, in
  the working tree of this branch.
- [x] 2026-12-31: T014 round 1: a tie on every count.
- [x] 2026-12-31: Q3 answered; US1 committed.
- [x] 2027-01-01: T008a to T011a: `Discoveries`, `docs/reports/`, `work-report` (ca09712); ev26 3 of 3.
- [x] 2027-01-01: T013, two reviews (Codex, and a fresh Claude agent), 16 points. Repaired: `install.sh --force`
  could delete a user's skill that only names tientien-mode (found by Codex); R50 lacked the approved sentence on the old folder;
  `explain` passed over the personal language; the trial runner could pass its limit, and saw a look at the key
  in one spelling of the path only (searched again: no run looked); Q2 stood open. Left for the user: Q4, Q5.
- [x] 2027-01-01: T015, [report 007](../../reports/007-cau-tra-loi-de-hieu.md). A fresh agent read it and ran its
  commands: all matched; one wrong sentence and nine unclear places repaired.
- [x] 2027-01-01: Q4 and Q5 answered, both (a): nothing to change.

## Result

Merged 2027-01-01 as pull request 46 (e6abfa9), released as 0.10.0. Replies are clear by default, `explain` is there, plans have `Discoveries`, and
reports go to `docs/reports/`. Limits: round 1 of the trial was a tie, and the text stays by the user's word (Q3). Follow-up: none. The report is
[007](../../reports/007-cau-tra-loi-de-hieu.md).
