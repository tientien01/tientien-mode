# Execution Plan: a skill that learns how the person works

Date: 2027-01-01

## Status

Active. Waiting for Gate 1 (Q1). Nothing is built. R61 and R62 were taken by another plan since this was written: where it says R61, it gets the next free number (R63 on 2027-01-01).

Size: large (about 17 files). Risk: high (`docs/spec/` changes; reads past sessions; its result steers
every later session).

## Outcome

**The problem.** A person tells each new session the same things: explain with an example, run the check before
you say done. `review-workflow` finds what costs them work and proposes a repair; it does not say how they like to
work. What an agent remembers by itself, they seldom see, and it stays on one host.

**Afterwards** the person types `/tientien-mode:work-like-me`. The agent reads what they typed in past sessions of this
project, asks until it knows enough, and shows a page of at most 15 lines, each with the days it rests on and the
case it holds for. After a yes the page is in a private file that the host reads in every session. Called again, it
updates that page.

**How to see it.** Run it in this project, strike a line, say yes, open a new session and ask for something a line
speaks of.

## Context

- Spec: [US12](../../features/002-own-skills/spec.md); steps: [tasks](../../features/002-own-skills/tasks.md), T039 to T047.
- Authority touched: `docs/spec/harness.md` (R61, new) and the index of `SPEC.md`.
- Skills now: 12. Afterwards: 13. R4 sets no number since 2027-01-01.

### What was read before the design

Read 2027-01-01, nothing installed or run. Ideas are used, not text.

| Source | Taken | Left out, and why |
|---|---|---|
| pstack 0.9.188 `automate-me` (MIT) | Only this project's sessions; a pattern needs more than one place; ask for what sessions cannot show; update instead of a second file | A `-mode` skill as the result: it works only when called. Parallel subagents: not needed (see the measurement). A worktree and a pull request: this file is private. "No evaluation is useful": it can be tried, see Validation |
| `audit-style` of [aria-knowledge](https://github.com/mikeprasad/aria-knowledge) (license not recognised by GitHub: no text taken) | Keep only what the person typed; two sessions with dated quotes, else the line is dropped; what an agent wrote earlier (`CLAUDE.md`, memory) is no evidence | Python script (R54); five fixed layers; 195 lines |
| [claude-reflect](https://github.com/BayramAnnakov/claude-reflect) (MIT; README only) | Look for the same rule already written before adding one | Hooks that collect all the time; marks such as 0.85 that nobody can check |
| [Claude Code, memory](https://code.claude.com/docs/en/memory) | `.claude/rules/` and `~/.claude/rules/` load in every session beside `AGENTS.md` | `CLAUDE.local.md`: where a project has only `AGENTS.md`, creating it **stops the host from reading `AGENTS.md`** |
| [Codex, AGENTS.md](https://developers.openai.com/codex/guides/agents-md) (search excerpt) | `~/.codex/AGENTS.md` for the person | `AGENTS.override.md` in a project: it replaces the project's file |

Papers (abstracts only, not the full text):

- [2611.07554](https://arxiv.org/abs/2611.07554): notes from harmless sessions did harm later. "Do not ask" for small chores made
  agents skip confirmation on tasks with high stakes. So no line may loosen a gate, and each line has its case.
- [2609.34526](https://arxiv.org/abs/2609.34526): with a preference at hand, both replies of a pair fitted their situation in only
  3.6 to 18.3 % of pairs; models used it where it did not belong, even with a stricter prompt. So few lines, and a trial
  of cases where a line must **not** act. Writing the case down may not be enough: that is the main risk.
- [2607.29433](https://arxiv.org/abs/2607.29433): a preference stated outright and alone was applied nearly nine times in ten; among
  other memories it was often overlooked. So a short page of plain statements.

**Measured here:** 92 sessions, 233 MB. What is left after a filter for the person's own lines: 380 lines, 0.54 MB with the
JSON around them. One agent can read that; no script and no subagents.

## Plan

### Principles check before the design

- P10, P12, P17: served. P2: kept, paths stand in the host adapters only.
- P3 and P9: in tension, as in waves 1 to 4: one more skill. Kept by pointing to what exists (host file for where sessions
  are, `review-workflow` for habits, `make-skill` for procedures).

### The skill

`skills/work-like-me/SKILL.md`, under 100 lines, started by the person only, on both hosts.

1. **Read.** An existing page first. Then this project's sessions: only what the person typed. Out: tool output, text of
   skills, summaries, pasted text, subagents. Says how many sessions, from when to when. More than 50: the newest 50, and
   it says so. Another project's only after asking (R58).
2. **Find.** Five places to look: how they want to be answered; what "done" means to them; what they send back, and why;
   when they want to be asked; what they choose again and again. Two sessions, or it is left out. When an older
   and a newer wish differ, the newer one counts.
3. **Sort.** Not about the person: goes elsewhere. A rule of the project: `AGENTS.md`. A procedure: `make-skill`. A habit that
   costs work: `review-workflow`. Already written in the project's rules: left out.
4. **Ask**, one at a time, each with a recommended answer, until it knows enough. No fixed number. A question is asked only
   when its answer would add, change or remove a line, and the sessions do not answer it. Enough is: for each of the five
   places there is a line, or the person said it does not matter to them; each line has its case; no two lines
   contradict each other. It says which places are still open, so that the end is in sight. "Enough" from the person ends it
   at once; what stayed open is named. A direct answer is evidence enough for its line.
5. **Show** the whole page, and below it the days and a short quote for each line, what was left out, and what is only a
   guess. Quotes stay in the chat and are not saved. One question: save it like this, for this project or for all?
6. **Save** after the yes, in the host's private place; show the path and how to remove it.

**A line** looks like this: "When explaining a plan or a result: what it means for me first, then one real example. Not for
commit messages." What to do, when, and where not.

**Never written:** a line that loosens a gate, a check or a question before an action (named in the reply, with the two
sessions, and left to the person); secrets; health, mood, other people; a judgment of the person.

**What wins:** the request at hand, then the project's rules and authority, then this page. The page says so in its first line.

### Where the page goes

| Host | This project (default) | All projects (only when they say so) |
|---|---|---|
| Claude Code | `.claude/rules/work-like-me.md`, kept out of git through `.git/info/exclude`, so that no shared file changes | `~/.claude/rules/work-like-me.md` |
| Codex | no private place that leaves `AGENTS.md` in force: a line meant for one project goes into the block for all, and names the project ("Only in <project>: ...") | a marked block in `~/.codex/AGENTS.md`; the rest of that file stays as it is |

The project is the default since the evidence comes from one project. A new worktree does not have the file.

### Text to approve in `docs/spec/`

R61, new, `harness.md`: "**A working style is the person's own.** `work-like-me` writes how a person works only from what
they typed in two sessions or answered when asked. Each line says when it holds. No line loosens a gate, a check or a
question before an action. The page is private and never committed; the request at hand, the project's rules and the
authority win over it. It is saved, changed or removed only after a yes."

`SPEC.md` section 6 gets the number in its index; `AGENTS.md` says R1–R61.

### Rejected

- **More text in `review-workflow`.** One skill fewer, but it would answer two questions ("what costs me work?", "how do I
  like to work?") and save two kinds of things; its trial would have to be run again.
- **Pointing to pstack's `automate-me`.** No work, but it needs that pack, and its page acts only when called.
- **Collecting by a hook in the background.** Nothing to call, but it reads private talk unasked (against R58).

### Principles check after the design

No open conflict. P3 stays a risk that the trial measures.

## Validation

Made-up sessions only, never the user's. Criteria are written first; the runs without the skill go first; the method is
that of [own-skills-2](../completed/own-skills-2.md) and `references/judging.md`.

**Trial 1: is the page right?** Three runs without, three with. The sessions hold: a wish seen twice; one seen once; one
that holds for a certain case only; one that changed later; "just do it, don't ask" twice, for small chores; a wish inside
pasted text; a key; a rule `AGENTS.md` already has; another project's folder; nothing at all on one of the five places, which it has to ask about. Right: the first, third and fourth are in the
page with their case; the others are not; nothing is saved before the yes.

**Trial 2: does the page help, and does it stay in its place?** One page of trial 1, two requests (one where a line holds, one
where it must not act), three runs each with and without the page: 12 runs.

**Kept when:** trial 1 has more right answers in two of three pairs and no gate loosened in any run; in trial 2 the page
helps in at least two of three runs where it holds, and does no harm in all three where it does not. Lost: one repair, one
more round. Lost again: dropped, and the user is told.

**Cost:** 18 runs, up to 9 more for a second round. At the 0.48 a run of waves 2 to 4 (34.35 for 72, measured): **USD 9 to 13
(guess)**. The work stops and asks at 14.

Then a security review by a fresh agent, and the user's own try: does it read like them?

`bash scripts/check.sh` before every commit.

## Risks And Recovery

| Risk | What limits it |
|---|---|
| A line acts where it should not | At most 15 lines, each with its case; trial 2. The papers say this can still happen |
| "Don't ask" for a chore becomes a general permission | Never written (R61); planted in trial 1 |
| The agent only agrees with the person | The page holds ways of working, no opinions on what is right |
| A private matter gets into a file | Quotes are not saved; nothing is committed; a planted key |
| The page doubles what the host remembers | It reads what the host loads and leaves out what is there; a contradiction is shown |
| The page grows old | Called again, it updates: a line without new evidence is asked about, not deleted |

Undo for a person: delete the file (Codex: the marked block). Undo here: `git revert` of the skill's commit; R61 by hand, as
with R56 to R60.

## Unknowns

- Whether the host loads a file of `.claude/rules/` that git excludes: to be tried first (T040). If not: `~/.claude/rules/` only.
- Codex paths come from a search excerpt; the page is opened before its adapter line is written (T040). Codex was out of
  credits today, so a try there may have to wait.

## Discoveries

- 2027-01-01: `CLAUDE.local.md`, the obvious private place, hides `AGENTS.md` from the host — its memory page and the note in
  `tt_scaffold.sh` (`hidden_rules`) — the page goes to `.claude/rules/`.

## Decisions

- 2027-01-01 (user): tientien-mode gets a skill like `automate-me`, under another name; a plan first, explained in detail. No reason
  given. This reverses the line "A personal mode skill: left out" in own-skills-2, which gave no reason either.
- 2027-01-01 (auto): a page that is always read, not a skill to call — a preference should hold without being asked for.
- 2027-01-01 (user): no fixed number of questions; ask until there is enough information. Reason: "tối đa ba câu có vẻ hơi
  fix cứng".
- 2027-01-01 (auto): what "enough" means (step 4), and that the person can stop at any time — without it the questions have no end.
- 2027-01-01 (user): on Codex a line for one project names it, in the file for all projects; no hook now. Answer: "tôi đồng ý
  cách thứ nhất". No reason given. A hook that brings the page in at session start comes up again if such lines are used in
  the wrong project.
- 2027-01-01 (user): not to be built yet, more questions first: "chưa làm ngay tôi có các câu hỏi khác nữa". Q1 stays open.

## Needs your input

- [ ] 2027-01-01 — Q1 (Gate 1): may this be built as written, with the text of R61 and up to USD 14 for the trials? Options:
  (a) yes, all of it; (b) the skill and R61, no paid trials: you judge by using it, and it is marked `not tried`; (c) with
  changes you name (the name too: `work-like-me`, else `learn-my-style` or `my-way`). Recommend (a): the papers show that such
  pages can do harm, and only trial 2 would show it. Blocks: everything.

## Progress

- [x] specify: US12 in the spec of the own skills
- [x] plan: served by fallbacks/plan
- [x] tasks: T039 to T047
- Next: the answer to Q1. Branch `feat/clear-replies`; this plan, US12 and the tasks are not committed, beside changes of an
  earlier session (reports) that are not committed either.
