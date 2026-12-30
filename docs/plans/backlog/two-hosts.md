# Milestone contract: Claude Code and Codex work together

Date: 2026-12-31

## Status

Waiting for the user's yes (Q1). Then this file moves to `../active/`. It turns
the [host coordination study](host-coordination.md) into work; the study keeps
the reasons and the detailed cases. Size: large. Risk: high (code goes to a
second provider, sandboxes, authority text).

## Outcome

On either host the user can have the other one review a change, can stop on one
and go on with the other, and can let both write code without losing an edit.
Whatever is not built is closed with a measured reason.

**Non-goals:** a server, a dashboard or a chat between agents; a third vendor;
a claim that two models are better than one; full access for any agent; a
release (asked separately).

**Done when**

1. In both directions a review started by the Lead finds the seeded defect, stays
   quiet about it on the clean copy, changes no file, and names model and change.
2. Missing consent, a changed diff and a worker claiming the user's approval are
   each refused or marked invalid, by a test.
3. Work stopped on one host is finished on the other from the files alone, both ways.
4. Two writers on separate files both land; on the same file no edit is lost.
5. H0C part 2, H4 and H5 each have a recorded number and a decision.
6. `bash scripts/check.sh` passes, CI is green after a push the user allowed, and
   `docs/milestones/003-*.md` is written.

## What exists today

| Fact | Label |
|---|---|
| `tt_run.sh` starts a role on Codex, with sandbox, consent check and guard | measured, dry run and tests with a stand-in |
| No recorded live run of `tt_run.sh` was found | measured, by search |
| A read-only role runs in the repository itself, so it can open files git ignores | inferred from the script |
| Nothing starts Claude from Codex | measured, by search |
| Codex here is 0.180.0; most results are from 0.171.0 and 0.172.0 | measured |
| This repository is public, so its committed code is no secret | measured |
| Codex's sandbox may block the network or the login Claude needs | guess; plan 1b starts with it |

## Plan

Four waves in this order. The yes to this file covers 1a, 1b and 2a. Plans 2b,
3a and 3b change permissions, and R30 opens Gate 1 again for those, whatever this
contract says. Each is asked once, with its exact text, files and run limit, after
the wave before it gave numbers. Wave 4 builds nothing without a new yes.

### Wave 1 — Review in both directions (H1A, Early Access)

**1a. Claude leads, Codex reviews.**

- Consent for `openai` in this repository's profile; Reviewer and Skeptic to `other`.
- A read-only role gets a throwaway copy, as the Skeptic does now. The copy never
  holds ignored files or `.env*`.
- The launcher writes a receipt in `.tientien/state/`: role, model, base commit, hash
  of the change. A check says `stale` when the change differs now.
- In solo the launcher prints that a second model runs only when the user asked.

Files: `S/scripts/tt_run.sh`, `S/scripts/gen_roles.sh`, `S/scripts/tt_check.sh`,
`S/adapters/second-model/openai.md`, `S/references/agents.md`,
`S/templates/profile.yaml`, `S/roles/reviewer.md`, `S/roles/skeptic.md`,
`.tientien/profile.yaml`, `scripts/doctor.py`, `tests/`, `evals/`, `GLOSSARY.md`,
`CHANGELOG.md`, and the authority text below. (`S/` is `skills/tientien-mode/`.)

**1b. Codex leads, Claude reviews.** First a probe: can Codex start `claude -p`
when the user approves that one command? If it only works with full access, stop
and report; no sandbox is loosened to make it pass.

- `tt_run.sh` learns the runtime `claude`: only `Read`, `Grep` and `Glob`, no shell,
  no edit, no plugins, no connected tools, in the throwaway copy, with a budget per
  run. The launcher puts the diff in the prompt, since the reviewer has no `git`.
- An adapter for `anthropic` as a second model; the catalog names the runtime.

Files: those of 1a, `S/catalog/bricks.yaml`, `S/adapters/second-model/anthropic.md`
(new), `S/adapters/hosts/codex.md`, `S/adapters/hosts/claude-code.md`.

**Runs.** Same small synthetic repository, one seeded defect and one clean copy, two
runs each per direction; then one real diff of this repository each way. Limit: 18
Codex sessions and 10 Claude sessions, each Claude session capped at USD 1 as the CLI
counts it. A refusal is tested with stand-ins and costs nothing.

### Wave 2 — Change host in the middle (H2, H1B)

**2a. Handover (medium).** Try it by hand first: stop before and after a check,
continue on the other host, both ways, with an uncommitted change present. Only what
fails is fixed. From AU33 only this: the plan names its branch, so a resume with two
active plans picks the right one.

Files: `S/fallbacks/session/FALLBACK.md`, `S/templates/plan.md`,
`S/hooks/scripts/tt_hook.sh` (the session state only), `tests/`, `evals/`,
`CHANGELOG.md`. Limit: 8 sessions on each host.

**2b. Role contracts (own Gate 1).** Add Verifier and Sub-lead; a writer without
`--allow` is refused; a refused and an accepted assignment per role on both hosts.
AU36 (a shorter router) is not needed first: 2b does not touch the router.

### Wave 3 — Both write code (H2B, H3; own Gate 1 each)

**3a. No lost edits.** The six conflict cases of the study with simulated workers: one
writer per file, checked before the start and on the real diff.

**3b. Live writers.** Test-author on one host, Builder on the other, each in its own
worktree, on two small synthetic tasks. The Lead merges into the feature branch. Not
started until 3a passes.

### Wave 4 — Measure, then decide (H0C part 2, H4, H5)

| Piece | Built only when | Otherwise |
|---|---|---|
| Skill index | Two fitting skills missed although the card names the skill, on Codex 0.180.0 | Closed: the card is enough |
| Lead, sub-lead, specialist | In wave 3 the Lead was the bottleneck in both tasks | Closed: a flat team |
| Messages between agents | A handover through files lost something in waves 2 or 3 | Closed: files are enough |

The skill count uses the sessions of waves 1 to 3, plus at most 4 on Codex.

### After every plan

The guard compares changed files with the list; an independent review reads the diff
(after 1a by the other vendor); the done command passes; one commit per logical step.
At most two review-fix rounds.

## Text to approve

The only authority text this yes covers. Another word opens Gate 1 again.

- R19, added: "A role in the profile's `roles` may be `other`: the vendor that is not
  the host in use. Without consent or without that vendor the role runs on the host in
  a fresh context, labelled "not cross-vendor checked". A second-model review leaves a
  receipt with the model, the base commit and a hash of the change it read; when the
  change differs, that review no longer counts."
- R35, added: "A role sent to a second provider reads a copy of the change that holds
  no file git ignores and no `.env*` file. This keeps such files out of the copy; it is
  no wall against an absolute path."
- 5.2, new row: "Claude (as second model) | Reviews only, started from Codex through
  `tt_run.sh`; starts only per mode rules and the profile's data consent (R35)". Added
  only after the live runs of 1b pass.

## What the user would notice

| Choice | Chosen here | Instead of |
|---|---|---|
| Who reviews | `other` follows the host in use | A fixed vendor: with Codex as Lead it would review its own work |
| Claude as reviewer | Reads only, cannot run tests | A shell it could write with |
| Consent | In the shared profile, so it holds for everyone who clones this repository | Each person's own setting, which R37 does not allow today |
| Codex starting Claude | Codex asks the user each time | A standing permission |

## What the agent may decide alone

Names, file layout inside the lists above, test design, prompts, wording outside the
authority files, fixes for defects a run shows, and stopping early.

It may use `--dangerously-bypass-hook-trust` and `--approve-for-me` of Codex only in
temporary synthetic repositories, with this checkout's hooks. Never full access.

It stops and asks for: push, pull request, merge, tag, release; a path or a run beyond
the lists; the Gate 1 of 2b, 3a and 3b; a change to the user's own Codex or Claude
settings; a probe that needs a looser sandbox.

## Risks And Recovery

- **Code reaches a provider by mistake.** Synthetic repositories first; consent is
  one line in the profile, and removing it stops every later run. What was sent cannot
  be taken back.
- **Codex cannot start Claude.** 1b ends with that result; direction one, handover and
  wave 3 with Claude as Lead stay possible.
- **Quota runs out.** The runs stop, the plan keeps the state, nothing is retried.
- **No benefit.** A failed wave leaves the last working route as it was.

Not checked by any run here: how it feels in the Codex or VS Code window.

## Decisions

- 2026-12-31 (user): finish the host coordination plan, tested by the agent through
  the command lines, with one contract for four waves. It goes ahead of step E.
- 2026-12-31 (auto): not one yes for everything. R30 opens Gate 1 again for work on
  permissions, so 2b, 3a and 3b are asked when reached.
- 2026-12-31 (auto): handover before role contracts, unlike the study: it needs
  no new permission and is useful alone.

## Needs your input

- [ ] 2026-12-31 — Q1 (Gate 1 of 1a, 1b, 2a): this contract, with the text above,
  consent for `openai` and `anthropic`, and the run limits of 1a, 1b and 2a. Options:
  (a) all; (b) 1a only, the rest after seeing it work; (c) no. Recommend (a): synthetic
  code goes first and each wave can stop alone. Against: 1b may turn out impossible, and
  consent covers uncommitted work too. Blocks: everything.

## Progress

- [x] 2026-12-31: contract drafted.
- [ ] Next: Q1.
