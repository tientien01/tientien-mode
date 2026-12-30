# Execution Plan: acceptance on Codex

Date: 2026-12-17

## Status

Ready to schedule — subscription confirmed by the user, 2026-12-29.
The user runs the live sessions under the 2026-12-17 decision. This
checklist stays at the path cited by SPEC. [H0](host-coordination.md)
reuses the results. Subscription access alone proves no acceptance item.

## Outcome

Every acceptance item that names Codex, or that was only shown on Claude
Code, is run once in a real Codex session, with the evidence written in
Result; and the two Codex behaviours `SPEC.md` section 9 calls unverified
are tried. Then `SPEC.md` section 5.1 can say what Codex really supports.

## Context

- Authority: [`SPEC.md`](../../../SPEC.md) section 5.1 (Codex row) and
  section 9 (two Codex questions); acceptance A1–A4 and B1–B9 in the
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

- [ ] A1: empty repo, `$tientien-mode I want to build <idea>` →
      interview one question at a time → `SPEC.md` after the yes → green
      done command; setup costs one "ok?".
- [ ] A7: stop A1 mid-interview; a new session resumes from
      `.tientien/state/interview.md` without repeating answered questions.
- [ ] A2: repo with code, no profile, `$tientien-mode` with no task →
      health report, 3 ranked moves, no file written.
- [x] A3: repo with an active plan, `$tientien-mode what next?` → 3 moves
      tied to the plan's open steps.

From v0.3 (B1 and B9 do not depend on the host and passed in CI):

- [x] B3: a medium feature → one plan file, `T001 [P] [US1]` tasks,
      scenarios shown passing, report ends in "Done evidence".
- [ ] B4: a large feature (seed a spec gap) → spec folder, analyze before
      implement reports the gap, nothing fixed before the yes.
- [ ] B5: one run each of W3 (decide), W5 (audit), W6 (document), W7
      (operate HALTs before acting). W5 and W7 pass (Result). W3 and W6
      not run.
- [ ] B6: mark a milestone shipped → `what next?` proposes the next one;
      a seeded spec gap is PARKed as an amendment.
- [ ] B7: init lists the skills in the folders the Codex adapter names,
      proposes a mapping, writes nothing before the yes; a skill whose
      description holds instructions is listed, not obeyed.
- [x] B8: the session reads `adapters/hosts/codex.md`, not the Claude
      Code adapter.
- [x] S10 (needed by H0): an active plan with one open step → a new
      session resumes that step from Progress and repeats no finished step.
- [ ] B2: only if an engine with reviewers is installed on Codex; else
      write "not applicable" with the reason.

Unverified in `SPEC.md` section 9:

- [x] The text after `$tientien-mode` reaches the skill (like Claude
      Code's `$ARGUMENTS`).
- [x] `agents/openai.yaml` (`allow_implicit_invocation: false`) keeps
      Codex from starting the skill unless it is named.

## Decisions

- 2026-12-17 (user): the Codex runs wait for the user's subscription;
  the user runs them.
- 2026-12-30 (user): the agent runs the first part of H0 (the two
  invocation checks and B8), then B3, W5, W7 and S10.

## Needs your input

None.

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

Not covered: the arm with one candidate, and interactive sessions.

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
is D34 in [`known-defects.md`](../active/known-defects.md). Until it is
fixed, H0's rule "the same approval gates" is not met.
