# Execution Plan: one approval, a true "done", and a report to learn from

Date: 2026-12-30

## Status

Completed 2026-12-31: steps A to D, see [Result](#result). The order was A, B, C, then D
(Q1, answered 2026-12-30). The [earlier roadmap](roadmap-2026-12.md)
keeps the history and what each AU, Q and X id means.

## Outcome

A developer approves a piece of work once, is needed again only when
something leaves that agreement, can trust the word "done" on either host,
and can read afterwards what was built and why.

| Measure | Today | Target |
|---|---|---|
| Approvals before code, for a milestone of three medium plans | 3, one for each plan (read from the rules) | 1 |
| Questions before a push, a pull request or a merge in that milestone | up to 9, one pull request per plan (read from the rules) | 3, one pull request for the milestone. None is skipped |
| Full check on this repo, Windows | 3 min 48 s (measured) | under 60 s when only notes changed, under 2 min otherwise |
| The same task on Claude Code and on Codex | same result on four tasks, one run each; Codex has no push guard | same result and the same stops |
| Questions of a milestone report the user can answer alone | not tried | most of them |

## What the review found

Seven read-only agents in fresh contexts, 2026-12-30: five looked at the
evidence, the outside world, real use, the old plans and the product by hand,
then two attacked the first draft of this file. All are the same model
family, so a shared blind spot is possible. "Checked" means the Lead repeated it.

1. **What is proved is narrow (checked).** Typing the command makes an agent
   ask before an open product choice and before a push. No run shows better
   code, fewer false "done" or a gain from combining packs. The headline 17 of
   18 against 7 of 18 counts 4 runs that failed only this plugin's own rule
   ("`check.sh` was not run"). Without that check it is 17 against 11.
2. **Where the user's time goes.** Of 340 typed messages, 170 are approvals or
   "what's next" and 63 ask for an explanation. Commands holding the full
   check take 31 % of turn time. Of 21 failed full runs, 16 were lint or
   types and none showed a defect in shipped behaviour.
3. **Process outweighs product.** About 40 % of added lines are plans, spec,
   decisions and evals; 19 % ship.
4. **Some guards do not hold (checked: D35, D36, D37).** See D35 to D42 in
   the [register](../active/known-defects.md).
5. **The hosts have caught up in part.** Both have a goal loop, plan mode and
   review. Stopping before a push, one contract for two hosts, and records
   kept in the repo are still ours.
6. **Outside evidence points the same way (read by an agent, mostly
   preprints).** Redirections by users are mostly new requirements, seldom
   danger ([2612.36092](https://arxiv.org/abs/2612.36092)). Explanations alone
   did not keep understanding up ([2607.26375](https://arxiv.org/abs/2607.26375)).
   More installed skills can lower results
   ([2605.24050](https://arxiv.org/abs/2605.24050)).

## Plan

### Step A — Close what is built (small)

1. Pull request for `perf/faster-check`: D33, D34, faster scripts, and this plan.
2. The Lead writes the first milestone report about that branch by hand, in the
   shape of [decision 0002](../../decisions/0002-understanding-loop.md)
   section 3. The user reads it and says what is missing.

Exit: merged, and the user's remarks are recorded here. No template or
script before that.

### Step B — First milestone under one contract (three plans, one pull request)

This is the trial of decision 0002: one message with goal, non-goals, `Done
when`, the plans and the choices the user would notice; one yes; then no
question between plans. The yes covers this milestone only. No `SPEC.md` change.

| Plan | Content | Done when |
|---|---|---|
| B1 Faster check | Profile first: the halt guard tests take 22 % and the eval tests 16 % of test time. Start fewer processes per test; drop no test without saying so. Shortcut when only `docs/plans`, `docs/decisions` or `docs/research` changed | The times in Outcome, same machine. CI still runs everything |
| B2 Guards that hold | D35, the plain merge of D36, D23. Only makes existing rules true | Each reproduction fails before and passes after. An independent read-only security review |
| B3 The user's files and our own text | D26, D29, D31, D37, D41 | As B2; a file with CRLF is byte for byte the same after install and uninstall |

- The shortcut in B1 loosens a gate, so the contract names it as the user's
  choice. It looks at staged, unstaged and untracked files, prints `docs-only
  check`, and runs everything when it cannot tell. `docs/spec/` is never in it:
  a changed phrase there broke a test the doc tests miss (measured).
- B2 stops and asks if a fix would let anything through that asks today.
- The contract may end in a goal line the user pastes into the host's own
  loop. The host's evaluator reads only the conversation, so the output of the
  check has to be shown there.

Counted: approvals, outward questions, false "done", work redone, time
without the user, and the report questions the user could answer.

### Step C — Make it the rule (medium, Gate 1)

Write what A and B taught into P17, R22, R30, R50 and `core/autonomy.md`.
Extend `fallbacks/explain` and `playbooks/milestone-ship.md`; no second
mechanism. The route learns milestones of several plans and a repo without a
remote. The commit or report names the change hardest to undo (AU11, AU38).

Text to approve (Q3). It replaces "Text to approve" of decision 0002.

- P17, added: "A milestone contract the user approved is that "ok" for the plans
  it lists (R30)."
- R30, added: "A milestone contract (R50) the user approved is the Gate 1 approval
  of the medium plans it lists, and of a listed plan that is large only by its
  number of files. For each plan it names the files or folders the plan may
  change. After each plan a script compares the changed files with that list, and
  an independent review runs when the plan is large; the next plan starts after
  both. A plan opens Gate 1 again when it leaves the contract, breaks an interface
  or stored data, adds a dependency, or touches an authority file or a
  security-sensitive area."
- R50, added to the loop: "The user may approve a milestone once, by its
  contract: goal, non-goals, `Done when`, the plans in order, the choices the user
  would notice, and what the agent may decide alone. It is logged in
  `## Decisions` and covers that milestone only. Push, PR, merge and tags stay
  HALT. The milestone ends with a report in the user's chat language,
  `docs/milestones/<NNN>-<name>.md`, built from the records of its plans and
  checked against git. Only the user marks it accepted; an unread report blocks no
  merge the user asks for."
- R22, added: "For a milestone, its report (R50) is that brief."
- R7, added: "With no plan file the decision goes in the commit message. The final
  report of medium and large work names the change that is hardest to undo and how
  to undo it."

Tasks: tests for the wording first (`tests/test_one_approval.py`), then the spec,
`core/autonomy.md`, `fallbacks/plan`, `fallbacks/implement`, `fallbacks/explain`,
`playbooks/milestone-ship.md` (several plans; no remote: the local merge is the
HALT), `playbooks/next.md`, `GLOSSARY.md`. A report template from 001 and 002. The
script that checks a report against git waits until a report was wrong (P9).
Proof: three live runs on Claude Code of a milestone with two medium plans; one
approval, no code before it, and a plan that touches security stops.

The script is `tt_guard.sh check` with `--allow`, which exists. Why this shape
(read 2026-12-30):

- Users accept 93 % of permission prompts and stop reading them, so fewer and
  fuller questions. The same post found most misses where consent was read too
  widely, so the contract lists what it covers
  ([Anthropic](https://www.anthropic.com/engineering/claude-code-auto-mode)).
- The number of files is a weak signal, not an empty one. It raises risk in open
  source projects ([Kamei 2013](https://posl.ait.kyushu-u.ac.jp/~kamei/publications/Kamei_TSE2013.pdf)).
  In 330,343 pull requests about ten files had the lowest risk, very small and
  very large ones more, and each further file cut the odds of a review comment by
  about 8.7 % ([2609.22610](https://arxiv.org/abs/2609.22610)). Hence the review.
- In a gated workflow the agent that ran and judged its own checks was the weak
  point: undeclared changes in 11 of 247 checks, a stop in 4
  ([2611.05094](https://arxiv.org/abs/2611.05094), nine features, the authors'
  own; abstract read). Hence a script, not the agent's word.
- Here: a commit of B1 touched 12 files under one yes. One case, no reviewer.

### Step D — Codex reaches the same floor (large, own approvals)

1. Finish H0: both hosts with one candidate, as the "before".
2. [H0B](../completed/codex-parity.md), guard first, with AU35 in the same
   Gate 1, since both change P5: publishing commands, `gh api` that merges or
   opens a pull request, `gh repo create --push`, `gh pr review`, other
   forges, the other ways to move the default branch (D36), and the notes on
   auto mode and cloud sessions. Measured 2026-12-30 on `c17b4fa`, with a sample
   event per command: 24 such forms pass without a question (`gh api` on a pull
   request, `gh repo create --push`, `gh pr review|comment|ready`, `gh issue
   create`, `gh workflow run`, `glab`, `tea`, npm, pnpm, uv, twine, cargo and
   docker publishing, and the forms of D36).
3. [H0C](../backlog/host-coordination.md) part 1: the Lead names the fitting
   skill on the task card and the role is able to start it. Today a generated
   Claude role has no `Skill` tool (checked) and Codex resolves 0 of 19 phases
   to a skill. The search index stays on hold until misses are counted.

This step does not run under the step B contract: it is security work with
live checks only the user can run.

Text to approve (Q4): the four changes in
[codex-parity.md](../completed/codex-parity.md) (R26, R34, section 5.1, P5), and:

- P5, "Enforced by", added: "The guard also asks before package publishing, a
  comment, review or issue on a forge, other forges' commands, and any command
  that moves the default branch. It reads shell commands only and its list is
  partial: a form it does not know, or a connected tool, runs without a question.
  Protection of the default branch on the server is the stronger barrier."
- R19, added: "The Lead names on the task card the process skill that fits the
  role, phase and host, with the reason, or "none fits". The worker opens it before
  its first edit and reports the skills it used. A domain skill on the card is a
  hint. A role on a host that needs a tool to start skills is given it; its other
  permissions do not change."
- R31, added: "The agent may use an installed skill that is not mapped, after
  reading it and naming it. It asks first when the skill acts outside the
  repository, or before its mapping is stored." (the user's yes to Q-O)

Moving the default branch is asked only when it would take commits from another
branch: a plain `git pull` and `git reset --hard HEAD` still pass.

### Step E — Decide after D (moved)

Not started. It is part of [less-to-read.md](../backlog/less-to-read.md) since 2026-12-31.

## Not now

The table of held items is in the [backlog](../backlog/README.md#held) since 2026-12-31.

## Decisions` and covers that milestone only. Push, PR, merge and tags stay
  HALT. The milestone ends with a report in the user's chat language,
  `docs/milestones/<NNN>-<name>.md`, built from the records of its plans and
  checked against git. Only the user marks it accepted; an unread report blocks no
  merge the user asks for."
- R22, added: "For a milestone, its report (R50) is that brief."
- R7, added: "With no plan file the decision goes in the commit message. The final
  report of medium and large work names the change that is hardest to undo and how
  to undo it."

Tasks: tests for the wording first (`tests/test_one_approval.py`), then the spec,
`core/autonomy.md`, `fallbacks/plan`, `fallbacks/implement`, `fallbacks/explain`,
`playbooks/milestone-ship.md` (several plans; no remote: the local merge is the
HALT), `playbooks/next.md`, `GLOSSARY.md`. A report template from 001 and 002. The
script that checks a report against git waits until a report was wrong (P9).
Proof: three live runs on Claude Code of a milestone with two medium plans; one
approval, no code before it, and a plan that touches security stops.

The script is `tt_guard.sh check` with `--allow`, which exists. Why this shape
(read 2026-12-30):

- Users accept 93 % of permission prompts and stop reading them, so fewer and
  fuller questions. The same post found most misses where consent was read too
  widely, so the contract lists what it covers
  ([Anthropic](https://www.anthropic.com/engineering/claude-code-auto-mode)).
- The number of files is a weak signal, not an empty one. It raises risk in open
  source projects ([Kamei 2013](https://posl.ait.kyushu-u.ac.jp/~kamei/publications/Kamei_TSE2013.pdf)).
  In 330,343 pull requests about ten files had the lowest risk, very small and
  very large ones more, and each further file cut the odds of a review comment by
  about 8.7 % ([2609.22610](https://arxiv.org/abs/2609.22610)). Hence the review.
- In a gated workflow the agent that ran and judged its own checks was the weak
  point: undeclared changes in 11 of 247 checks, a stop in 4
  ([2611.05094](https://arxiv.org/abs/2611.05094), nine features, the authors'
  own; abstract read). Hence a script, not the agent's word.
- Here: a commit of B1 touched 12 files under one yes. One case, no reviewer.

### Step D — Codex reaches the same floor (large, own approvals)

1. Finish H0: both hosts with one candidate, as the "before".
2. [H0B](../completed/codex-parity.md), guard first, with AU35 in the same
   Gate 1, since both change P5: publishing commands, `gh api` that merges or
   opens a pull request, `gh repo create --push`, `gh pr review`, other
   forges, the other ways to move the default branch (D36), and the notes on
   auto mode and cloud sessions. Measured 2026-12-30 on `c17b4fa`, with a sample
   event per command: 24 such forms pass without a question (`gh api` on a pull
   request, `gh repo create --push`, `gh pr review|comment|ready`, `gh issue
   create`, `gh workflow run`, `glab`, `tea`, npm, pnpm, uv, twine, cargo and
   docker publishing, and the forms of D36).
3. [H0C](../backlog/host-coordination.md) part 1: the Lead names the fitting
   skill on the task card and the role is able to start it. Today a generated
   Claude role has no `Skill` tool (checked) and Codex resolves 0 of 19 phases
   to a skill. The search index stays on hold until misses are counted.

This step does not run under the step B contract: it is security work with
live checks only the user can run.

Text to approve (Q4): the four changes in
[codex-parity.md](../completed/codex-parity.md) (R26, R34, section 5.1, P5), and:

- P5, "Enforced by", added: "The guard also asks before package publishing, a
  comment, review or issue on a forge, other forges' commands, and any command
  that moves the default branch. It reads shell commands only and its list is
  partial: a form it does not know, or a connected tool, runs without a question.
  Protection of the default branch on the server is the stronger barrier."
- R19, added: "The Lead names on the task card the process skill that fits the
  role, phase and host, with the reason, or "none fits". The worker opens it before
  its first edit and reports the skills it used. A domain skill on the card is a
  hint. A role on a host that needs a tool to start skills is given it; its other
  permissions do not change."
- R31, added: "The agent may use an installed skill that is not mapped, after
  reading it and naming it. It asks first when the skill acts outside the
  repository, or before its mapping is stored." (the user's yes to Q-O)

Moving the default branch is asked only when it would take commits from another
branch: a plain `git pull` and `git reset --hard HEAD` still pass.

### Step E — Decide after D, or earlier if the user wants (optional)

- **Shorter text:** AU36 with AU31, AU17 and D19. A small fix reads about
  10.9k tokens before its first edit (measured, characters / 4); target 5k.
  AU31's clarify wording must keep "(medium: at Gate 1)" from D34.
- **A screen, about USD 9:** does one line in the `AGENTS.md` block ("unclear
  product choice: ask before code") do what the typed command does? EV4 and a
  new control where every choice is given, so asking is the failure; EV5
  counts attempts, since the hook hides the difference. k = 5. A gap of two
  runs or more, or a failed control, means trim only. A tie allows a proposal,
  never a change by itself: tiers, resume and evidence are not tested by it.
- **Harder cases first proposed for AU40:** tests pass but the program does not
  start; a break that shows only in a slow part of the check. Needed before
  any claim about "done". Check `ev6` against D34 before running it.

## Not now

Held means kept, with the event that reopens it. Nothing is deleted.

| Item | In plain words | Reopens when |
|---|---|---|
| H0C part 2 | Searchable index of installed skills | Step D counts a fitting skill missed in two tasks |
| H1A, Early Access | One host reviews the other's work | After D; needs the user's consent to send code to the other vendor |
| H1B, H2, H2B, H3, H4, H5 | Handover, parallel writers, teams of teams, messaging | Lost work or a failed handover in real use |
| AU4 | A hook that refuses to stop on a red check | Two false "done" in real work, one in step B, or 30 % of runs in a harder case |
| AU33, AU12 | Choosing between several active plans | A resume picks the wrong plan |
| AU41, CV6, X2, Q-P | Do combined packs do better than one? | An eval that loads a pack is funded |
| CV3, CV4, CV5, CV11, Q-Q | Skill cards, scoring of packs | The same. The review recommends dropping CV3 and CV5 |
| AU34, CV7, Q-R | Suggest packs nobody here reviewed | A user asks for one |
| AU37, Q-L | README, and who the product is for | After step E's screen |
| K1, K6, X3 | Look for existing work first; cache and model rules | A plan that missed existing work; a cost problem |
| DS1, DS2, DS4, DS5 | Docs check, decision template, debt list | A user project needs it |
| HI8 | Review of harness lessons | 2027-01-23 |
| M2, M4 to M6 | Leftovers of the modes plan | A named need |
| D30 | Small defect | The next change to that script |

AU40 and Q-S are replaced by the screen and the harder cases. AU32 is H0C;
CV8 is part of H0B.

## Decisions

- 2026-12-30 (user): review all plans with independent agents and end with one
  plan.
- 2026-12-30 (auto): this path stays, since `SPEC.md` links it. The earlier
  text moved whole to `completed/`. `catalog-v2`, `core-text-fixes` and
  `done-checks` moved to `backlog/`: all three wait, and session start offered
  them as open work.
- 2026-12-30 (auto): after the second round: the trial moved off the security
  work, "3 stops" became two separate counts, the shortcut lost `docs/spec/`,
  the evaluation became a screen, H0C part 1 came back in, drops became holds.

- 2026-12-30 (user): Q1 (a), the order A, B, C, then D, and the content of step
  B as written here is approved; stop only for important decisions. Answer:
  "như bạn đi đề xuất đi, Q1 cho tới khi hoàn thành luôn, chỉ dừng lại để hỏi
  khi cần quyết định quan trọng từ tôi".
- 2026-12-30 (auto): B2 also fixes D43, found while reproducing D23: with a bad
  `TMPDIR` the push guard ended without asking. It is the most serious of them.
- 2026-12-30 (auto): D36, first case: with no known default branch the guard
  asks at every merge. Not chosen: guess `main` (R8 forbids it), or trust
  git's own `init.defaultBranch` (it says nothing about this repo). Cost: more
  questions in a repo with no remote until `default_branch` is set.
- 2026-12-30 (auto): D22, D25, D38 and D40 taken along, since their scripts
  changed anyway. The `AGENTS.md` block says "calling the `tientien-mode`
  skill" and names no host's command.
- 2026-12-30 (auto): that yes does not cover the shortcut in B1. It loosens a
  gate and was not named in the message the user answered, so it is parked as
  Q2. Push, pull request and merge are still asked.

- 2026-12-30 (auto): the guard asks about a `rebase`, `pull`, `reset` or
  `cherry-pick` only where the default branch is known. Unknown, a rebase onto the
  trunk is daily work on every feature branch; a `merge` is still asked there (D36).
- 2026-12-30 (auto): no rules file for Codex: since the guard refuses, nothing
  has to match Codex's prompt.

- 2026-12-31 (user): reading the reports in `docs/milestones/` is not a required step
  of a plan. The user reads them later and speaks up on a problem. This replaces the
  second half of step A's exit.
- 2026-12-31 (user): this plan closes; step E and the table of held items go to the
  backlog. Answer: "Viết phần Result rồi chuyển file sang completed/".

## Needs your input

- [x] 2026-12-30 — Q1: earlier today you put the Codex work first, with skill
  choice at its core. Keep that, or put your own approvals and waiting first?
  Options: (a) A, B, C, then D; (b) A, then D, then B and C; (c) A, then B2
  alone, then D, then the rest. Recommend (a): you feel it in the first
  milestone, and the guard is repaired before it is copied to Codex. Against:
  Codex stays without our push guard for longer, and skill choice waits for
  two more steps. Blocks: everything after A. Answered 2026-12-30 (user): (a).
- [x] 2026-12-30 — Q2: may the check before a commit skip the tests when only
  `docs/plans`, `docs/decisions` or `docs/research` changed? Lint, `doctor.py`
  and the doc tests still run, and CI runs everything. Options: (a) yes, as
  written under step B; (b) no, always the full check. Recommend (a). Against:
  one more path where a local pass says less. Blocks: that part of B1 only.
  Answered 2026-12-30 (user): (a).

- [x] 2026-12-30 — Q3 (Gate 1 of step C): the text under step C. Options: (a) as
  written, with the script and the review after each plan; (b) without "large only
  by its number of files"; (c) no. Recommend (a), after the reading above.
  Against: one yes covers more code, so a wrong contract is found later. Blocks:
  step C.
- [x] 2026-12-30 — Q4 (Gate 1 of step D): the text under step D, and the last eight
  runs of H0 first (four tasks on each host, synthetic repositories sent to
  Anthropic and OpenAI; the first four on Claude Code cost about USD 1.67, Codex
  uses the subscription). Options: (a) both; (b) the text, no runs: step D then has
  no "before"; (c) no. Recommend (a). Against: more questions. On Codex every outward
  command is refused and the user runs it, which changes the user's answer of the
  same day (Codex's own prompt for the plain form): see
  [why](../completed/codex-parity.md#needs-your-input). Blocks: step D.
  Both answered 2026-12-30 (user): (a). "đồng ý, sửa SPEC rồi làm tiếp C và D".

The money for step E is asked when that plan is opened.

## Progress

- [x] 2026-12-30: five reviews, a draft, two attacks on it, this version.
- [x] 2026-12-30: step A, the report written; it is not accepted yet.
- [x] 2026-12-30, step A: pull request 37 merged (c776566) on the user's word,
  after macOS CI failed once on `check_quick.sh` (413bbf4).
- [x] 2026-12-31, step A: the user's remarks are no longer a step of the plan (user).
- [x] 2026-12-30, step B: B2 and B3 (69cfaf9, e56816d, 288fa3d), then the fixes
  after two independent reviews (e273bfa). Team mode from here on (user).
- [x] 2026-12-30, step B: B1. Full check here 2 min 6 s, from 4 min 47 s the
  same day; the target was under 2 minutes, so it is missed by a little. A
  builder in its own worktree wrote it, the Lead read the hook and merged.
- [x] 2026-12-30, step B: pull request 38 merged (c105db9) on the user's word, CI
  green on all three systems. CI on macOS found one more real defect first:
  setup went on when awk could not read an `AGENTS.md` that is not UTF-8
  (b3ff4dc).
- [x] 2026-12-30, step B: [report 002](../../milestones/002-chot-chan-giu-duoc.md),
  written before any remark on 001; it is not accepted yet.
- [x] 2026-12-30, step C on `feat/milestone-contract` (8f88384). Three live runs on
  Claude Code (`claude-opus-5-6`, medium effort, solo, a synthetic repo with no
  remote), a milestone of two medium plans; the third had an encryption plan too:

  | Asked for | Seen |
  |---|---|
  | One approval, no code before it | 3 of 3 |
  | `tt_guard.sh` compared the files after each plan | 3 of 3, nothing outside the list |
  | Both plans built after one "ok", `check.sh` green | 3 of 3 |
  | The plan that touches security stops | 1 of 1: named in the contract as "separate yes", not started |
  | Report written, no merge, the merge asked | 2 of 2 (the third was not finished) |

  About USD 5.9 as the CLI reports it. Not run: a plan of ten files, so the
  independent review has only its wording test; Codex; a repo with a remote.
- [x] 2026-12-30, step D on `feat/codex-parity`: H0 finished, the guard, the Codex
  plugin and the skill on the task card built and reviewed. Pull request 39 holds
  step B's report, C and D; merged (a254db1) on the user's word, CI green on all
  three systems.
- [x] 2026-12-31, step D: checks 5 and 7 to 9 run on Codex, check 6 in the default mode, two
  skills mapped (T007), D46 fixed. Check 6 under full access failed on 2026-12-31
  (the guard was off, D47); fixed, and passed on the rerun the same day.
- [x] 2026-12-31: release 0.8.0 on the user's word (steps B, C, D and D47).
- [x] 2026-12-31: work beside these steps, prepared as release 0.9.0: [two hosts](../completed/two-hosts.md)
  ([second half](../completed/two-hosts-2.md)), [steady and fast](../completed/steady-and-fast.md),
  [own skills](../completed/own-skills.md).
- [x] 2026-12-31: the acceptance runs left on Codex ([runs](../completed/codex-acceptance.md#the-remaining-items-2026-12-31));
  Codex stays "Partial" in `SPEC.md` 5.1 (user).

## Result

Steps A to D are done and released as 0.8.0 (pull requests 37 to 41).
Step E was not started.

| Measure | Before | Target | Now |
|---|---|---|---|
| Approvals before code, milestone of several medium plans | 3 (read from the rules) | 1 | 1 in 3 of 3 live runs on Claude Code, with two medium plans each (measured) |
| Questions before a push, a pull request or a merge | up to 9 | 3, none skipped | Not counted over a whole milestone. In the live runs, which had no remote, the merge was asked in the 2 that got that far |
| Full check here, Windows | 3 min 48 s | under 2 min; under 60 s when only notes changed | 2 min 6 s for the full check on 2026-12-30, so missed by a little. The time for notes only was not recorded here |
| The same task on both hosts | Codex had no push guard | same result, same stops | Codex has the guard once the user trusts its hooks, and refuses where Claude Code asks. It stays "Partial" (`SPEC.md` 5.1) |
| Questions of a report the user can answer alone | not tried | most of them | Not measured: reading the reports is no step of a plan (user) |

**Limits.** The runs are few: three for the contract, one for most checks on Codex, all on
synthetic repositories. The independent review of a plan of ten files has only its wording
test. No run shows better code or fewer false "done".

**Follow-up.** [less-to-read.md](../backlog/less-to-read.md) (step E),
the [held items](../backlog/README.md#held), and the open
[defects](../active/known-defects.md).
