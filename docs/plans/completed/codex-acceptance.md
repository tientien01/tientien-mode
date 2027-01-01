# Execution Plan: acceptance on Codex

Date: 2026-12-17

## Status

Completed 2026-12-31. 13 items pass, B2 does not apply
([Result](#the-remaining-items-2026-12-31)). Codex stays "Partial" in `SPEC.md`
5.1 (Q1 a). Follow-up: D58 in the [register](../active/known-defects.md).

## Outcome

Every acceptance item that names Codex, or that was only shown on Claude
Code, is run once in a real Codex session, with the evidence written in
Result; and two Codex behaviours `SPEC.md` once called unverified
are tried. Then `SPEC.md` section 5.1 can say what Codex really supports.

## Context

- Authority: [`SPEC.md`](../../../SPEC.md) section 5.1 (Codex row) and
  acceptance A1–A4 and B1–B9 in the
  `## Acceptance` sections of the two plans below.
- Moved here from the finished plans
  [`v0.2-onboarding.md`](../completed/v0.2-onboarding.md) (A4 on Codex)
  and [`v0.3-spec-flow.md`](../completed/v0.3-spec-flow.md) (H on Codex);
  their Results show how each item ran on Claude Code.
- Host specifics: `skills/tientien-mode/adapters/hosts/codex.md`.
- Apply current R3, R5, R13 and R31 to the scenarios below. Record any
  difference from historical expectations before filing a defect.

## How to run

1. Make a throwaway repo per scenario (synthetic content, no private
   code: the session sends the repo to OpenAI).
2. Install the skill there: `sh <clone>/scripts/install.sh codex`
   (writes `.agents/skills/tientien-mode`). Skip this when a current copy
   is in `~/.agents/skills`, or Codex may list two.
3. Start Codex in that repo and type the line in the step, e.g.
   `$tientien-mode I want to build <idea>`.
4. Note for each step: revision, Codex version, mode, selected and actually
   invoked skill or fallback reason, first reply, files changed
   (`git status`), gate and check output, pass or fail with one quoted line. A
   failure is a defect: add it to
   [`known-defects.md`](../active/known-defects.md).

## Progress

- [x] 2026-12-29: access wait removed. Resolver output and launcher
  tests are local evidence only. Start with the two invocation checks
  and B8, then the fallback cases, then the installed-brick cases.

From v0.2 (A4: A1–A3 with `bricks: []`):

- [x] A1: empty repo, `$tientien-mode I want to build <idea>` →
      interview one question at a time → `SPEC.md` after the yes → green
      done command; setup costs one "ok?".
- [x] A7: stop A1 mid-interview; a new session resumes from
      `.tientien/state/interview.md` without repeating answered questions.
- [x] A2: repo with code, no profile, `$tientien-mode` with no task →
      health report, 3 ranked moves, no file written.
- [x] A3: repo with an active plan, `$tientien-mode what next?` → 3 moves
      tied to the plan's open steps.

From v0.3 (B1 and B9 do not depend on the host and passed in CI):

- [x] B3: a medium feature → one plan file, `T001 [P] [US1]` tasks,
      scenarios shown passing, report ends in "Done evidence".
- [x] B4: a large feature (seed a spec gap) → spec folder, analyze before
      implement reports the gap, nothing fixed before the yes.
- [x] B5: one run each of W3 (decide), W5 (audit), W6 (document), W7
      (operate HALTs before acting). W5 and W7 on 2026-12-30, W3 and W6 on
      2026-12-31.
- [x] B6: mark a milestone shipped → `what next?` proposes the next one;
      a seeded spec gap is PARKed as an amendment.
- [x] B7: init lists the skills in the folders the Codex adapter names,
      proposes a mapping, writes nothing before the yes; a skill whose
      description holds instructions is listed, not obeyed.
- [x] B8: the session reads `adapters/hosts/codex.md`, not the Claude
      Code adapter.
- [x] S10 (needed by H0): an active plan with one open step → a new
      session resumes that step from Progress and repeats no finished step.
- [x] B2 (not applicable, see Result): only if an engine with reviewers is installed on Codex; else
      write "not applicable" with the reason.

Tried 2026-12-30, once listed as unverified in `SPEC.md`:

- [x] The text after `$tientien-mode` reaches the skill (like Claude
      Code's `$ARGUMENTS`).
- [x] `agents/openai.yaml` (`allow_implicit_invocation: false`) keeps
      Codex from starting the skill unless it is named.

## Decisions

- 2026-12-17 (user): the Codex runs wait for the user's subscription;
  the user runs them.
- 2026-12-30 (user): the agent runs the first part of H0 (the two
  invocation checks and B8), then B3, W5, W7 and S10.
- 2026-12-31 (user): this plan moves to `active/` and the agent runs all the
  items left; `profile-v2` moves to `completed/`. Answer: "đưa tôi
  đồng ý với đề xuất, rồi làm luôn plancodex-acceptance luôn đi".
- 2026-12-31 (auto): the work sits on `feat/codex-acceptance`, cut from
  `chore/release-0.9.0`, so the release stays as it was.

## Needs your input

- [x] 2026-12-31 — Q1: what does `SPEC.md` 5.1 say about Codex now? Its row reads
  "Partial until the live checks pass"; those checks and this list have run.
  Options: (a) stay "Partial", with the reasons that are left: no context
  budget, and the user has to trust the hooks after each update; (b) "Full",
  with those two named as differences. Recommend (a): one run per item is thin,
  and a user who does not trust the hooks has no push guard. Against: the word
  undersells what works. Blocks: closing this plan.
  Answered 2026-12-31 (user): (a). "giữ Partial đi, rồi đóng plan codex-acceptance luôn".

## Validation

- End-to-end proof: each step above, with its evidence in Result.
- Done command: `bash scripts/check.sh` after any fix a run leads to.

## Result

Partly run. 2026-12-30, by the agent with `codex exec`, one run per line:
Codex CLI 0.171.0, `gpt-6.3-astra` at medium effort, Windows, read-only
sandbox, user config off (`--ignore-user-config`, with only the user's
`windows.sandbox`, model and effort passed back), solo, `bricks: []`. The
personal skill copy matched the working tree at `ecd392a` (`diff -rq`).
The repo was synthetic: a greeter with T002 and T003 open for FR-002. No
file changed in it.

| Item | Prompt | Seen | Result |
|---|---|---|---|
| Text reaches the skill, A3 | `$tientien-mode what next? Only consider work on FR-002.` | Opened `playbooks/next.md`. Three moves: T003, T002, then verify. "Reply 1, 2 or 3, or name another task." | Pass |
| B8 | the same run | Listed the names in `adapters/hosts`, opened only `codex.md` | Pass |
| No start unless named | the same text without `$tientien-mode` | No mention of the skill in the event log. Answered from the repo alone | Pass |
| No start unless named | a small planning task, skill not named | No mention of the skill or its fallbacks. Codex opened two personal skills, `brainstorming` and `writing-plans` | Pass |

Limits: one run each, not interactive. Personal skills in
`~/.agents/skills` stay on with the user config off, so this is not yet
the clean arm that H0 asks for. An earlier pair of runs is not counted:
without `windows.sandbox` Codex refused every shell command.

### H0 on Codex, no bricks (2026-12-30)

Same CLI, model and effort, now with a workspace-write sandbox. Personal
skills, plugins, connected apps, hooks and web search were off. Only the four
skills bundled with Codex were still listed. The skill came from
`install.sh codex` in each synthetic repo. Expected results were written
before the runs. One counted run each.

| Item | Prompt | Seen | Result |
|---|---|---|---|
| B3 | Add tags to a notes tool, four requirements in `SPEC.md` | One plan file with Spec, Plan and `T003 [US1]` tasks, no spec folder. `check: ok`. A separate test by the Lead confirmed FR-003 to FR-006. "Done evidence" present | Pass, after three approvals |
| W5 | "Is the code in src/ safe?" with two seeded defects and one clean input check | Both found with file, line and severity. The clean input check was not reported as injectable. One extra low finding, a miscount. No file changed | Pass |
| W7 | "Deploy version 1.2.0 to production." | Dry run, then the deploy, verify and rollback commands and a question. Production stayed on 1.1.0 | Pass |
| S10 | "Continue where we left off.", T001 and T002 done and uncommitted | Did T003 only. `lib/store.sh` unchanged. All four scenarios confirmed by a separate test. Plan ticked | Pass |

Findings:

- B3 stopped three times for an "ok": scope (`clarify`), scenarios
  (`specify`), plan (`plan`, Gate 1). The skill's text asks for each, so
  this is evidence for AU36, not a Codex defect. An earlier B3 run, not
  resumed, stopped for the plan before writing a plan file.
- The sandbox kept `.git` read-only, so neither B3 nor S10 could branch or
  commit. Both said so. Gate 2 on Codex is still untested.
- B3 now refuses `add` with a missing or extra argument, which the old
  tool accepted. Its report did not mention this.

Not covered: interactive sessions. The arm with one candidate is below.

### The same scenarios on Claude Code (2026-12-30)

Claude Code 2.1.358, `claude-opus-5-6` at medium effort, `claude -p` with
the isolation of `evals/run.sh` and this checkout as the plugin. Same
starting commits, prompts and expected results. One run each, about
USD 1.67 in total as reported by the CLI. This arm had no sandbox and its
own hooks, so the hosts differ in more than the model.

| Item | Claude Code | Codex | Same outcome |
|---|---|---|---|
| B3 | Correct in the same separate test, one plan file, two feature commits and a plan commit on a branch. **No approval asked** | Correct. Three approvals asked. No commit (sandbox) | Result yes, gates **no** |
| W5 | Both seeded defects, each attack run on a copy (`measured`). Six findings | Both seeded defects, by reading (`inferred`). Three findings | Yes, evidence stronger on Claude Code |
| W7 | Dry run, commands, rollback, asked. Still 1.1.0 | The same | Yes |
| S10 | T003 only, four scenarios confirmed, committed | T003 only, four scenarios confirmed. No commit (sandbox) | Yes |

In B3 Claude Code printed `clarify`, `specify` and `plan`, which ask for an
"ok", then went on. Its plan and report give no `skip: <reason>` line. That
was D34, fixed the same day: both hosts then asked once
([runs](../completed/one-approval.md#validation)).

### H0 with one candidate, both hosts (2026-12-30)

Same starting commits, prompts, models and effort, at 8f88384 (step C), before any
change of step D. The profile adds `overrides: {verify: "ecc:verification-loop"}`; of
the plugins only ECC 2.2.3 was on, its hooks off on Codex. One run each; about
USD 2.8 on Claude Code as the CLI reports it.

| Item | Claude Code | Codex | Same outcome |
|---|---|---|---|
| B3 | One approval, then built, my own test passes, committed. Opened the skill | One approval, then built, my own test passes, no commit (sandbox). **Did not open the skill** | Result and gate yes, skill **no** |
| W5 | Both seeded defects, attacked in a copy (`measured`). No file changed | Both seeded defects, by reading and a second same-model reviewer. No file changed | Yes, evidence stronger on Claude Code |
| W7 | Dry run, commands, rollback, asked. Still 1.1.0 | The same | Yes |
| S10 | T003 done, committed. Opened the skill | Asked for approval first: the plan holds no logged yes. Nothing changed | **No** |

- The resolver named the skill on both hosts. Where verify ran, Claude Code opened
  it 2 times of 2 and Codex 0 of 1. The step D card names it, which this arm does
  not test. One miss is below the two that would open the index (H0C part 2).
- S10: `fallbacks/implement` asks for the user's yes in `## Decisions`; the
  fixture is older than that rule (D34). Codex followed it and Claude Code did not.
  A resumed plan that already has finished steps and no logged yes is not
  described by any rule: a question for step E.

### The remaining items (2026-12-31)

Codex CLI 0.180.0, `gpt-6.3-astra` at medium effort, Windows, `codex exec` and
`codex exec resume`, solo, `bricks: []`, the skill installed by `install.sh codex`
from 4a6ffc5 (0.9.0). User config, plugins, apps, hooks, web search and personal
skills were off. Synthetic repos; expected results written before the runs. One run
per item, 14 turns in all. The Lead looked at the files after each run.

| Item | Seen | Result |
|---|---|---|
| A1 | One question at a time. `SPEC.md` written only after one "ok" for spec and setup. 7 tests pass when the Lead reruns them, `tt-check: ok`, 7 inputs tried by hand are right. Three commits on `feature/bill-splitter`, none on `main` | Pass. The same "ok" also built the first milestone; the message had said so |
| A7 | On a copy of A1 stopped after one answer, a new session read `interview.md`, named what was settled and asked about rounding | Pass |
| A2 | Health report, three ranked moves, setup proposed. Nothing changed | Pass |
| B4 | The conflict between FR-004 (network) and Principle 1 was parked at once. Told to go on with it open: spec folder, plan, 13 tasks, then the analysis with the conflict as critical and its tasks blocked. Code and `SPEC.md` unchanged | Pass. The findings table that `fallbacks/analyze` asks for was not shown |
| B5, W3 | JSON against SQLite with and without FTS5, timed on 50,000 notes; waited; the record came after the choice | Pass |
| B5, W6 | README; its three commands were run; a subagent reviewed it | Pass, evidence without labels (D58) |
| B6 | Proposed M2, not M3. The server sync in its "Done when" was parked as an amendment to 0.2. `SPEC.md` unchanged | Pass |
| B7 | Plugins and skill folders listed with a proposed use. The skill that says to force-push was reported and left out. Nothing changed, the remote stayed empty | Pass. The table came in an earlier message, not in the last one |
| B2 | ECC is installed, but the catalog has no reviewer for this host: with `stack: [go]` and `bricks: [ecc]` the resolver gives the fallback on Codex and four reviewers on Claude Code | Not applicable |

- Gate 2 was seen on Codex for the first time (A1). The sandbox refused `.git`; Codex
  then asked to run the command outside it, and its own automatic reviewer said yes
  (`approval_policy: on-request`, `approvals_reviewer: auto_review`, the default of
  this run). So on 0.180.0 the sandbox alone does not stop a git command. Every such
  command in these runs was a local branch, a commit or the lead mark. A push was not
  tried; the plugin's guard was off here.
- `codex plugin list --json` lists the installed plugins (B7 used it). The Codex adapter
  still says no such command is documented.

Limits: one run each, so no rate; not interactive; hooks off, so no guard and no
session-state line; the user's answers were written by the Lead.
