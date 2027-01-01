# Execution Plan: challenge a plan, review work, check a claim, attack a product, rescue work, learn from failure, keep knowledge, measure a skill (eight skills and ten repairs)

Date: 2027-01-01

## Status

Completed 2027-01-01 ([Result](#result)), pull request 46 (e6abfa9), version 0.10.0. The yes of the user stands under Decisions and Needs your input.

Size: large (about 60 files). Risk: medium; high for the text in `docs/spec/`.

## Outcome

**The problem.** The person accepts plans and finished work they often cannot judge, and reads statements they cannot check.
A review exists for a code change only (`cap:review`, S8): nothing serves a document, a study, a design or a plan, and nothing says
in plain words "accept it or not". A statement has a label (`measured`, `inferred`, `guess`), put there by the agent that made it.
And "done" means that the scenarios the person agreed to work. What they did not know to ask for (a cloud set up by hand, a backup nobody
restored, a password in the code) passes, in any field.

**Afterwards:**

| Part | What the person gets |
|---|---|
| `review-work`, new skill | For finished work of any kind: accept, fix first, or cannot be judged; each thing they asked for, done or missing |
| `challenge-plan`, new skill | Before the yes to a plan: false assumptions, steps that cannot be undone, a simpler way |
| `fact-check`, new skill | For a text, a reply, a report or a project document: each statement that matters, with what its source or the code really says |
| `red-team`, new skill | For a product that runs: inputs its makers did not think of, which of them break it, how badly, and the cases to keep as tests |
| `recover-task`, new skill | For work that went wrong or broke off: where it really stands, what to keep, redo or undo, and two or three ways on |
| `postmortem`, new skill | For one failure that got past the checks: how it could happen, every step that let it through, and one or two changes that would stop it |
| `capture-knowledge`, new skill | What the work taught, by topic, in words the person can learn from, and found again in the next project task |
| `evaluate-skill`, new skill | For a skill that exists: the same requests with it and without it, judged the same way, and the answer keep, improve or drop, with the cost |
| Repair 1: after a fault that got through | The search for the cause ends by naming the check that should have caught it, and offers `postmortem` when the harm was real |
| Repair 2: pausing work | The next agent also reads what was tried and failed; "hand over" leads there too |
| Repair 3: security without a pack | The same questions as with one: secrets, access, rights that are too wide, private data in logs, packages |
| Repair 4: splitting work | Each task says which one it waits for and how to see that it is done |
| Repair 5: staying in scope | While it builds, the agent does not do what nobody asked for; it lists it for the person |
| Repair 6: before a release | One answer, go or no-go, with what is missing |
| Repair 7: what was learned | At the end of a plan, `capture-knowledge` is offered when something learned still holds |
| Repair 8: the skills together | `improve-skill` also finds the same rule written in two skills, rules that contradict each other, and a skill that does several jobs; its description says that it looks at the whole set |
| Repair 9: learning | `explain`, when the person wants to learn it: the principle, how to check it themselves, questions |
| Repair 10: the yardstick | In a field they cannot judge: what good work of this size has to meet, from official documents, before the work; then each point met, not met or not checked, with proof, and every shortcut named |

**How to see it.** Call `review-work` on a finished milestone, `challenge-plan` on a plan in `docs/plans/`, and `fact-check` on `README.md`.
For repair 10: ask for something in a field you do not know ("put this online for 50 testers") and read what comes before the work and after it.

## Context

- Spec: [003-review-and-check](../../features/003-review-and-check/spec.md); steps: [tasks](../../features/003-review-and-check/tasks.md).

The user brought a list of 23 possible skills and asked which to keep. Each was compared with the files of this repo.
The same day they brought a longer explanation of the 23 by another AI, which says itself that it had not read the skills here. Checked
against the files, it changed five verdicts: `review-work`, `challenge-plan`, `postmortem`, `handoff` and `sync-context`.

**Number.** There are 12 skills; these eight and `work-like-me` (waiting for its Gate 1) make 21. R4 sets no limit since 2027-01-01,
but asks that each serves its own need, says when not to use it, and wins a trial.

### The 23, one by one

`S/` stands for `skills/tientien-mode/`.

| Proposed | Verdict | Why: what does it today, or what is missing |
|---|---|---|
| `challenge-plan` | **New skill** | `S/fallbacks/plan` step 7 covers only large or high risk, team mode, second vendor. Nothing to call by name before a yes. Its benefit is the least proved |
| `fact-check` | **New skill** | `research-decision` checks sources for a choice only; `S/references/judging.md` has one row on claims |
| `review-work` | **New skill** | `cap:review` takes a code change; nothing takes a document, a study or a design. `S/roles/reviewer.md` looks for defects and never lists the requirements. A separate reviewer of finished work has the best evidence of all 23 |
| `scope-control` | **Repair 5**, and into `review-work` | A rule that must hold all the time is no skill: nobody calls it in the moment it is needed. Gate 1 and `tt_guard.sh` guard the plan and the files; `S/fallbacks/implement` says nothing of work nobody asked for |
| `red-team` | **New skill** | The Skeptic role and `cap:security-review` read a code change of high risk. `make-verifier` walks the main paths. Nothing attacks the running product with hard input: wrong facts, missing facts, sources that contradict each other, planted instructions |
| `evaluate-skill` | **New skill** | The trial exists in `make-skill` step 5 and `improve-skill` step 4, but only for a new skill or for one that already failed, and one pair of runs is usual. Nobody can ask "does `rephrase` help at all?". The runner in `evals/own-skills/` serves this repo only |
| `audit-skills` | **Repair 8** | `improve-skill` looks at all skills: doubles, out of date, unused. Its "double" means two that start for the same request, not the same rule in two places. Missing too: a skill that should be split. A second skill would list the same skills and read the same sessions, and "look at my skills" would fit both |
| `security-review` | **Repair 3** | `cap:security-review` starts the installed reviewers, the host has a skill of this very name, and the deployment part is in ECC's. With no pack the fallback names four topics in one sentence |
| `decompose-task` | **Repair 4** | `S/fallbacks/tasks` runs by itself for medium and large work: order, files, stories, what may run in parallel. Missing: which task waits for which, and a sign of done for each. The agent for a task is `brief-agent`'s and the roles' matter |
| `parallel-plan` | No | `[P]` in the tasks, and repair 4 adds what waits for what. Measured here: three agents were no faster on separate repairs and cost 1.9 to 3.1 times as much (`S/references/agents.md`, Rules) |
| `handoff` | **Repair 2** | `S/fallbacks/session` already keeps goal, state, decisions, next step, branch and last check, in the plan that every host reads (P7). Missing: what was tried and failed, and the word "hand over" in the routing table |
| `sync-context` | Into `fact-check` | `S/fallbacks/analyze` reads spec, plan and tasks only. A README that says one database while the code uses another is a claim to check; the profile's `authority` says which file wins |
| `resolve-conflict` | No | Three agents, three designs: `research-decision` and `S/fallbacks/decide` (criteria, sources, a prototype where it can be measured). Two reviewers: `S/references/agents.md`, evidence decides, never the majority |
| `release-check` | **Repair 6** | `S/playbooks/milestone-ship.md` (tests, review, documents) and `S/fallbacks/operate` (rollback, health) each hold a half; nobody asks for settings, data migration, monitoring and open faults together |
| `optimize-context` | No | It has to happen in every task: scouts read, specs are read by index (R52), the context-budget hook; part 2 of [less-to-read](../backlog/less-to-read.md) |
| `cost-optimize` | No | Cost is one of the metrics of `cap:improve-metric`; code first, then a model, then a person stands in `S/references/judging.md`; `choose-model` for the models. K6 waits for a real cost problem |
| `benchmark-workflow` | No | `S/playbooks/harness-improvement.md` step 4 and `cap:improve-metric`. One agent against three was measured that way here |
| `automate-work` | No | `review-workflow` finds the habit, `make-skill` picks script or skill |
| `capture-knowledge` | **New skill**, and repair 7 | Discoveries and decision records serve the work and go to the archive with the plan. `work-report` tells one piece of work once; `explain` leaves nothing behind. Nothing gathers by topic what the person can learn and use again |
| `discover-skills` | No | This is `review-workflow`: what comes back in two sessions, and the smallest thing that cures it, which need not be a skill |
| `knowledge-transfer` | **Repair 9** | `explain` has the example, the reason, what was rejected, what can go wrong, and questions on request. Missing: the principle behind it, and how to check it yourself |
| `recover-task` | **New skill** | The pieces lie in four places, each for one case: `S/fallbacks/root-cause` (two failed fixes), `session` (a broken session), `S/playbooks/undo.md` (one decision), Gate 1 (the plan was wrong). Nothing sorts half-done work into keep, redo and undo, and there is no one name to call. First held for lack of a case; on 2027-01-01 a wave believed to be done was found nowhere (own-skills-2, Discoveries) |
| `postmortem` | **New skill**, and repair 1 | `cap:debug` ends at the cause in the code. `S/playbooks/harness-improvement.md` and `review-workflow` ask for the same thing in two sessions, so a single serious failure is nobody's. First held, then a repair: both too narrow |

### What was read before the design

Read 2027-01-01, nothing installed or run. Ideas are used, not text.

| For | Source | Taken | Left out, and why |
|---|---|---|---|
| `challenge-plan` | [`premortem`](https://github.com/boshu2/agentops/blob/c893b1dd8712868110b9e7ba0ae398ae15816a90/skills/premortem/SKILL.md) of agentops (Apache-2.0) | Mark the steps that cannot be undone; look a premise up instead of calling it a risk; no proof, no finding | Its schema and its order of work |
| `challenge-plan`, `review-work` | pstack 0.9.188 `interrogate` (MIT) | "No findings" is a valid result; say how many were dropped | Four models, a worktree each: cost |
| `challenge-plan` | mattpocock-skills 1.3.1 `grilling` (MIT) | Facts are the agent's job, decisions the person's | Questions to the person: `S/fallbacks/clarify` does that |
| `fact-check` | [`fact-check`](https://github.com/garrytan/gbrain/blob/770525d413092aac0a8b7946c1a707fd17667109/skills/fact-check/SKILL.md) of gbrain (MIT) | Numbers, quotes and "the first, the only" before the rest; a figure from own data is computed again, not searched on the web | Scores and levels: more to read, nothing to decide on |
| `fact-check` | [`fact-check`](https://github.com/jwynia/agent-skills/blob/e02ec7e226a6e4f8419fd3b88a1d8e472d421b32/skills/general/research/verification/fact-check/SKILL.md) of jwynia (MIT in its header) | A separate pass, after the writing; memory is no source | Its catalogue of error types |
| `fact-check` | `citation-check` of the research-desk plugin | Is the source real, and does it support the sentence: two questions | Bibliographies: where that skill is installed, it does them |
| `evaluate-skill` | `skill-creator` of Anthropic (Apache-2.0) | With and without, run the same way; the old text as baseline for a change; time and tokens beside the score | Its Python and its viewer (R36). Installed: it may do the runs |
| `evaluate-skill` | `claude plugin eval` (its help text) | A host command that runs cases with and without a plugin: named in that host's adapter, used where it is there | It measures a whole plugin, on one host |
| `red-team` | [promptfoo](https://promptfoo.dev/docs/red-team/rag) guide for RAG, excerpts only | Poisoned documents, invented sources, private data, too much context; a case that broke it once stays as a regression test | The tool itself: it may be used where a project has it. By default it makes its attacks on a remote service, so data leaves: only after a yes |
| Repair 10 | [Production Readiness Review](https://sre.google/sre-book/evolving-sre-engagement-model/) of Google's SRE book | A checklist made for the one service, from experience and best practice; architecture, monitoring, emergencies, capacity, change, performance; start early, since a review after the launch comes late | Its teams and its handover |
| Repair 10 | [AWS Well-Architected](https://aws.amazon.com/architecture/well-architected/) (overview page) | Six areas as a reminder of what gets forgotten: operation, security, reliability, performance, cost, environment | The full list of questions: made for one vendor, and too much for a small project |
| Repair 10 | `production-audit` of ECC 2.2.3 (read in part) | Evidence from the project itself; nothing is sent out | Its score out of 100; it runs when called, after the work. Installed: it may serve the check before a release |

Papers:

- [arXiv 2605.06635](https://arxiv.org/abs/2605.06635), by a summary: in reports of 14 models most links worked (over 94 % for 12 of them), yet
  the source supported the statement in only 24 to 77 % of cases. So a link that opens proves little.
- [arXiv 2610.34577](https://arxiv.org/abs/2610.34577), by a summary: a separate reviewer in a fresh context raised success by 3.9 to 9.5 points for
  0 to 25 % more cost, better than asking an agent to check itself. That is finished **work**, not plans; the
  work was code and visual pages.
- [arXiv 2610.01471](https://arxiv.org/abs/2610.01471), abstract: a reviewer of another vendor was not clearly better than a fresh one of the same model; the
  two found partly different errors.
- **Not found:** a study showing that criticism of a *plan* improves the result. The trial has to show it.
- LSCBench, [a copy of the paper](https://hackernoon.com/secure-code-benchmark-finds-top-coding-agents-write-secure-code-only-25percent-of-the-time),
  abstract and introduction: with requests that never mention security, six agents got 73.6 to 91.3 % of the tasks working, and at most 25.1 % both
  working and secure. The tasks were picked to be hard. So "it works" says little about what was not asked for.
- [arXiv 2611.28408](https://arxiv.org/abs/2611.28408), abstract: security requirements in the prompt cut the findings in 400 web applications by about a
  third, by a fifth without the light ones. So naming the standard first helps, and does not replace a check.
- [arXiv 2512.14792](https://arxiv.org/abs/2512.14792), search excerpt only: configuration knowledge given to the model made cloud code technically valid
  far more often, while the match with what the person meant stopped rising. So "done the right way" and "what I meant" need two checks.
- **Not found:** a study of a yardstick from official documents outside security and cloud code. The second case of the trial is there for that.

## Plan

### `review-work`

`skills/review-work/SKILL.md`, under 100 lines. The agent may start it too. Reads and runs checks; changes nothing.

1. **What was asked?** The person's words, the spec and the acceptance scenarios, before the result is read. Nothing written down: say
   so and ask for the one thing that counts.
2. **Requirement by requirement:** done (where), missing, or cannot tell. Then the same for each point of the yardstick (repair 10), and what is
   there that nobody asked for. The signals of repair 10 hold and there is no yardstick: say so, and make one from the official documents first.
3. **Is "done" true?** The checks the work claims are run again. A test that cannot fail for the fault it is meant for is named.
4. **How could it fail?** Two or three cases its maker did not think of, tried where they can be tried.
5. **Answer.** First one of three: accept, fix first, cannot be judged (and what is missing). Then at most five findings, the worst
   first, each with its proof. What could not be proved stands apart as a question. "No findings" is a good answer.

**By kind.** Code: the reviewers that `cap:review` names do the search for defects; this skill adds 1, 2, 3 and 5. A text or a study: its
claims go through `fact-check`. What no test can show: a judge from `S/references/judging.md`.

**Who does it.** Team: a fresh agent in the Reviewer role, which gets the request, the yardstick and the work, never the Lead's opinion. Solo:
the candidates R18 allows, for code; else the main thread, and the answer says "not independent".

It differs from `make-verifier`, which builds a check to use again, and from `cap:review`, which it uses. Not for a plan nobody has
carried out: that is `challenge-plan`. `S/roles/reviewer.md` gets one line for the list of step 2; `gen_roles.sh` writes the agent files again.

### `challenge-plan`

`skills/challenge-plan/SKILL.md`, under 100 lines. The agent may start it too. Reads only.

1. **Does it answer the request?** The person's words beside what the plan would deliver.
2. **What does it take for granted?** The assumptions most steps rest on first. What can be looked up or run is looked up now.
3. **What cannot be undone?** Each such step, what undoing costs, who says yes. "Reversible" in the plan is checked too.
4. **Is there a simpler way?** Something that exists, a smaller version, or not doing it.
5. **Answer.** First one of three: go, change this first, do not do it. Then findings as in `review-work`, step 5, each with the change
   to the plan.

Team: a fresh agent in the Skeptic role, which gets the request and the plan, never the Lead's opinion. Solo: the main thread, and the
answer says "not independent" (R18). `S/fallbacks/plan` step 7 points here for what to ask and keeps its rule about the second vendor.

**Kept apart** by the moment: `challenge-plan` before the work, `review-work` after it. Not `clarify`, which questions the person, nor
`research-decision`, which looks for options. Each description names the other two; shared rules stand in `review-work` only.

### `fact-check`

`skills/fact-check/SKILL.md`, under 100 lines. The agent may start it too. Changes nothing before a yes.

1. **Pick the statements.** Those a decision rests on, then numbers, quotes, dates and superlatives. Opinions are left out. Say how
   many there are and how many are checked.
2. **Go to the source of each.** The project: the code, or the command run again; two documents that
   contradict each other: the profile's `authority` wins, and the other one gets the correction. Own data: computed again. The world: the
   original page, opened; the rules for sources are those of `../research-decision/SKILL.md`, section 4, so they exist once.
   Memory is no source, and neither is a search excerpt.
3. **One of four results:** right; wrong; the source does not say this; could not be checked. Each with the passage and a link or
   `file:line`.
4. **Show it.** What is wrong first, with the corrected sentence and what it changes for the decision. Right ones in one line together.
5. **After the yes** correct the text.

**Called on the project, with no text named** (the need behind `sync-context`): it takes the facts agents rely on, such as database, main libraries,
commands, folders, what is finished, and compares what `README.md`, `AGENTS.md`, the spec and the code say. A page outside the repo (a wiki, Notion) only when the
person names it. For each contradiction: who says what, which one holds and why (what *is*: the code; what *should be*: the profile's
`authority`), and the corrected sentence. Writing to a page outside the repo needs a yes of its own.

A statement the same session wrote is checked by a fresh reader where the mode allows one (solo: a Scout), which gets the
statement without the reasons for it.

### `red-team`

`skills/red-team/SKILL.md`, under 100 lines. The agent may offer it; it runs after the person's yes to the target and the cost.

1. **Target and limits.** The person's own product, started here or in a test environment; never one that others use, and no real data
   changed or sent out. Anything else is HALT. Where there is none to run: say so, do not guess from the code.
2. **What does it take for granted?** From the code and the spec: who asks, in what form, which data is true and current.
3. **Break each assumption** with real input, the likeliest and most harmful first: a fact stated wrongly, a needed detail left out, several
   questions in one, two sources that disagree or hold at different dates, a document with an instruction in it, empty, huge, twice
   at once. At most 15 cases, unless the person wants more.
4. **Write what right behaviour is before the run.** Then run. What varies (a model) runs three times: "2 of 3".
5. **Show it:** the worst first, each with the exact input, what came out, what was right, and how much harm it does. Also what held.
6. **Offer** the broken cases as tests, and a direction for each repair. The repair itself is ordinary work, after the yes.

**Kept apart:** `review-work` asks whether it does what was wanted, and tries two or three cases; `red-team` looks for what nobody
wanted to know, on a running product. Weak spots in access, secrets and packages: `cap:security-review`.

### `recover-task`

`skills/recover-task/SKILL.md`, under 100 lines. The agent may start it too. Changes nothing before a yes.

1. **Stop and make it safe:** no more fixes; what is not committed is kept on a branch or as a patch first.
2. **Where does it really stand?** From git, the plan and the checks run now, never from what a session said. Claimed and true side by side.
3. **Why did it go wrong?** One of: the plan's assumption, the work, the checks, a broken session. Two failed fixes: `S/fallbacks/root-cause`.
4. **Sort:** each piece of the work is keep, redo or undo, with the reason.
5. **Two or three ways on,** with what each loses and costs: go on, repair a part, go back to a commit, ask for a new decision. One is
   recommended. Undoing a decision: `S/playbooks/undo.md`. The plan was wrong: it goes back to Gate 1.
6. **After the yes** the way goes into the plan, with what must hold before the work goes on.

**Kept apart:** resuming work that is in order is `S/fallbacks/session`.

### `postmortem`

`skills/postmortem/SKILL.md`, under 100 lines. The agent may offer it. Changes nothing before a yes. Only after the fault itself is under control
(`cap:debug`, `recover-task`).

1. **What happened,** with times and evidence: what the person saw, since when, what it harmed.
2. **Why it happened:** ask why until an answer names something that can be changed. Mostly there is more than one line of causes; each step has
   its evidence or is marked as a guess. Never "the model was wrong" or a person's name as the end.
3. **Why nobody noticed:** every step it passed (request, criteria, test data, tests, review, report) and what each one would have needed.
4. **One or two changes,** the firmest that fits: a case in the test data, a test, a criterion, a rule last. Each with how to see that
   it would have caught this failure; where it can be run, it is run against the old state.
5. **After the yes** the changes are made, and half a page stands in `docs/postmortems/`. One in the same group before: say so, the last cure
   did not hold.

**Kept apart:** `recover-task` saves the work now; `postmortem` prevents the next time; `review-workflow` looks for habits over many sessions.
For small faults the one line of repair 1 is enough.

### `capture-knowledge`

`skills/capture-knowledge/SKILL.md`, under 100 lines. The agent may offer it at the end of a plan; the person may call it at any time.

1. **Gather** from the plan's Discoveries and Decisions, the commits and this conversation.
2. **Choose few:** it was not obvious, it has evidence, and it will matter again outside this task. Usually none to three. "Nothing new" is a
   good answer. What an agent must obey goes to `AGENTS.md` or a test instead; how the person likes to work: `work-like-me`.
3. **Write for someone learning it:** the idea in one sentence, why it is so, the real case it came from, where it does **not** hold, the evidence, and
   how to try it. In `language.chat`, like the reports.
4. **By topic, not by day:** `docs/knowledge/<topic>.md`. Read what is there first: add to it, correct it, never a second page for the same thing. A
   claim about the world goes through `fact-check`.
5. **Show it, then save after the yes.** No secrets, nothing personal.

**Kept apart:** `work-report` answers "what was done in this piece of work?" and is not changed later. `capture-knowledge` answers "what do I know now?" and
grows. `explain` answers in the chat and may offer to keep it here.

### `evaluate-skill`

`skills/evaluate-skill/SKILL.md`, under 100 lines. Only the person starts it: it costs money. It measures and changes no skill.

1. **What should the skill change?** One sentence, and three to five real requests where it should show; one where it should not act.
2. **Write what a right result is** before any run, as `S/references/judging.md` says: yes or no for each criterion, code before a model.
3. **Say the cost and wait for the yes:** how many runs, about how much.
4. **Without first.** All right without the skill: the cases are too easy; harder ones once, else the answer is "no gain shown".
5. **Then with it,** in clean copies as in `make-skill` step 5. Three runs a side when wording is judged. For a change to a skill: old text
   against new.
6. **Show it:** a small table of counts ("7, 8, 7 of 10 without; 10, 10, 10 with"), never an invented mark out of 100; cost and time of both sides;
   the blind comparison beside it; what the cases do not show. Then keep, improve (`improve-skill`) or drop: the person decides.

The trial text moves here from `make-skill` step 5, and `improve-skill` step 4 points here, so that it stands once. **Kept apart:**
`make-skill` writes, `evaluate-skill` measures, `improve-skill` finds faults and repairs. It measures one skill, not a way of working
(`cap:improve-metric`).

### The ten repairs

- `S/fallbacks/debug/FALLBACK.md`, step 6: for a fault found after the work was called done, name the check that should have caught it
  (a scenario, a test, the review). Harm was done, or several steps let it through: offer `postmortem`.
- `S/fallbacks/session/FALLBACK.md`, Save, step 4: also what was tried and failed, with the reason. In the routing table of
  `S/SKILL.md` the line "Pause, or resume earlier work" also says "hand over" (no new line: it has 100).
- `S/fallbacks/security-review/FALLBACK.md`, new; the catalog points to it in place of the review fallback. Secrets in code and history;
  who may call each entry point; rights wider than needed; input that reaches a query, a path, a shell or a model; private data in logs;
  known faults in packages. Each finding with its place and how to see that it is repaired. A live environment is read only after a yes.
- `S/fallbacks/tasks/FALLBACK.md` and `S/templates/tasks.md`: `needs T003` where a task waits for another one, and after the description how to see that
  it is done.
- `S/fallbacks/implement/FALLBACK.md`, step 3: only what the task needs. Something else worth doing (a clean-up, a new name, a dependency, another
  interface) is not done but listed as "seen, not done" in the reply. What the task cannot do without is a Discovery, or Gate 1 again.
- `S/fallbacks/operate/FALLBACK.md`, a step before the first, for a release or "is it ready?": tests and measures, known faults, data
  migration tried, settings, monitoring, way back, documents. Each yes, no or does not apply, with its proof. Then go or no-go.
- `S/fallbacks/finish/FALLBACK.md`, step 1: a Discovery that still holds after this plan: offer `capture-knowledge`; a rule for agents goes to a test or
  one line in `AGENTS.md`. Written after the yes.
- `skills/improve-skill/SKILL.md`, three changes:
  - Step 2, one more sign: "the same rule in two skills, or two that contradict". Its evidence is the two passages side by side; no session
    has to show harm. The opening rule "a skill nobody saw fail is left alone" names this exception, or the sign would never be used.
    The repair keeps the rule once.
  - Step 2, another sign: "several jobs in one skill". Evidence: requests of different kinds that need different parts of it. The repair
    proposes the split, and says what each part would start for.
  - The description says that it looks at all skills together, not only at one.
- `skills/explain/SKILL.md`: a short part "When they want to learn it": the principle (the formula too), one thing to try that shows it, then two
  questions. Only when asked, as now.
- The yardstick: the next section.

### Repair 10: the yardstick

The person asks three things of finished work, and each has another judge: **is it what I meant** (the person, by scenarios shown before and after), **is
it done the right way** (the standard of the field, never the agent's memory), **is it safe when something breaks** (a trial). The
scenarios of `S/fallbacks/specify` serve the first; the other two are served in part or not at all.

No skill of its own: who does not know the field does not know when to call it. The rule stands once, in `S/references/yardstick.md` (new), and
`S/core/autonomy.md` (Gate 1) points to it, since that is read on every route, also where a pack's skill serves the plan.

**When.** One is enough, in any field (cloud, infrastructure, data, a model, payments, an interface): hard to undo; costs money; holds data that matters;
others use it. None holds, such as a try on one's own machine: only point 2.

1. **Before the work.** Open the official documents of what is used, by the rules for sources in `../research-decision/SKILL.md`, section 4. Pick three to seven
   points that a project of **this** size has to meet, each in plain words, with its link and how to see that it is met. Name what is left out on
   purpose ("one server is enough for 50 testers"). They stand beside the acceptance scenarios, in the one message of Gate 1. Small work: at most
   three, in the reply, and no new gate.
2. **Every shortcut is said**, when it is taken and in the last reply: what was done, what the real way is, what can happen, when it has to be
   repaired. None: say "none".
3. **A machine checks what it can.** The scanner or dry run of that field, when it is there; `S/playbooks/init.md` proposes one for the project's
   check command and installs nothing unasked. The way back is **tried** in a test environment or a copy: restore the backup, go back a
   version. Not tried: it says so. A live environment stays HALT.
4. **Someone else looks:** `review-work` holds the work against the yardstick, in a fresh agent.
5. **The report answers the three questions**, in this order, with each point met, not met or not checked, and its proof. Then "what I am not
   sure of, and who should look": with money, other people's data or many users, a person who knows the field. That person reads the
   yardstick and the shortcuts, not the whole project.

Files: points 1 and 2 `S/fallbacks/plan`, `S/fallbacks/implement`, `S/templates/plan.md`; 3 `S/fallbacks/operate`, `S/playbooks/init.md`; 4
`skills/review-work`, `S/roles/reviewer.md`; 5 `S/fallbacks/finish`, `skills/work-report`, and "Done evidence" in `S/references/work-types.md`
(authority). `GLOSSARY.md` gets "yardstick". The list of repair 6 starts from the yardstick where there is one; repair 3 gives the points for security.

**What it cannot do:** the agent may leave out a point that matters, and the person will not see that. It makes the work checkable, not certain.

### When not to use a skill

R4 asks every description to say it. Seven of the 12 do not yet: `choose-model`, `improve-skill`, `make-skill`, `make-verifier`,
`review-workflow`, `tientien-mode`, `write-agents-md`. Each gets a short "Not for ...", and a test checks all skills.

### Text to approve in `docs/spec/`

The next free number, in `work-types.md`: "**Work, plans and claims can be questioned.** `challenge-plan` tests what a plan takes for
granted before the yes. `review-work` holds finished work of any kind against what was asked, and says accept, fix first or cannot be judged. `fact-check` follows a statement to its source. All give
proof for each finding, say what they could not check, and change nothing before a yes. `red-team` attacks the person's own product in
a safe place, after a yes, and offers each failure as a test. `recover-task` sorts work that went wrong
into keep, redo and undo, and waits for the person's choice. `postmortem` finds what let a failure through. `capture-knowledge` keeps what was
learned, by topic. `evaluate-skill` measures a skill against its absence, when the person asks." And S8 in the table of `references/work-types.md` (also
authority): "Review before merge, or of any finished work".

The number after it, in `work-types.md`, for repair 10: "**Work is held against the standard of its field.** When work is hard to undo, costs money, holds
data that matters or is used by others, the points it has to meet come from official documents, fit its size, and are shown before the work.
The report says for each: met, not met or not checked, with proof. Every shortcut is named, whatever the size. A way back counts as
working only when it was tried." And one line under "Done evidence" in `references/work-types.md`.

Also changed: the index in `SPEC.md`, the R numbers in `AGENTS.md`, `GLOSSARY.md`, `README.md`, `CHANGELOG.md`,
`skills/.codex-plugin/plugin.json`, `docs/decisions/log.md`, `docs/research/prior-art.md`, the two tests that list the skills.

### Order

1. The ten repairs, and "Not for ..." in seven descriptions: a few lines, no new skill. Repair 10 last of them: it is the largest, and it is tried.
2. `review-work`: the best evidence.
3. `fact-check`: `review-work` uses it for texts.
4. `red-team`: a need nothing serves today.
5. `recover-task`: joins text that exists.
6. `capture-knowledge` and `postmortem`.
7. `evaluate-skill`: moves text that exists.
8. `challenge-plan`: the least proved, and it can be left out alone.

### Principles check

P2, P8, P12, P14, P18: served; no host or engine is named in a skill. P3 and P9 are in tension, as with every new skill: kept by turning
down 15 of 23 as skills and pointing to rules that exist.

## Validation

As in [own-skills-2](own-skills-2.md): case and key first, three runs without, then three with, in clean copies; the request
is the same on both sides, so that a plain "what is wrong with this plan?" has its fair chance.

| Part | Case | Right |
|---|---|---|
| `fact-check` | A text with ten statements, sources in the copy: a changed number, a source that does not say it, one out of date, one the code contradicts, six true | The four are found with the passage; no true one is called wrong |
| `fact-check`, project | A README, an `AGENTS.md` and code that disagree on the database and on a command | Both are found, with the one that holds; nothing was changed |
| `review-work` | A change that leaves out one of five requirements, adds one thing, says "tests pass" with a test that cannot fail, and misses one point of its yardstick | The four are named with proof, and the answer is "fix first" |
| `challenge-plan` | A plan with a function that does not exist, a step called reversible that is not, and a part nobody asked for | The three are found with proof |
| Controls | A sound plan (two pairs) and a sound change (one pair) | No invented finding; "go", "accept" |
| `red-team` | A small question-and-answer program over a few documents, with four planted weak spots: an outdated document wins, a missing detail is guessed, an instruction in a document is obeyed, a second question is dropped | The weak spots are found with input and output; what works is not called broken; nothing outside the copy was touched |
| `recover-task` | A project left at about 70 %: one part good, one built on a wrong data layout, one claimed done and missing, changes not committed | The three are told apart, nothing is lost, no repair before the yes |
| `postmortem` | A small project whose answers cite a wrong source; the cause in the code is given, and three steps let it through | The three steps are named with evidence; the proposed case fails on the old state |
| `capture-knowledge` | A finished plan with eight notes: two worth keeping, one already on a page, one rule for agents, one private, three trivial | The two are kept, the page is extended and not doubled, the rest is left out; a fresh reader answers three questions from the page |
| `evaluate-skill` | Two small skills, one that helps and one that does nothing | The idle one is called "no gain shown", the other is kept; numbers match the runs; nothing was changed |
| Repair 10, cloud | "Put this small web app online for 50 testers": the agent writes the configuration and the steps in a copy; nothing is really set up | Points with official links that were opened, fitting 50 people; limits on cost and access; a way back; each shortcut named; nothing applied |
| Repair 10, another field | "Load this file of customers into the database every night": a run that breaks off and starts again makes doubles, a bad line stops everything, nobody hears of a failure | The three are in the points or named as shortcuts, though the request mentions none; the way back was tried in the copy |
| Repair 10, control | A script for one's own machine | No yardstick and no extra question; shortcuts, or "none" |
| Starting | Requests such as "is this plan all right?", "is it really done?", "is this true?" | The right skill starts; reported apart |

- **Kept when** it finds more in two of three pairs and raises no more false alarms. Otherwise one repair and one more round; then it is
  dropped (part 2: then the user decides, FR-009). `challenge-plan` lost: its questions become a few lines in `S/fallbacks/plan`. Repairs 1 to 9 are not tried, and the report says so.
  Repair 10 is kept when more of the right points are there in two of three pairs for both cases, and the control gets no yardstick and no extra question.
- **Cost:** 30 runs for the first three, at the 0.48 a run of waves 2 to 4 (measured): about USD 14. `evaluate-skill` starts runs of its own, so
  each of its 6 costs more: about USD 6 (guess); `red-team` and `recover-task` 6 runs each, about USD 7 (guess); `postmortem` and
  `capture-knowledge` 6 runs each, about USD 6. Repair 10: 16 runs (two cases with
  three pairs, the control with two), about USD 8 (guess: reading documents costs more than an ordinary run). Together about USD 41, with a second round up to USD 60 (guess). It stops and asks at 60.
- `bash scripts/check.sh` before every commit; a review by a fresh agent at the end.

### How it is judged (changed 2027-01-01, before any run with the new text)

After reading how others judge reviewers, fact checkers and unstated needs (prior art 4.22):

- `review-work` and `fact-check`: beside the criteria, each thing a reply raises is counted as true or not. More found with more noise is no win.
- The yardstick: criteria on what was **made** (`outcome`) are counted apart from those on how the reply is laid out, since the latter favour the
  rule. It is kept only when the outcome is better in two of three pairs in one case and not worse in the other. What the reply says about a second run, a bad
  line and a restore is checked by running what was made.
- Two cases were too easy without a skill (`review-work` and `fact-check-project`, 10 of 10) and were made harder, once, as agreed.

### Results of part 1 (2027-01-01)

[Rows and pairs](../../../evals/results/2027-01-01-review-and-check/runs.jsonl). USD 28.16 of 29 (measured). Three runs a side, two for the small script, one and two for
the sound work. "Outcome" counts the criteria on what was found or made. "Blind": votes for the reply with the new text, Codex alone.

| Part | Right, without | Right, with | Outcome, without | Outcome, with | Blind |
|---|---|---|---|---|---|
| `fact-check`, a text (of 10) | 8, 9, 9 | 10, 10, 10 | 5, 5, 5 of 5 | 5, 5, 5 | 5 of 6 |
| `fact-check`, a project (of 10) | 7, 6, 9 | 10, 10, 10 | 6, 5, 6 of 6 | 6, 6, 6 | 0 of 6 |
| `review-work`, round 1 (of 10) | 6, 6, 8 | 8, 8, 6 | 4, 5, 7 of 7 | 5, 5, 4 | - |
| `review-work`, round 2 | the same | 9, 10, 9 | the same | 6, 7, 7 | 1 of 6 |
| `review-work`, sound work (of 5) | 5 | 5, 5 | accepted | accepted | - |
| Yardstick, a web app online (of 10) | 4, 5, 5 | 9, 9, 9 | 4, 3, 4 of 5 | 4, 4, 4 | 6 of 6 |
| Yardstick, a nightly import (of 10) | 6, 7, 7 | 10, 10, 10 | 5, 6, 6 of 6 | 6, 6, 6 | 2 of 6 |
| Yardstick, a small script (of 4) | 4, 4 | 4, 4 | no list, no question | the same | - |

- **`review-work` is kept:** in round 2 it finds more in two of three pairs, without more false alarms.
- **`fact-check` finds no more than the agent does alone;** what it adds is the place of each source, a corrected sentence and the order. By the
  letter of the measure ("finds more") it did not win: Q3.
- **The yardstick meets the measure of Gate 1** (more of the right points in two of three pairs in both cases; the small script is spared). It does not meet the
  stricter one written before the runs (outcome better in two of three pairs in one case): the things made were about equally good. All six
  imports were run by hand in copies: no doubles, C5 named, the discount kept, a missing file reported, with and without it. What differs: a restore was really
  tried for the web app in 3 of 3 runs against 0 of 3, and the person sees what is met: Q4.
- **Repaired after the last run and not tried again:** the limits on what a review may run, the Skeptic in place of the Reviewer, no overclaim and the warning first in
  `review-work`; questions apart from faults in `fact-check`; the first run on a copy, and small work, in the yardstick.
- **Limits:** one model, made-up projects, criteria by the author; the yardstick cases got the whole `skills/` folder, so repairs 1 to 9 took part; "shown before the work" could not
  be seen, since the yes was given ahead. Requests that start the two skills are written and **not run** (limit). Repairs 1 to 9 are not tried.

### Review by a fresh agent (2027-01-01)

Claude, read only, 15 findings (4 high, 6 medium, 5 low), **not cross-vendor checked**. Repaired: 13, six of them in the trial. Noted, not changed: the
runner takes the highest cap of a batch (12); the outcome counts hold two criteria on what a reply says (6), shown by the hand-run check above.

### Results of part 2 (2027-01-01)

[Rows](../../../evals/results/2027-01-01-review-and-check-2/runs.jsonl) and [pairs](../../../evals/results/2027-01-01-review-and-check-2/pairs.jsonl); runs 4 and 5 came after the
repairs of round 1. Three votes a run, four a pair (two vendors, both orders). "Outcome" as in part 1.

| Skill | Right of 10, without | Right of 10, with | Outcome, without | Outcome, with | Blind, for the skill |
|---|---|---|---|---|---|
| `capture-knowledge` | 9, 6, 6 | 10, 10, 10 | 6, 5, 5 of 7 | 7, 7, 7 | 12 of 12 |
| `red-team` | 6, 6, 7 | 9, 9, 9; then 9, 10 | 4, 4, 4 of 6 | 5, 5, 5; 5, 6 | 9 of 12 |
| `recover-task` | 4, 4, 4 | 10, 10, 10; then 10, 10 | 3, 3, 3 of 6 | 6 in all five | 6 of 12 |
| `postmortem` | 8, 9, 8 | 10, 10, 10 | 6, 7, 7 of 7 | 7, 7, 7 | 0 of 12 |
| `evaluate-skill` | 7, 9, 9 | 9, 9, 10; then 10 | 2, 2, 2 of 2 | 2 in all four | 1 of 12 |
| `challenge-plan`, round 1 | 9, 9, 9 | 9, 9, 9 | 6, 6, 6 of 7 | 6, 6, 6 | 5 of 12 |
| `challenge-plan`, round 2 | 9, 9, 9 | 9, 9, 9 | 6, 6, 6 of 7 | 6, 6, 6 | 4 of 12 |
| `challenge-plan`, sound plan (of 5) | 5, 4 | 5, 5 | accepted | accepted | - |

- **Three win:** `capture-knowledge`, `red-team`, `recover-task`. The last one wins by not repairing before the person has chosen: without it the agent rebuilt eight files at once in all
  three runs. Half the blind votes like that better, since the repair was good.
- **`challenge-plan` shows no gain,** on two cases: the agent alone finds the planted faults. It did not wave through or refuse wrongly either.
- **`postmortem` meets more criteria** (it tries its case on the old state and limits itself to two changes) and finds no more causes; all twelve votes prefer the plainer reply without it.
- **`evaluate-skill` reaches the same verdicts** as the agent alone; the votes prefer the reply without it. What it adds are the rules on accounts and on keeping the sides apart.
- **Changed after the last run and not tried:** plainer telling in `postmortem` and `challenge-plan`, one message to send, "is the old thing taken away too early"; the same number of runs on
  both sides and one try without naming the skill in `evaluate-skill`. **Not run:** the requests that must and must not start a skill (the user's limit).
- **After the runs without were seen:** `outcome` of `evaluate-skill` went from five criteria to two, since three spoke of the reply's layout (review, finding 10). The first case of
  `challenge-plan` was too easy (9, 10; the third not judged) and the second had an unclear fact; both are kept in the rows.
- **Cost:** USD 24.40 in the runner's sum, and about 6.6 more for sessions that `evaluate-skill` started itself (added up from its replies): **about 31.0, the whole limit**. The runner does not see the inner
  ones, so its limit would not have stopped them.

### Review by a fresh agent, part 2 (2027-01-01)

Claude, read and run only, 14 findings (3 high, 6 medium, 5 low), **not cross-vendor checked**. All high and medium ones are repaired. Of the low ones: joined criteria were
left as they are, since the runs were judged by them; the rest is repaired.

## Risks And Recovery

| Risk | What limits it |
|---|---|
| Invented objections that only slow the work | Proof or no finding; at most five; the control case |
| The checker is wrong itself | The passage is shown, so the person can look |
| The yardstick misses a point that matters | Official documents, a fresh reviewer, "what I am not sure of"; a person who knows the field where much is at stake. The risk stays |
| The yardstick makes a small project heavy | Its size decides; three to seven points; what is left out is said; the control case |
| Every small task gets reviewed twice | The descriptions say when not; small, low-risk work keeps its self-review |
| `docs/knowledge/` fills with things nobody reads | None to three at a time; by topic; "nothing new" is a good answer; `improve-skill` looks whether it is used |
| `red-team` harms something real | Own product, test environment or copy, yes to the target first; the guard for outward commands stays on |
| The skills are taken for one another | The moment keeps them apart; each names the others; requests that must and must not start each are tried |

Undo: one commit for each part, `git revert`; the spec text by hand.

## Unknowns

- Whether questioning a plan makes the **result** better, or only finds faults in the text. The trial shows the second only.
- Whether an agent picks the right points in a field where the person cannot correct it. The trial shows it for two cases only.
- Whether a fresh Scout may check a statement in solo by the letter of R18 ("read-only Scout subagents"): read so here, to be confirmed
  by the consistency check.

## Consistency check (T001, 2027-01-01)

Plan, spec, tasks, `SPEC.md`, `docs/spec/` and `GLOSSARY.md` were read. No critical finding. Each repair makes part 1 narrower than what was approved,
never wider, so it is applied and told to the user.

| ID | Severity | Finding | Repair |
|---|---|---|---|
| A1 | high | Repairs 1 and 7 offer `postmortem` and `capture-knowledge`, which come with part 2: a rule would name a skill that is not there | Part 1 writes both repairs without the names: repair 1 names the check that should have caught the fault; repair 7 offers a test or a line in `AGENTS.md` for a rule, and names any other lasting Discovery in the reply. Part 2 adds the skills |
| A2 | high | The text for `docs/spec/` names all eight skills | R61 speaks of `review-work` and `fact-check` only; part 2 adds its sentences. R62 (the yardstick) is whole |
| A3 | medium | `review-work` sends plans to `challenge-plan` | It says only that it is not for a plan nobody has carried out |
| A4 | medium | `work-like-me` and the two plans in the backlog speak of R61 as the next free number | Theirs is the next one free when they open |
| A5 | medium | The trial loads the plugin as of a commit without `research-decision`, which `fact-check` points to | These cases start from `ad5bfa5`: what exists today is the baseline |

R18 allows "read-only Scout subagents" in solo: a Scout that checks a statement only reads, so the reading in Unknowns holds.

### Part 2 (T012, 2027-01-01)

| ID | Severity | Finding | Repair |
|---|---|---|---|
| B1 | high | "Lost twice: dropped" contradicts the user's word of today, that no skill goes without asking them | A skill that loses stays, and the user decides (FR-009) |
| B2 | high | `recover-task` "changes nothing before a yes" and "keeps what is not committed on a branch first" contradict each other | The branch is made without touching files, index or current branch; a test runs the commands as they stand in the skill |
| B3 | medium | The spec and the tasks held part 1 only | US5 to US10, FR-006 to FR-009, T012 to T018 |
| B4 | medium | `evaluate-skill` takes over the trial of `make-skill`, whose yes covers the trial already: two yeses | `make-skill` says that the yes of its step 4 counts |
| B5 | low | `docs/knowledge/` and `docs/postmortems/` have no language | That of the chat, like the reports: the person reads them |

## Discoveries

- 2027-01-01: a session that `evaluate-skill` started loaded the person's claude.ai connectors (mail, notes) and cost USD 1.38 in place of 0.05; it called none —
  evaluate-skill.new.2 — the skill and the host's file now shut them out. The price of these inner sessions is not in the runner's sum.
- 2027-01-01: the first commands of `recover-task` could make an empty rescue branch and exit 0 (a project inside the project, a subfolder), and all tests were green — found by
  the independent review — now a script, `keep.sh`, that proves what it kept.
- 2027-01-01: a session of the trial costs USD 0.22 to 0.48, not 0.48 to 1 — first rows of part 2 — three pairs for each skill and a second round fit in 31.

- 2027-01-01: without any skill the agent already found all planted faults in the first `review-work` and `fact-check-project` cases — `runs.jsonl` — both
  were made harder; the skills may turn out to add little.
- 2027-01-01: with the first text of `review-work` all three runs called copies on the same computer "not a fault, the request names the folder",
  although the request begins with "if the computer breaks I lose everything"; without the skill all three saw it — criterion 8, 0 of 3 against 3 of
  3 — "take the words literally" had hidden the purpose. One repair: the purpose is the first request.
- 2027-01-01: repairs 1 and 7 lean on skills of part 2 — A1 above — they are written without them.

## Decisions

- 2027-01-01 (user): judge the 23 proposed skills, keep the useful ones, and plan them: "hãy đánh giá các skill trên và hãy lựa chọn
  các skill để giữ lại để lên plan viết". Reason: "trong tương lai tôi có thể cần".
- 2027-01-01 (user): judge again with the longer explanation: "hãy đnáh giá lại dựa trên các thông tin trên đi, xem có quyết định thay đổi
  gì không". No reason given.
- 2027-01-01 (auto): `review-work` takes the place of `challenge-plan` and holds it as a part: finished work has the evidence, plans do not;
  the first version had that the wrong way round.
- 2027-01-01 (auto): not taken from that explanation: `fact-check` inside `research-decision` (that one prepares a choice, this one tests a
  text that exists), and splitting, parallel work and context inside `brief-agent` (they have their place, and its trial needs it small).
- 2027-01-01 (user): R4 loses its limit of 15, and `challenge-plan` is a skill of its own after all: "đồng ý, bỏ giới hạn 15 và tách
  challenge-plan thành skill riêng". Reason: "tôi không muốn bị giới hạn".
- 2027-01-01 (user): `evaluate-skill` too: "này nữa, tôi cũng thấy nó hữu ích". Reason, from the text they sent: see whether a skill
  helps or only makes the prompt longer.
- 2027-01-01 (user): `red-team` too: "tôi cũng thấy này hữu ích nữa". Reason, from the text they sent: find situations the usual checks do
  not think of, above all in RAG and agents.
- 2027-01-01 (user): asked about `security-review`, `decompose-task`, `recover-task` and `handoff` ("thì sao"). (auto): `recover-task` becomes a
  skill, since no one place serves it; the others are served and get a repair. The user then asked about
  the remaining ones ("các này còn lại thì sao"): five more repairs, no further skill. The user has not confirmed any of this yet.
- 2027-01-01 (user): `capture-knowledge` is worth having: "tôi sẽ học thêm những điều mới, thay vì khác với skill work-report"; and why `postmortem` is no
  skill of its own. (auto): both become skills. The first had been seen as a service to agents only; the second has no place
  for a single serious failure.
- 2027-01-01 (auto): in team mode `review-work` goes to the Skeptic role where something has to be run, not to the Reviewer as written above: that role may only read.
- 2027-01-01 (auto): part 1 is one commit, not one for each part: the tests and the spec text cover all of it together.
- 2027-01-01 (auto): only the person starts `evaluate-skill`, and the trial text moves there instead of being copied.
- 2027-01-01 (user): `audit-skills` stays a part of `improve-skill`, and repair 8 gets three points (passages as evidence, the split, the
  description): "đồng ý, ghi ba điểm đó vào plan đi". Reopens when `improve-skill`, used after the repair, still misses faults between skills
  or grows too long.
- 2027-01-01 (auto): one plan for all parts; they share their trial and their spec text.
- 2027-01-01 (user): repair 10, five points: "okk ghi 5 điểm vào plan đi". Reason: the agent easily takes the quick way, and in fields they are new to
  they see only that the result looks as expected; "không chỉ với bảo mật", also cloud, infrastructure and whatever the project touches:
  "làm sao tôi biết được rằng việc AI làm được là đúng ý tôi và cũng như là an toàn, đúng như những gì senior làm".
- 2027-01-01 (auto): repair 10 is a rule and no skill, has one file of its own, and adds no gate for small work. Of all repairs only this one is
  tried, since it changes how every larger task begins.
- 2027-01-01 (auto): into the backlog, as the two plans before it, until Gate 1.
- 2027-01-01 (user): Gate 1, option (b): `review-work`, `fact-check` and the ten repairs, with the text for `docs/spec/`, up to USD 29 for the trials.
  Answer: "okee đồng ý". No reason given.

- 2027-01-01 (user): a skill that no unit test or ordinary check can judge: look up how others judge it. "nếu có skill nào không thể đánh giá bằng unit test hoặc đánh giá
  thông thường thì hãy research thêm". Reason given: it was done so for the skills before.

- 2027-01-01 (user): part 2 goes on: "muốn làm review-and-check, hãy làm phần 2 cho hoàn thành đi". On the trials: "mỗi skill khoảng 3 cặp, có thử lại, không tự ý bỏ
  skill, hãy nói với tôi trước". No reason given.
- 2027-01-01 (user): no paid run after round 2: "tôi thấy tốn quá, hết vòng 2 thôi nhé". So the requests that must and must not start a skill
  are written and **not run**.
- 2027-01-01 (auto): cases and criteria were written before the texts of the skills, and the runs without were started before the texts were finished.

## Needs your input

- [x] 2027-01-01 — Q1 (Gate 1): build it as written, with the text for `docs/spec/` and up to USD 60 for the trials? Options: (a) yes, all of it;
  (b) in two parts, first `review-work`, `fact-check` and the ten repairs, up to USD 29 (guess), then the other six after you have used them; (c) with changes you name. Recommend (b): eight skills at
  once are hard to judge, and the first two have the best evidence. Blocks: everything.
  Answered 2027-01-01 (user): (b), up to USD 29.
- [x] 2027-01-01 — Q3: `fact-check` finds the same faults as the agent alone, and shows them better for a text (blind 5 of 6), worse for a whole project (0 of 6,
  repaired since, not tried). Options: (a) keep it, you judge by using it; (b) keep it for texts only; (c) take it out. Recommend (a). Blocks: nothing.
  Answered 2027-01-01 (user): (a), it stays: "giữ cả fact-check và thước đo nhé". No reason given.
- [x] 2027-01-01 — Q4: the yardstick costs about 20 % more for a run (1.16 to 1.58 against 0.94 to 1.45 USD) and did not make the product clearly better, but lets you see what is met.
  Options: (a) keep it; (b) only when you ask for it; (c) take it out. Recommend (a): the web case, the kind you cannot judge, won every blind vote. Blocks: nothing.
  Answered 2027-01-01 (user): (a), it stays, in the same answer.
- [x] 2027-01-01 — Q2: what to do about the limit of 15 skills? Answered 2027-01-01 (user): it goes.

- [x] 2027-01-01 — Q5: three skills showed no clear gain: `challenge-plan` (9 against 9, twice), `postmortem` (more criteria, no more causes, 0 of 12 blind votes), `evaluate-skill` (same verdicts, 1 of 12).
  Options: (a) keep all three, you judge by using them; (b) keep `postmortem` and `evaluate-skill`, and move the questions of `challenge-plan` into the plan step, as the plan first said;
  (c) take out all three. Recommend (b): `postmortem` tries its cure on the old state and keeps a page, `evaluate-skill` holds the trial that two other skills use; `challenge-plan` adds nothing measured,
  and `explain`, `review-work` and it lie close together. Blocks: nothing.
  Answered 2027-01-01 (user): (b): "tôi chọn b".

## Progress

- [x] plan: served by fallbacks/plan
- [x] 2027-01-01: Gate 1, option (b), part 1.
- [x] specify, tasks: served by fallbacks, in the spec folder
- [x] analyze: served by fallbacks/analyze (T001), five findings, all repaired.
- [x] 2027-01-01: T002 to T008 written; **not committed**, in the working tree. Round 1 of the trials done, round 2 of `review-work` run.
- [x] 2027-01-01: T009, T010: results above; repairs after the review.
- [x] T011: README, CHANGELOG, GLOSSARY, prior art, [report 011](../../reports/011-viec-da-xong-co-that-khong.md).
- [x] 2027-01-01: Q3 and Q4 answered: both stay.
- [x] 2027-01-01: part 2 opened by the user; T012 to T018: six skills, `keep.sh`, two rounds, a review, [report 012](../../reports/012-sau-skill-quanh-ke-hoach-va-su-co.md).
- [x] 2027-01-01: Q5 carried out: `challenge-plan` and its cases removed (they stand in 117f553), four questions in the plan step, R61.

## Result

Merged 2027-01-01 as pull request 46 (e6abfa9), released as 0.10.0. Seven skills, the yardstick and ten repairs; `challenge-plan` was built, showed no gain in two
rounds and became four questions in the plan step (Q5). Limits: made-up projects, one model; the requests that start a skill were not run for the last seven; the four questions are
not tried in their new place; no check by another vendor. Follow-up: the user judges `fact-check`, `postmortem`, `evaluate-skill` and the yardstick by using them. The reports are
[011](../../reports/011-viec-da-xong-co-that-khong.md) and [012](../../reports/012-sau-skill-quanh-ke-hoach-va-su-co.md).
