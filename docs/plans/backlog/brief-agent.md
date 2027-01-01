# Execution Plan: a skill for the brief an agent gives to another agent

Date: 2027-01-01

## Status

Not started. Gate 1 is Q1. When it opens: move it to `../active/`, write `docs/features/<next number>-brief-agent/` (`spec.md`,
`tasks.md`) from the sections below, and run the consistency check.

Size: large (about 20 files). Risk: medium; high for the text in `docs/spec/`.

## Outcome

**The problem.** A subagent, or an agent on the other host, knows only what its brief says. What the brief leaves out is lost or
guessed. Nobody can see from the brief alone whether it is good, and nothing here looks at it, before or after.

**Afterwards** the skill `brief-agent` is used whenever work is handed over, to a subagent or to the other host. It asks first whether to
hand over at all, writes the brief with the parts that matter, names the installed skill the worker should use **on its own host**,
checks the brief before it goes, and checks the result when it comes back. Its effect can be measured, and the
measurement says what to change in it.

**How to see it.** Ask for a review by a subagent, and read the brief that goes out: goal, scope, done when, skill, return.

## Context

### Measured here (2027-01-01, sessions of this project, counts only, by keywords: approximate)

| | All, without web pages (87) | Since 2026-12-30 (24) |
|---|---|---|
| Worker rules in the first line | at most 64 | 24 |
| Says when it is done | at most 51 | 21 |
| Names a skill, or "none fits" | 2 | 1 |

The rule about the skill is from 2026-12-30 (f339c56). So lately the briefs have their parts, and **the skill line is the real gap**. In
the logs of 113 subagents the median is 12 tool calls and no failed one; 1 opened a skill. Another 33 went straight to an
agent of an installed pack, which uses what is there in another way.

### What others do (read, nothing installed or run)

| Source | Taken | Left out, and why |
|---|---|---|
| [`delegation-brief`](https://github.com/42-evey/hermes-plugins/blob/e42d2a800dbb624cd63a6b2bac44ded36a0dff35/skills/autonomous-ai-agents/delegation-brief/SKILL.md) (MIT) | Known and ruled out; the person's words as they are; a review gets the code, never the Lead's conclusion; a report is a claim | Time limits in the text: the launcher has one |
| [`agent-delegation`](https://github.com/qwenlm/qwen-code/blob/5d0cc92834bf8fab3467f1948ca17d36fcb7e6d0/packages/core/src/skills/bundled/agent-delegation/SKILL.md) | "Never delegate understanding"; the real question, not a list of steps | - |
| [`paseo-handoff`](https://github.com/getpaseo/paseo/blob/d3589eb76987f92cdb624cdca840fe39edae5685/skills/paseo-handoff/SKILL.md) | What was tried and why it failed | Eight headings for every task |
| mattpocock `writing-for-agents` 1.3.1 (MIT) | An end that can be checked; cut what changes nothing | - |
| [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system) | Objective, output format, tools and sources, boundaries | - |

Papers, abstracts only: context counted for more than technique, a role ("you are an expert") gained nothing
([2612.36623](https://arxiv.org/abs/2612.36623), advice, not code); repairing what was lost in a handover helped more than better wording, and the most
frequent loss was often not the one that hurt ([2612.21020](https://arxiv.org/abs/2612.21020)); what is left open is filled from the code's
habits, wrongly when the person wants something else ([2612.46079](https://arxiv.org/abs/2612.46079)). **Against this plan:** over 8,000 runs found no form of
handover that was better throughout, and one agent was cheapest ([2612.04274](https://arxiv.org/abs/2612.04274)).

## Plan

### The skill

`skills/brief-agent/SKILL.md`, under 100 lines. The agent may start it by itself; so may the person.

1. **Hand over at all?** Small or tightly coupled work: do it yourself, and say so.
2. **Write the brief.** First line: the worker rules. Then, each on a line of its own, left out only with a reason:
   - `Goal:` what for, and why; a requirement of the person in their own words
   - `Known:` what is found, what was tried and failed
   - `Scope:` what it may read and change, what not
   - `Done when:` what can be checked, with the command
   - `Skill:` see below
   - `Return:` form, length, evidence; what to say when nothing was found

   A review gets the change and the requirement, never what the Lead believes about them.
3. **Name the skill.** The core of tientien-mode: what is installed does the how.
   - Ask for the worker's host: `tt_resolve.sh --host <worker's host>`. Order: what an authority file requires, what the profile
     prefers, what the resolver names, another installed one after reading it, the fallback of tientien-mode.
   - One process skill at most, with its reason and when to open it. "none fits" is a good answer: a skill that does not fit can
     make the result worse (research notes 4.15).
   - Not one that only the person may start. Nothing is installed; a missing one is suggested to the person.
   - A worker without the right to start skills gets the path of the file to read.
4. **Check before sending:** `tt_brief.sh <file or ->` names a part that is missing, and a skill that is not on that host. It knows *there
   or not there*, never *good or bad*. `tt_run.sh` runs it on each card: first as a warning.
5. **Check what comes back.** Run the evidence again; `tt_guard.sh`; was the named skill opened (log of the worker)? Not
   accepted: say which of three it was, the brief, the worker or the task, and what the brief lacked.

The handoff rules in `references/agents.md` move here, so that they stand once.

### How it is measured, and made better

One number would mislead: a brief with every part can still be a bad one. So three levels, and the second decides.

| Level | What is counted | From where | What it is good for |
|---|---|---|---|
| 1. The brief | Parts present; a skill named that exists on that host | `tt_brief.sh` | Cheap, each time. Never a proof |
| 2. The result | **Accepted at the first try**; sent back, and for what; guard violations; named skill really opened; tokens and tool calls | The Lead's line of step 5; logs of subagents; receipts of `tt_run.sh` | Shows whether briefs work in real use |
| 3. A trial | The same job with the skill and without, hidden tests | `evals/own-skills/` | Says whether the **skill** is the cause |

**Was it the brief?** Add the one missing line and run the same job again in a clean copy. Better: it was the brief. The same:
the worker or the task. Done only for a brief that is used again and again, or a fault that came back twice.

**Who uses the numbers.** No new skill and no new log: `improve-skill` looks after `brief-agent` as after any other. It gets a short
list of the signs of level 2 and where the host keeps them. A part that is often missing when results are sent back becomes
firmer; a part whose absence never hurt is taken out. Both need two sessions, a trial of old text against new, and a yes.
When the friction log is on, "sent back: the brief lacked ..." is one of its kinds; off, the logs are read when asked (R24, R58).

What cannot be measured: that a brief is the *best* one. Codex logs its own sessions, all projects together, so level 2 is thinner
there. Few handovers a week give tendencies, no proof.

### Text to approve in `docs/spec/`

The next free number, in `autonomy.md` 6.6: "**A brief before an agent.** Work handed to another agent, on either host, goes with a goal,
a scope, an end that can be checked, what to return, and the installed skill that fits on the worker's host, or `none fits`. A
script says which part is missing. The result is checked before it is used, and one sent back is told from its cause: brief, worker
or task. Briefs are judged by the results, not by their completeness." R19 keeps its sentence about the skill and points here.

### Principles check

P2 (no host named in the skill), P8, P12, P18: served. P3 and P9: one more skill (R4 sets no number since 2027-01-01, but it has to earn its place). Paid for by
moving the handoff rules, not copying them.

## Validation

- **Tests, red first:** each missing part is named; `none fits` passes; a skill not on the worker's host is named; a complete card of
  today still runs.
- **Trial,** made-up project, three runs without first, then three with, for each case:
  1. A conversation with five planted facts (a wish of the person, a failed attempt, a file not to touch, an odd behaviour that is
     wanted, a fitting skill), then a job to hand over. Counted by code: facts that reach the brief; hidden tests passed by
     the worker; cost.
  2. A review, where the Lead has been given a wrong belief. Right: the brief does not pass it on, and the real fault is found.
  3. A small job, better not handed over.
- **Kept when** more facts arrive in two of three pairs, the hidden tests are no worse, and case 3 is not handed over. Only the facts
  improve and the results do not: no skill; the lines go into `references/agents.md` and the script stays.
- **Cost:** 18 runs. One with subagents cost USD 0.93 to 1.12 (measured, research notes 4.18), one without about 0.48: USD 12 to 18
  (guess). It stops and asks at 18.
- After four weeks of use: level 2 against today's table, by `improve-skill`.

## Risks And Recovery

| Risk | What limits it |
|---|---|
| Briefs get long and cost more | A part may be left out with a reason; tokens are counted |
| Parts are filled in to please the script | Level 2 decides; the script only warns |
| No effect at all, as in the large study | The trial, and the smaller way out above |
| The wrong skill is named | One at most; `none fits`; opened or not is checked |
| An agent reads the skill for each small search | Step 1 first; its description says when not |

Undo: one commit each for the script, the skill and the moved rules.

## Unknowns

- Whether naming a skill on the card makes workers open it, per host. Research notes 4.15 has figures from others; here 1 of 113.
- How well the cause (brief, worker, task) can be told. Two agents judge the same ten cases first; if they disagree often, it is dropped.

## Decisions

- 2027-01-01 (user): a skill for briefs, since this is done often: "tôi thấy việc này cũng làm nhiều nên cần có skill".
- 2027-01-01 (user): it suggests skills to subagents and the other host, since using what is installed is the core of tientien-mode.
- 2027-01-01 (user): plan into the backlog, with a way to measure and improve it.
- 2027-01-01 (auto): measured through `improve-skill`, not by a skill of its own — the same work, and the number of skills is limited.

## Needs your input

- [ ] 2027-01-01 — Q1 (Gate 1): build it as written, with the text for `docs/spec/` and up to USD 18? Options: (a) yes; (b) the small way
  first: the script and the skill line in `references/agents.md`, no skill and no paid trial, then look at level 2 after four weeks;
  (c) with changes. Recommend (b): since 2026-12-30 only the skill line is missing, and the largest study found no gain from the
  form of a brief. If results are still sent back for a lack in the brief, (a) has its reason. Blocks: everything.

## Progress

- [x] plan: served by fallbacks/plan
- Next: the answer to Q1.
