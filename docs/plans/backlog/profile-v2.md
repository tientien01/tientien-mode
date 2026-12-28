# Execution Plan: profile v2 — team and personal layers, fewer dead lines

Date: 2026-12-18

## Status

Backlog, mostly settled 2026-12-28 by
[`profile-minimal.md`](../completed/profile-minimal.md) (Q2, user): PV3, PV4 and
PV6 are dropped, `schema` is optional; only PV2 is left, as AU28 in the
roadmap. Before that: PV1, PV5 and PV7 done 2026-12-22 in
`docs/plans/completed/wave4-subtraction.md` (commits 1092e6f, a82317e);
PV2–PV4 and PV6 wait for the evals; the user starts them. Touches
`templates/profile.yaml`, `scripts/tt_check.sh`, `hooks/scripts/tt_hook.sh`
and `SPEC.md` R37 (schema), so Gate 1 when it opens. Size: large
(authority file, a profile schema change).

## Outcome

The profile a project commits holds only what the whole team shares;
each person's preferences live in a gitignored local layer; the template
carries no line a user's project never reads.

- PV1. `project_terms` leaves the user template; it stays in this repo's
  profile, where `scripts/doctor.py` reads it.
- PV2. A personal layer `.tientien/profile.local.yaml` (gitignored)
  overrides the profile for `language.chat`, `explain_level`, `mode`,
  `context_window`, `context_budget` and `roles`.
- PV3. An optional `quick` command for the inner loop; `done` stays the
  only gate.
- PV4. An optional `private` list of globs never read, beside the built-in
  `.env*`.
- PV5. `roles` lists only the roles that differ from `lead`.
- PV6. Backlog: rename `tests` to `test_paths` with a schema bump.
- PV7. This repo's profile matches the template (it lacks `specs` and
  `stack`).

## Context

- Authority: `SPEC.md` section 2 (team: 2–5 people sharing one repo
  profile), R37 (schema and upgrade), R11, R40 (no host terms in the
  core), R54 (POSIX `sh`), P7, P13.
- Review of 2026-12-18, measured by grep over `skills/`, `scripts/`,
  `tests/`: every key has a reader; `project_terms` is read only by
  `scripts/doctor.py` (this repo's dev tooling); `mode` already has a
  personal override in `.tientien/state/mode`, gitignored, which wins in
  `tt_hook.sh:97-101`; `tests` holds globs for the tests-only role
  (`tt_guard.sh:12`), not a test command; `context_window` is 1,000,000
  here and 200,000 in the template, typed by hand; this repo's done
  command took 3 min 27 s.
- Related: `docs/plans/backlog/docs-scaffold-v2.md` DS4 adds `runbooks`,
  `architecture`, `debt`; land both schema changes in one bump if they
  open together.
- Survey, 2026-12-18 (to `docs/research/prior-art.md` when this plan
  opens):
  - BMAD-METHOD `466d382`, `docs/reference/configuration.md`: team
    config `_bmad/custom/config.toml` (committed) and personal
    `config.user.toml` (gitignored, highest priority); each key labelled
    Team or Personal; models as tiers (`quick`, `standard`, `deep`).
  - Fission-AI/OpenSpec `3a36996`, `docs/customization.md`:
    `openspec/config.yaml` with `schema`, free-text `context`, `rules`
    per artifact, `operations.*.guidance`.
  - buildermethods/agent-os `e892e61`: `config.yml` with `version`,
    `default_profile`.
  - Claude Code: `.claude/settings.json` (team) and
    `settings.local.json` (personal, gitignored); same split.

## Spec

- **PV1 — `project_terms` out of the user template.** Kept in this repo's
  `.tientien/profile.yaml`; `doctor.py` unchanged. `tt_check.sh` does not
  flag it as unknown in either place.
- **PV2 — personal layer.**
  - File: `.tientien/profile.local.yaml`, added to the scaffold's
    `gitignore.lines`.
  - Keys it may set: `language.chat`, `explain_level`, `mode`,
    `context_window`, `context_budget`, `roles`. Any other key there is a
    `tt_check.sh` problem: team keys stay shared.
  - Order: local file, then `.tientien/state/mode` for `mode` (kept for
    compatibility), then the profile, then the defaults.
  - Readers: `tt_hook.sh` (`mode`, `context_window`, `context_budget`),
    the router and `fallbacks/explain` (text), `tt_run.sh` (`roles`).
  - `playbooks/join.md` asks a new teammate for chat language and
    explain level and writes only the local file.
  - Learned from: BMAD team and personal layers; Claude Code settings.
- **PV3 — `quick`.** Optional command for edits inside a task (for
  example lint plus the tests near the change); `done` still runs before
  every commit (Gate 2). Absent: the agent runs `done`. Saves wall time
  and the tokens of long output on each small step.
- **PV4 — `private`.** Globs never read by the agent or a worker, added to
  the built-in `.env*` and credentials rule (`core/principles.md`,
  `worker.md`). Enforced by the guard where the host allows it; text
  only elsewhere, labelled as such.
- **PV5 — `roles` shortened.** Missing role means "as `lead`"; the
  template shows `lead` and one commented example. `gen_roles.sh` and
  `tt_check.sh` accept the short form; the long form stays valid.
- **PV6 — backlog: `tests` → `test_paths`.** Name read as a command today.
  Needs a schema bump and an upgrade line in `tt_check.sh` (R37); take it
  only with another schema change.
- **PV7 — dogfood drift.** Add `specs` and `stack` to this repo's profile
  as the template has them.

Rejected:
- Free-text `context` or `rules` in the profile (OpenSpec): `AGENTS.md`
  and the authority files already hold project rules; a second place
  splits the truth (P7, R11).
- Deriving `context_window` from the model name now: not checked that
  every host's transcript names the model (inferred); revisit after the
  local layer exists, when a wrong value only affects one person.

## Plan

- Principles check before design: R37 kept (schema bump with an upgrade
  message). R54 kept (`sh` readers only). R11, R40 kept (keys name no
  engine or host; `roles` values already live in the profile). P13 kept
  (`data_consent` stays a team key: a person cannot widen it locally).
- Design: `templates/profile.yaml`; `scaffold/gitignore.lines`;
  `scripts/tt_check.sh` (local file, allowed keys, short `roles`);
  `hooks/scripts/tt_hook.sh` (read order); `scripts/gen_roles.sh`,
  `scripts/tt_run.sh`; `playbooks/join.md`, `playbooks/init.md`;
  `core/principles.md`, `worker.md` (`private`, `quick`); tests in
  `tests/test_tt_check.py`, the hook tests, `tests/test_tt_scaffold.py`.

## Tasks

- [ ] T001 Branch; Gate 1; prior-art notes from Context.
- [x] T002 PV1, PV7 (1092e6f, wave 4): template and this repo's profile; `tt_check.sh` test
  for both.
- [ ] T003 PV2: tests first (local overrides profile; a team key in the
  local file is reported; `state/mode` still wins over the profile),
  then `tt_check.sh`, `tt_hook.sh`, `gitignore.lines`, `join.md`.
- [x] T004 PV5 (a82317e, wave 4; `tt_run.sh` reads it through
  `gen_roles.sh runtime`, `tt_check.sh` already accepted a short map): short `roles` in `gen_roles.sh`, `tt_run.sh`, `tt_check.sh`
  with tests for both forms.
- [ ] T005 PV3, PV4: profile keys, `core/principles.md`, `worker.md`,
  guard; `GLOSSARY.md` lines for new terms.
- [ ] T006 SPEC R37 and the decision log if the schema number changes;
  `bash scripts/check.sh`; CHANGELOG line.

## Risks And Recovery

- Two sources for one value confuse a reader: `tt_check.sh` prints the
  effective value and where it came from for each overridden key.
- A teammate's local file hides a team change (for example `roles`):
  the session-state hook names the keys the local file overrides.
- Existing profiles: every new key is optional; old profiles stay valid
  until PV6.

## Unknowns

- U1: does Codex read `.tientien/profile.local.yaml` through the same
  scripts? Expected yes (the scripts are host-free); check in the Codex
  acceptance runs.
- U2: should `roles` be personal at all, or team-only with a personal
  model override? Decide in T004 from the `tt_run.sh` code.

## Decisions

- 2026-12-18 (user): record PV1–PV7 from the profile review; not started.

## Needs your input

- [x] 2026-12-18 — Q1: personal layer file name. Options: (a)
  `.tientien/profile.local.yaml`; (b) `.tientien/state/profile.yaml`
  beside `mode`. Recommend (a): the `.local` suffix says "not shared" the
  way Claude Code and BMAD do. Blocks: T003.
  Answered 2026-12-22 (user): (a) `.tientien/profile.local.yaml`.
- [x] 2026-12-18 — Q2: ship PV1–PV5 together with `docs-scaffold-v2` DS4 as
  one schema change? Recommend yes if both open in the same milestone.
  Blocks: T006.
  Answered 2026-12-22 (user): yes, one schema change if both open in the
  same milestone.

## Progress

- [ ] Gate 1 when the user opens this plan.

## Validation

- Focused proof: `tt_check.sh` and hook tests for each read order and
  each reported problem.
- End-to-end proof: a scratch project with a team profile and a local
  file in another chat language; the session-state hook and the first
  reply use the local language; `git status` shows the local file
  ignored.
- Done command: `bash scripts/check.sh`.

## Result

Written before the plan moves to the completed folder.
