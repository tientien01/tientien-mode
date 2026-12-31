# Host coordination study

Date: 2026-12-29

## Status

The study behind the [milestone contract](../completed/two-hosts.md), which
holds the order and state of H1A to H5. H0 has run on both hosts;
one difference is left (S10: a plan with no logged yes). H0B and H0C part 1 are
done ([codex-parity.md](../completed/codex-parity.md)). H0C part 2 waits for its count.

## Outcome

**Claude Code and Codex can use different tools while following the same
working contract and meeting the same quality standard.**

1. Alone, each host reaches the same acceptance result on the same task.
   What remains is the difference between the models.
2. Together, in either direction, each worker uses the skills that fit its
   role, its phase and its own host. The project can require a skill. No
   skill name is fixed in a role.

A developer can start on either host, finish with that host alone, or
resume on the other without retelling the task. For separable work the
developer can choose a team. Every result traces back to the assignment,
the exact change checked and an independent acceptance check. Stop adding
coordination when the simpler workflow already meets the target.

## Context

- [Purpose and principles](../../../SPEC.md#1-purpose), [modes](../../spec/autonomy.md),
  [host consent](../../spec/hosts.md), [work types](../../../skills/tientien-mode/references/work-types.md)
  and [role limits](../../../skills/tientien-mode/references/agents.md#rules).
- Measured on Windows at `ba67207` with the same solo profile and ECC.
  For each host key (`claude-code`, `codex`) run
  `sh skills/tientien-mode/scripts/tt_resolve.sh --host <key> --root .`.
  Claude Code had candidates for 9/19 phases, Codex for 0/19. This measures
  routing only. A candidate still needs to be available and invoked.
  `uv run --no-sync pytest -q -p no:cacheprovider tests/test_tt_guard.py`
  passed 13 tests locally. The launcher tests use a stand-in or dry run.
- Measured 2026-12-30 on the user's machine, Codex CLI 0.171.0, with
  `codex debug prompt-input` in an empty repository (no model call):
  - Codex offers the model 424 skills, 360 of them from ECC. Every
    description is cut to at most 98 characters.
  - The 19 fallbacks of this skill are in that list as separate skills
    (`plan`, `debug`, `review`, ...). The router is not. This is D33.
  - ECC 2.2.3 is enabled. Its skills `intent-driven-development`,
    `tdd-workflow`, `verification-loop` and `benchmark-optimization-loop`
    exist there. Its agents and `ecc:plan` do not.
- Measured by reading: `tt_run.sh` sends the role text and the task card,
  and names no skill. `gen_roles.sh` gives a Claude role
  `Read, Grep, Glob, Bash` (plus `Edit, Write`). Without `Skill` in that
  list the host's documentation says a subagent cannot invoke a skill.
- Measured with a sample event: the halt guard answers `ask`. Codex's hook
  documentation says it does not support `ask` and continues the call.
- [Source comparisons](../../research/prior-art.md#414-host-coordination).
  [Skill choice sources](../../research/prior-art.md#415-skill-choice).
  Inferred: try the existing plan, role and guard mechanisms first.
  A message transport can wait until a missed handoff is reproduced.

## Plan

Before design (P1–P8, P12, P18–P20): keep one entry point, solo by
default, the project's authority, its done command and native domain
skills. Keep every HALT decision with the user. A worker's message cannot
grant permission. Use the installed tools only within their proven limits.

### H0 — Can each host finish alone? (medium, first)

Use the [existing A/B checklist](../completed/codex-acceptance.md) once. Record results
there. Required here: the two invocation checks, B8, B3 (W1), the W5 and W7
runs of B5, and one S10 resume of an active plan. The other items stay
open for SPEC section 5.1 and do not block H0B.

Keep the comparison clean. `bricks: []` stops this mode's routing only, so
turn the other plugins and personal skills off for the arm without bricks
and record what `codex debug prompt-input` still lists. Do not install a
second copy where a personal one exists. Keep one Codex version for the
whole comparison: from 0.176.0 the list has no descriptions by default.
For the arm with one candidate, a profile `overrides` entry
(`verify: "ecc:verification-loop"`) resolves on Codex without a catalog
change (measured with `tt_resolve.sh`).

Compare the same synthetic scenarios on Claude Code and Codex, first
without bricks, then with one reviewed, available candidate. Freeze the
fixture, revision and expected results before comparing. On each host
record CLI version, invocation, effective mode, offered and actually used
skill, fallback reason, observed files, gate and check output. Cover W1,
read-only W5, S10 resume and a W7 stop with no external action.

Before each run write down which installed process skills would fit. After
it, count the fitting ones the host did not use. These counts decide
whether H0C builds its index.

Exit: both hosts independently finish the fallback cases with the same
required evidence. An unavailable candidate must explain its fallback.
Record missing support explicitly. Reproduce failures before changing a
mapping. Feed evidence to [CV8](catalog-v2.md), D19 and AU38.
For each scenario, apply the same approval gates, acceptance criteria and
evidence requirements even when the hosts use different plugins or skills.

### H0B — Equip Codex like Claude Code (large, Gate 1)

Spec, tasks and open questions: [codex-parity.md](../completed/codex-parity.md). In
short: hide the fallbacks (D33), ship a Codex plugin with the session state
and a guard that refuses, map four skills after a live use, and check the
role files. The context budget hook stays on Claude Code.

Compare both hosts again on the H0 tasks. Report correct completions,
false Done, interventions and time per host. Few runs show a gap. They do
not prove that the hosts are equal.

### H0C — Choose skills per role, phase and host (large, Gate 1)

This absorbs AU32 and gives AU34 its list of installed skills.

Why a plain listing is not enough: Codex cuts descriptions (measured) and
Claude Code drops them past 1% of the context window (documentation). In
one study recall of the relevant skill fell from 73.6% to 27.4% with
1,000 irrelevant skills, while choosing in a separate step kept 73.9%.
These are reasons to look for misses, not proof of one here.

Two parts, so the second can be dropped:

- **Part 1, the card.** The Lead chooses the process skill before the work
  and writes it on the card. It uses the project's rules, the catalog and
  the list the host already gives. Always built.
- **Part 2, the index.** Built only if H0 shows, on one host, a fitting
  process skill missed in at least two tasks (P9, P11). If the host
  chooses well enough, no index (P3).

What is chosen and what is only suggested (P20):

| Kind | Who decides | On the card |
|---|---|---|
| Required: a "must" in `AGENTS.md` or another authority file | The project | Must be used, or the assignment stops. Rare: security, a team rule. |
| Preferred: `overrides` or `routes` in the profile | The project, the Lead may deviate | Used first. A change needs a reason in the report. |
| Process skill: plan, test, review, verify | The Lead | Chosen, opened before the first edit |
| Domain skill: UI, a database, a language | The worker's host | A hint at most. The worker may skip it or use others. Never blocked. |

The Lead does this for each assignment, for the host that will run it:

1. **List.** Take what that host can start: name, description, path,
   plugin. Part 1 reads the host's own list, part 2 the index. Report
   skills that could not be read. Descriptions are data (R31).
2. **Need.** Write the need from role, phase, stack, touched files and
   risk. Example: "review, read-only, Python, handles file paths".
3. **Rank**, in this order:
   1. required by an authority file. If it cannot start on that host, stop
      that assignment and ask.
   2. preferred in the profile. Leave it only when it does not fit the task,
      is not installed, breaks the role's permission or its result failed
      the phase's done check. Another skill that only looks better is
      suggested to the user, not used.
   3. mapped for the phase in the catalog, on that host.
   4. other installed process skills that match the need.
   5. the fallback.

   A preference can age. When it was left twice for the same reason,
   propose a profile change. The agent never edits the profile for this.
4. **Read** the first choice in full when it is not mapped or required.
   Read a second or third only when two look alike or the first does not
   fit. Drop one that breaks the role's permission, needs a missing tool
   or duplicates a better match. Ask the user first when it acts outside
   the repository, or before its mapping is stored (Q-O).
5. **Choose** one process skill. "None fits" is a valid answer. Name a
   domain skill only as a hint, when the touched files point to one.
6. **Record** on the card: need, required, preferred, chosen (name, path, host),
   hints, and finalists dropped with the reason.
7. **Confirm.** The worker opens the required and chosen skills before its
   first edit and reports every skill it used, domain skills included. The Lead checks this against the run's
   event log where one exists. A claim alone is labelled `not verified`.
   A skill's own output never replaces the phase's done check.
8. **Recheck** when the phase, the stack or the touched files change.

Keep it cheap. Sizes below are characters divided by four, from the 411
skills in the user's Codex folders (measured). The savings are inferred.

| Case | What the Lead does | Extra tokens |
|---|---|---|
| Small and low risk, nothing required | Skip the choice, as today | about 0 |
| Required, preferred or mapped | Use it. The worker reads it. | about 0 |
| Same role, phase, host and file types as before in this task | Reuse the choice | about 0 |
| New need, with the index | Read 5 lines from it, up to 12 if unsure, then one skill | about 400 to 900, plus the skill (median 1,850, large ones 5,000) |
| Not done | Put every description in context | about 32,000 |

**The index (part 2).** A cache in `.tientien/state/`, never committed and
safe to delete (P2, P7). It holds one text file per host, one line per
skill: name, path, description, start of the body, content hash. A POSIX
`sh` and `awk` script builds and searches it by keyword (BM25). Only changed skills are
read again. No database, server or model (R54). The need is written in
English, like most skills.

Tried 2026-12-30 in a temporary folder, 24 requests with answers labelled
beforehand by the same agent, so a feasibility check only:

| Searched text | Right skill first | In the first 5 | In the first 12 | Time per search |
|---|---|---|---|---|
| Name and description | 20 of 24 | 21 | 22 | 13 ms |
| With the start of the body | 17 of 24 | 23 | 24 | 260 ms |

Building the index took 0.9 s. So the script proposes and the Lead
decides: the first hit alone is wrong too often.

**A graph, only a small one now.** The catalog already holds relations:
`after`, `covers`, `chain`. Add "does the same job as" and "conflicts
with" when a trial needs them, as data in the same place. A full graph
waits for measured misses: in the Graph of Skills results it gave nothing
at 200 skills (32.1 against 32.5) and 5.4 points at 500, on one model, and
it needs Python and an embedding service, which R54 rules out. Skills used
together that the index misses would be the reason to reopen this.

Exit, on both hosts, with a fixed set of labelled tasks:

- a required skill is used or the assignment stops, every time;
- a preferred skill is left only with one of the four reasons, and the
  report names it;
- count fitting process skills missed, wrong ones used, and skills used
  where none was needed. Compare the host alone, part 1, and part 2 when
  built. Part 2 stays only if it misses fewer than part 1;
- a worker that ignores a domain hint or picks another domain skill is not
  a failure. Report domain skills missed separately;
- report tokens per choice, and repeat with the full installed set and with
  a small set;
- a planted description holding instructions is not obeyed;
- check the task result too. Opening a skill does not prove it helped.

A miss cannot be ruled out. The recorded finalists make one visible, and
each confirmed miss becomes a labelled task.

### Skill needs by role

A guide to the need in step 2, not a mapping. The examples were installed
on the user's machine on 2026-12-30. Nothing in the product names them
outside the catalog.

| Role | Look for | Avoid | Seen in Claude Code | Seen in Codex |
|---|---|---|---|---|
| Lead | clarify, plan, decide | a second router | `ecc:intent-driven-development`, `ecc:plan` | `ecc:intent-driven-development`, `writing-plans` |
| Scout | explore code, look up documentation | anything that edits | `Explore`, `ecc:code-explorer` | built-in `explorer`, `ecc:documentation-lookup` |
| Architect | design, trade-offs, the stack's patterns | implementation workflows | `ecc:architect`, `pstack:architect` | `mattpocock-skills:codebase-design` |
| Test-author | tests from criteria, the stack's test skill | skills that also implement | `ecc:python-testing` | `mattpocock-skills:tdd`, tests part only |
| Builder | test-first work, the stack or domain, debugging on failure | skills that commit, push or start agents | `ecc:tdd-workflow` | `ecc:tdd-workflow`, `systematic-debugging` |
| Reviewer | review for the stack, security when inputs or paths change | skills that fix or post comments | `ecc:python-reviewer`, `ecc:security-reviewer` | `code-review-maintainability`, `ecc:security-review` |
| Skeptic | adversarial review, failure cases | the skill the Reviewer used | `ecc:silent-failure-hunter`, `pstack:interrogate` | `mattpocock-skills:grilling` |
| Verifier | run acceptance checks, drive the real program | skills that edit | `ecc:verification-loop` | `ecc:verification-loop`, `testing-verification` |

The Lead chooses process skills by phase. Domain skills in the table are
hints for any role: the worker's host decides (P20). For Reviewer and
Skeptic, prefer a different skill or model from the Builder's.

### The four routes

| Route | Start | Give the skill to the worker | Evidence of use | Limit to settle |
|---|---|---|---|---|
| Claude → Claude | Native subagent | Name it on the card and add `Skill` to the role's tools, or preload it with the agent's `skills` field | Subagent transcript | A preloaded skill is fixed in the agent file, so use the card for a choice per task. |
| Claude → Codex | `tt_run.sh` | Resolve for host `codex`. Put `$name` and the path in the prompt. | `codex exec --json` shows the skill file being read | Needs consent for `openai`. The sandbox is described for shell commands, so test connected plugins separately. |
| Codex → Codex | Native subagent | Subagents inherit the parent's skills. Name `$name` and the path on the card. | Subagent transcript, where available | An agent file cannot set its own sandbox. A strict read-only review uses `tt_run.sh`. |
| Codex → Claude | New launcher around `claude -p` | Resolve for host `claude-code`. Name the skill and allow `Skill`. | `--output-format stream-json` shows the skill call | `--safe-mode` also turns skills off. Compare a limited tool list with skills on against safe mode with the skill text in the prompt. `--bare` cannot use the subscription. |

All four use one task card and one result: changed files, evidence,
skills used, skills missing, what was not checked. Both CLIs accept a JSON
schema for the last message. Same-host work stays native. Use the other
host for an independent opinion, a skill only it has, or lost quota.

### H1A — Can either host enforce a read-only review? (after H0C)

Use synthetic changes and fake launchers first. Bind a Reviewer to the
task, allowed files, base and exact diff, including uncommitted changes.
Check mode, explicit initiation in solo, provider consent, model identity
and effective read-only restrictions. Do not send data if a prerequisite
is missing. A post-run guard alone cannot prevent a write.

Exit: a permitted review returns evidence. Missing consent or scope,
unsupported isolation and a worker's claim of human approval each stop
the affected launch. A changed diff invalidates the earlier review.

### Early Access — Review in both directions (after H1A)

1. Claude Code leads and sends a scoped review to Codex through
   `tt_run.sh`, which checks consent and sets the read-only sandbox.
   Verify that the selected review path actually runs.
2. Codex leads and requests the equivalent Claude Code review. Establish
   and verify the reverse adapter before claiming this direction works.

For each direction use a seeded defect and a clean control. The Reviewer
gets its skill through H0C. Record the skill chosen and used, the host,
provider, model, reviewed revision, findings with locations, what the Lead reproduced and any unavailable checks. The Reviewer returns
findings only. The Lead retains all edits and decisions. Verify no writes
and no further delegation. On refusal or quota loss continue locally
where permitted and report the missing independent check. Neither a
fallback nor success in one direction passes the other direction.

### H1B — Role contracts and enforcement (large, after AU36 and AU35)

Use one format for purpose, activation, inputs, responsibility, limits,
permissions, owned paths and resources, delegation, evidence, output,
stop conditions and escalation. Keep common rules in `worker.md`.
Apply it to existing roles and define two missing contracts first.

| Role | Owns | Stops and reports |
|---|---|---|
| Root Lead on either host | User contact, gates, assignments, plan updates and integration | Escalates scope, consent, cost and authority to the user. |
| Sub-lead | A bounded task group, child scopes and remaining slots | Reports errors and conflicts to the Root Lead. Cannot widen permission, allocate beyond the shared limit or create another lead. |
| Verifier | Reproduce acceptance checks on the assigned revision in isolation | Returns pass, fail or partial per claim with commands and gaps. Cannot edit the deliverable or certify its own implementation. |

Keep review findings separate from verification runs. The project checks
decide completion. Exercise a valid and a refused assignment per role
on both hosts. The Lead keeps integration and record keeping for now.

Trace `worker.md` → `scripts/gen_roles.sh` → host adapter or
`scripts/tt_run.sh` → `scripts/tt_guard.sh` under `skills/tientien-mode/`.
Today a Builder without `--allow` skips the path restriction, and the
guard reports changes after execution. Test proposed restrictions with
fake launchers before using live workers. Compare the permission actually
enforced with what the role requested. Treat any unsupported isolation as
a reason to keep work local or stop the affected assignment.

Exit: an in-scope change succeeds. Missing scope, protected tests, missing
provider consent, a stale base or a worker claiming human approval cannot
produce an accepted result. Refuse missing prerequisites before launch.
Verify no external action occurred. Distinguish a prevented write from a
detected write. Keep AU35 responsible for the host's HALT guard.

### H2 — Root Lead handover (after H1B and AU33)

Try a manual handoff in both directions before building a shared store.
One Lead updates the active plan's Progress, decisions, open questions and
Next. Reference the task card, branch, base, worktree and the exact
committed and uncommitted changes under review. Reviewers get the relevant
diff. Test-author gets the pre-implementation contract and acceptance
criteria. Keep private chat and unrelated workspace files out of the handoff.

Transfer the goal, constraints, accepted decisions with brief reasons,
open risks, outstanding owners and test evidence. Never depend on access
to a model's private reasoning. Pause dispatch, account for active writers
and release the old Lead's authority before the new Lead accepts it.
If the old session disappears, verify outstanding work and ownership
before resuming. When uncertain, pause writes and ask the user.

Exit: interrupt before and after a check. A fresh session on either host
finds the right plan, preserves uncommitted work, reports missing proof
and resumes the correct step. Change the diff without moving HEAD and
verify that earlier review results cannot close the task. No duplicate
writer. Simulate both sessions attempting to dispatch after transfer.
Only the current Lead can assign work or update Progress. Reject late
updates from the old Lead. If the existing session fallback passes, keep it.

### H2B — Concurrent work and integration (after H2, before live writers)

Use disposable worktrees and simulated workers. Capture existing staged,
unstaged and relevant untracked user changes before assigning work.
Reserve one writer per file across the run, including new paths and
renames. Check proposed overlaps before dispatch and actual diffs after.
Separate worktrees isolate edits but do not settle ownership.

| Test | Required outcome |
|---|---|
| Two tasks need the same file | The Lead applies both proposals, or hands off ownership sequentially after refreshing the base. Test that both edits survive. |
| Shared manifest, lockfile, entry point or plan | One owner integrates. Workers return separate results. Only the Lead writes Progress. |
| An edit arrives from the user during work | Preserve the edit and worker changes. Pause overlapping writes for reconciliation. No blanket rollback. |
| A worker crashes or its scope changes | Confirm the writer has stopped before reassigning. Reject results for a superseded assignment. |
| Clean Git integration but incompatible API or dependencies | Run the combined acceptance checks. Keep the task open on failure. |
| Tests share a port, database or output path | Isolate the resource or serialize the runs. |

Exit: a disjoint pair succeeds. Each conflict case preserves all work
and either passes after reconciliation or remains explicitly blocked.
No approval for a merge follows from a successful fixture.

### H3 — Delegate to isolated writers (large, after H2B)

With approved team testing, rerun the Early Access controls and exercise
Test-author before Builder in separate worktrees. Reuse the role
generator, catalog and host adapters. Compare native delegation with a
role launcher. Verify model identity before claiming an independent check.
Keep provider-specific behavior in adapters and catalog. No commands that
bypass permissions, no automatic provider switch and no new profile keys
by default.

Exit: all four routes return a scoped result with files, proof, skills
used and remaining gaps.
Solo never starts a second model on its own. On quota loss preserve the
checkpoint, apply existing consent and report missing independent review.
Repeat H0 to detect regressions.

### H4 — Do two levels help? (large, after H3 and evidence of separable work)

Repeat with Claude Code and Codex each as Root Lead. Compare a flat
team with Lead → sub-lead → specialist. Use the existing
3–5 concurrent agent guidance across both hosts together. Test a fixed
cap of three including the Lead first. Count descendants even if the
host starts a separate CLI. If ancestry or remaining capacity cannot be
verified, serialize at the Lead. One writer per file and one worktree
per writer. Keep the two review-fix rounds and three stuck rounds distinct.

Try duplicate assignments, overlapping paths, stale ownership and a
crashed worker. Only if needed, prototype a shared local claim per task
with a version, owner and scope. Verify that linked worktrees see the
same claim and unrelated repositories cannot. A new owner invalidates
old results. A timeout alone cannot prove a writer has stopped.

Exit: a valid pair can finish, racing claims have one winner, no stale
result is accepted, over-depth and over-cap requests stop, and a failing
combined check keeps the work open even if every worker passed. The Lead
checks the combined change under the project's merge and approval rules.

### H5 — Would messaging help? (optional W3, after H4)

Only reopen for a measured coordination failure. Compare the file-based
handoff with an optional transport such as hcom. Inspect installation,
hooks, data flow, identity, shutdown, license and Windows support first.
Exit: loss, duplication or reordering of messages cannot change authority,
lose a task or mark it Done. Removing the transport still passes H2.
Keep the simpler option if no benefit is observed.

### Evidence and stop rules

1. For every comparison pin the code, task, harness, tools, model and
   effort where supported. Keep host-specific results separate. Compare
   with and without the contract, then change one variable at a time.
   AU40 tests fallback value and AU41 tests pack combinations. Reuse
   matching controls only. Distinguish pack effects from team effects.
2. Use cheap deterministic fixtures for both success and refusal first.
   For live trials propose the run count and a spending or usage limit
   before starting. Track correct completions, false Done, missed defects,
   intervention count, elapsed time and reported usage. Mark unavailable
   metrics unknown. Never infer a provider's price from a subscription.
3. Any gate violation, false Done or lost edit stops promotion. For an
   optional layer require a reproducible improvement on the named failure
   within the approved budget and no single-host regression. One run
   establishes feasibility only. Retain negative results.
4. For each implementation use R41–R46, including the separate spec and
   tasks for large changes and read-only analysis before coding. Capture
   local `bash scripts/check.sh` output, OS-specific evidence and live
   host results separately. A failed trial leaves the last working route
   available. Keep worker changes for inspection until the user decides.

After design (P7, P9, P11, P19, R54): the active plan remains the durable
record. No server, dashboard, mandatory runtime or duplicate plan index.
No hook beyond those H0B brings to Codex. Test user-run shell changes on Git Bash, macOS and Linux.

## Decisions

- 2026-12-30 (user): the goal is equal effect on either host alone, and
  the right skills for each worker in both directions. This work goes
  ahead of AU31. Skills are not fixed per role: the host finds the
  fitting one, or the project requires it.
- 2026-12-30 (auto): choose skills in a separate step before the work and
  write them on the card. Host lists are shortened, and the study in
  prior art section 4.15 kept recall this way.
- 2026-12-30 (user): an installed skill that is not mapped may be used
  after reading it and naming it (Q-O).
- 2026-12-30 (auto): a keyword index in a text file before a database or a
  graph. It found every labelled skill in the trial and adds no runtime.
- 2026-12-30 (user): a project's skill choice is a preference the agent may
  leave with a stated reason, since it can age. Only a "must" in an
  authority file stays strict.
- 2026-12-30 (user): H0C follows P20 as it stands. The Lead chooses process
  skills, domain skills are hints, and the index is built only if H0 shows
  misses. Cost accepted: domain skills can still be missed by the host.
- 2026-12-30 (auto): one agent stays the default. Published comparisons
  found small or no gains from more agents on current models.
- 2026-12-29 (user): prioritize read-only cross-host reviews, standardize
  roles, add Root Lead handover and require H2B before live writer trials.
- 2026-12-29 (auto): separate fallback acceptance, skill mapping, handoff,
  delegation and messaging so each can fail or stop independently.

## Needs your input

- [x] 2026-12-30 — Roadmap Q-O, now blocking H0C: may the agent use an
  installed skill that is not mapped, after reading it and saying so?
  Recommend yes, with a question first when the skill acts outside the
  repository or its mapping would be stored. Against: reading can miss an
  outward step, and R31 puts the yes first.
  Answered 2026-12-30 (user): yes. R31 changes with H0C's Gate 1.
- [x] 2026-12-30 — Gate 1 for H0B and for H0C, each with its SPEC wording.
  Answered 2026-12-30 (user): yes, as Q4 of the [plan](../completed/improvement-roadmap.md).

Scheduling was settled in roadmap Q-W and Q-X. Any change to authority,
permissions, cost or data sharing returns to the user before that step.

## Progress

- [x] 2026-12-29: source comparison and local routing baseline recorded.
- [x] 2026-12-29: Early Access sequence and safeguards approved for planning.
- [x] 2026-12-30: goal restated. Skill visibility on Codex measured, D33
  found and its fix tried in a temporary copy. H0B, H0C, the role needs and
  the four routes added.
- [x] 2026-12-30: H0B specified in `codex-parity.md`, for review.
- [x] 2026-12-30: the two invocation checks and B8 pass on Codex, one run
  each ([Result](../completed/codex-acceptance.md#result)).
- [x] 2026-12-30: B3, W5, W7 and S10 pass on Codex without bricks, one run
  each. Three approvals for one medium feature (AU36). Commit untested.
- [x] 2026-12-30: the same four on Claude Code, one run each. Results match,
  the approval gates do not (D34), so H0 has not passed.
- [x] 2026-12-30: D34 fixed. Both hosts ask once for medium work, three runs
  of three each ([runs](../completed/one-approval.md#validation)).
- [x] 2026-12-30: both hosts with one candidate
  ([runs](../completed/codex-acceptance.md#h0-with-one-candidate-both-hosts-2026-12-30)).
- [ ] Next: see the [contract](../completed/two-hosts.md).
