# 0002 Fewer stops, and a report the human can learn from

Date: 2026-12-30

## Status

Accepted 2026-12-30 by the user, with the wording in
[step C of the plan](../plans/completed/improvement-roadmap.md), which replaces
"Text to approve" below. The script that checks a report against git is not built.

## Context

What the user asked for on 2026-12-30:

- A milestone is split into many plans, and the user checks after each one.
  They want to be needed less: only at the moments that matter.
- When a milestone's code is done they want to understand what was done: the
  idea, the code, and the decisions the agents took.
- Each milestone ships a file they can read later: how the agents and
  subagents worked and how the code works. It also keeps their own skill alive.
- Working feature by feature, or plan by plan, stays supported.

Measured the same day, from this repository's session logs and pull requests:

| Fact | Number |
|---|---|
| Time before the user approves (84 approvals, push and merge included) | median 1.9 minutes |
| Last 25 merged pull requests | median 555 added lines, 5 minutes from opened to merged |
| Turns that name `scripts/check.sh`, against turns that do not | median 7.0 and 0.5 minutes |

So many quick approvals already give little understanding. Fewer stops with one
thorough read is a fair trade, if that read really happens.

## Decision drivers

- Balepur et al. 2026 (arXiv 2607.26375, 54 students): with an agent,
  comprehension fell. People who accepted file by file understood more than
  those who auto-accepted, and still less than those who wrote the code.
- Bucinca et al. 2021 (arXiv 2102.09692, N=199): explanations alone do not
  appear to reduce overreliance; designs that make people think do.
- Shen and Tamkin 2026 (arXiv 2601.20245 v3): quiz score 15.4% lower with AI.
- HumanLayer (`wsff.md`) stopped reading code, then had to rewrite. A report
  points into the code; it does not replace it.
- A text rule can fail: D34 held in 1 of 3 runs at first.
- An agent's account of itself is a claim (P14). The report is built from
  records made during the work and checked against git.

## Proposal

### 1. Two units, one loop

| Unit | When the user is asked | What they get at the end |
|---|---|---|
| One change (feature, fix, plan). The default | small: never; medium: once; large: as today | a short receipt in the reply: result, differences from the plan, 3 places to read, how to try it |
| A milestone, when the user names one | once, for its contract | the milestone report |

### 2. The milestone contract

One message, one yes: goal, non-goals, `Done when`, the list of plans in order,
the choices the user would notice, and what the agents may decide alone. Plans
inside it then run one after another without a new approval.

The agent still stops, or parks the question and goes on with other work, for:

- anything outside the contract: scope, behavior the user would notice, a new
  dependency, cost, data;
- a change to an authority file, a public interface or stored data;
- security, secrets, deleting data;
- a plan that turns out large, or a contract that proves wrong;
- two failed fixes and no root cause;
- push, pull request, merge, tag, deploy (HALT, unchanged).

### 3. The milestone report

One file per milestone, `docs/milestones/<NNN>-<name>.md`, in the user's chat
language, committed with the milestone. Readable in 10 to 20 minutes, in this
order:

1. **In one minute**: what works now that did not before, and how to try it.
2. **Before and after**: a diagram of the parts that changed.
3. **How the code works**: one real input followed through the code, step by
   step with `file:line`; then the 3 to 5 pieces of code worth reading, shown
   and explained.
4. **Decisions**: every one, the user's and the agents'. Choice, reason, what was
   rejected, what it costs if wrong, commit, how to undo it. The ones the user
   would most likely question come first.
5. **How the agents worked**: per plan, who did what (role, model), what
   came back, what a review found, what failed and was redone.
6. **Differences from the contract**, and what was not verified.
7. **Check yourself**: 3 to 5 questions about "what happens if", answers folded
   away with `file:line`. One small exercise: a function to rewrite by hand
   against its existing tests.

Sources: the plans' Decisions and Progress, and git. Agents write a record when
they finish, not from memory at the end. A script checks that every commit of
the milestone appears, that every logged decision appears, and that every
cited file and line exists.

### 4. Two kinds of done

`Engineering done`: the checks pass and the report exists. `Accepted`: the
user says so after reading. Only the user sets it. An unread report never blocks
a merge the user asks for; "what next?" names it first.

## Alternatives Considered

- Keep one approval per medium plan inside a milestone (today, D34). Safest on
  scope. It is the interruption the user asks to remove.
- No contract, agents run the whole roadmap. Too little control: a wrong
  goal costs a whole milestone.
- A quiz that blocks the merge. The most disliked design, and easy to click
  through.
- A report written only at the end from the conversation. Cheaper, but the
  conversation of subagents and earlier sessions is gone by then.
- Adopt another tool. GSD (`open-gsd/gsd-core`) has milestones and checks, but
  its pages read here describe checking that the work is right, not teaching the code.
  accountable-review explains one pull request. Both read, not run.

## Text to approve

`SPEC.md` P17 and `docs/spec/spec-flow.md` R30, one sentence each:

> A milestone contract the user approved is the approval for the medium plans
> it lists; a plan that leaves the contract opens Gate 1 again.

`docs/spec/spec-flow.md` R50, added to the loop:

> A milestone ends with a report in the project's milestones folder, built from
> the records of its plans and checked against git. The user, never the
> agent, marks the milestone accepted.

## Consequences

- Easier: long stretches without the user; one place to learn from.
- Harder: a wrong contract is found later. The stop list and the order of plans,
  riskiest first, limit that.
- Cost: agents write records as they go, and the report takes tokens. Not measured.
- D34 stays for work outside a milestone.

How it is tried: write the report for one real milestone first, let the user
read it and say what is missing, then build the template and the script. Kept
only if the user can answer most of its questions without asking the agent
again.
