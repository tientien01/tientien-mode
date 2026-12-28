# Execution Plan: docs scaffold v2 — index, decision record, freshness

Date: 2026-12-18

## Status

Backlog — not started; the user starts it (move to `../active/`). Touches the scaffold
(`SPEC.md` R15), templates and the profile, so Gate 1 when it opens.
Size: large (authority file, scaffold behaviour under test). DS5 is a W3
choice on its own.

## Outcome

The `docs/` folder a user's project gets stays small (grow as you go,
R30), and gains what the surveyed projects show it lacks:

- DS1. A user project's done command checks its docs: links and paths in
  `docs/`, `README.md` and `AGENTS.md` resolve.
- DS2. The decision template records drivers, how the decision is
  confirmed, who approved it, and a `superseded by NNNN` status (S14).
- DS3. The decisions and plans READMEs state the naming rule and hold an
  index table, so an agent reads one file instead of every record.
- DS4. The profile names a default place for runbooks, the architecture
  document and a debt list; nothing is created until it is needed.
- DS5 (backlog, W3). Whether large-feature specs merge into a living spec
  of current behaviour when they ship.

## Context

- Authority: `SPEC.md` R15 (base scaffold), R30 (size tiers), R41
  (artifacts scale with size), R52 (read by index), R54 (no runtime for
  user-run scripts), R28 (a check before prose), P7, P13.
- Files: `skills/tientien-mode/scaffold/manifest.txt` and its READMEs,
  `templates/decision.md`, `templates/profile.yaml`,
  `fallbacks/operate/SKILL.md` (runbook with no default path),
  `scaffold/stacks/*/check.sh`.
- Survey, 2026-12-18 (read with `gh api` at the commit shown, or by web
  fetch). Goes into `docs/research/prior-art.md` when this plan opens:
  - OpenAI "Harness engineering" (2026-02-11, web): `AGENTS.md` about 100
    lines as a table of contents; `ARCHITECTURE.md` at the root;
    `docs/design-docs/index.md` with verification status;
    `docs/exec-plans/{active,completed}/` and `tech-debt-tracker.md`;
    `docs/product-specs/index.md`; `docs/generated/`;
    `docs/references/*-llms.txt`. Linters and CI check the knowledge base
    is current and cross-linked; a recurring doc-gardening agent opens
    fix-up pull requests.
  - github/spec-kit `ef49c03` (MIT): `memory/constitution.md` with
    Version, Ratified, Last Amended; `specs/NNN-feature/` with spec,
    plan, research, data-model, quickstart, contracts, tasks.
  - Fission-AI/OpenSpec `3a36996` (MIT): `openspec/specs/<capability>/`
    is current behaviour; `openspec/changes/<change>/` holds proposal,
    design, tasks and a delta spec (ADDED, MODIFIED, REMOVED
    requirements, WHEN/THEN scenarios); on archive the delta merges into
    `specs/` and the change moves to `changes/archive/YYYY-MM-DD-<name>/`.
  - buildermethods/agent-os `e892e61` (MIT): `product/` (mission,
    roadmap, tech-stack), `standards/<area>/*.md` with an `index.yml`,
    `specs/<timestamp-slug>/` with plan, shape, standards, references.
  - adr/madr `0aeec91` (license not read): status incl. `superseded by`,
    decision-makers, consulted, informed; Decision Drivers, Considered
    Options, Consequences, Confirmation, pros and cons per option.
  - npryce/adr-tools `b3279ba` (license not read): init writes
    `0001-record-architecture-decisions.md`.
  - Cline Memory Bank (docs, web): six files from `projectbrief.md` to
    `activeContext.md` and `progress.md`, updated after significant
    changes or on "update memory bank".
  - bmad-code-org/BMAD-METHOD `466d382` (license not read):
    `bmad-project-context` keeps the `AGENTS.md` block small and
    verified; Refresh diffs deleted or renamed files, Audit checks each
    line and ends the same size or smaller.
  - obra/superpowers `522986d` (MIT): dated files under
    `docs/superpowers/{specs,plans}/`.
  - Diátaxis (web): tutorial, how-to, reference, explanation; each kept
    to its own job.

## Spec

- **DS1 — docs check in the user's done command.**
  - A POSIX `sh` script (R54: `grep`, `sed`, `awk`) that lists relative
    Markdown links and backticked paths in `docs/`, `README.md` and
    `AGENTS.md`, and fails on one that does not exist. External URLs are
    not fetched.
  - Wired into each stack's `check.sh`; a project can turn it off in the
    profile.
  - Learned from: OpenAI (linters and CI on the knowledge base), BMAD
    Audit, this repo's `tests/test_doc_links.py`.
- **DS2 — decision template.**
  - Add: Decision drivers; Confirmation (how it will be checked that the
    decision is followed: a test, a check, a review); Approved by (the
    user, date: P13); Status values `proposed | accepted | superseded by
    NNNN | rejected`.
  - `playbooks/undo.md` (S14) sets the old record to `superseded by
    NNNN` instead of editing its text.
  - Learned from: MADR, adr-tools.
- **DS3 — README index and naming.** Replaced 2026-12-28 by AU26
  ([`setup-three-files.md`](../completed/setup-three-files.md)): setup writes no
  folder READMEs; the naming rule is in `templates/decision.md`.
  - `decisions/README.md`: naming `NNNN-short-title.md`, and a table
    `| NNNN | Title | Status | Date |`, one row per record, written by
    whoever adds a record.
  - `plans/active/README.md`: naming rule and a table `| Plan | Status |
    Next |`; the completed README keeps its "read only when" line.
  - Index rows are checked against the files by DS1's script (a row
    without a file, or a file without a row, fails).
  - Learned from: OpenAI `index.md` files, Agent OS `index.yml`; R52.
- **DS4 — fixed default paths, created on demand.** 2026-12-28 (user): no new
  profile keys; the paths below are conventions
  ([`profile-minimal.md`](../completed/profile-minimal.md) Q2).
  - New keys: `runbooks` (default `docs/runbooks/`), `architecture`
    (default `ARCHITECTURE.md`), `debt` (default `docs/debt.md`).
  - `fallbacks/operate` writes runbooks there; S18 "draw the
    architecture" writes `architecture`; a known defect or deferred fix
    found in W4, W5 goes to `debt`.
  - Nothing is scaffolded for them (R30).
  - Same profile schema change as `docs/plans/backlog/profile-v2.md`;
    land both in one bump if they open together.
  - Learned from: OpenAI `ARCHITECTURE.md` and `tech-debt-tracker.md`;
    the runbook gap found 2026-12-18.
- **DS5 — backlog: living spec.** OpenSpec merges each change's delta into
  the current spec; tientien-mode's `docs/specs/NNN-name/` stays as
  shipped, and R52 stops reading shipped folders. Open as a W3 with at
  least two options (keep, merge on ship, generate a current-behaviour
  summary) before any change; touches R41, R52.

Rejected:
- Scaffolding many files up front (OpenAI's `SECURITY.md`,
  `RELIABILITY.md`, `QUALITY_SCORE.md`; Cline's six files; Agent OS
  product files): every always-read file costs context each session and
  goes stale (R30; token budget in `core/principles.md`).
- A seeded first decision record (adr-tools `0001`): an empty folder with
  a README says the same without a record nobody decided.

## Plan

- Principles check before design: R30, R41 kept (DS4 creates nothing up
  front). R54 kept (DS1 is `sh`). R28 kept (DS1 and the DS3 index check
  come before any prose rule). P13 kept (DS2 records the user's
  approval). R11, R40: profile keys and templates name no engine or host.
- Design: scaffold files and `manifest.txt`; `templates/decision.md`,
  `templates/profile.yaml`; `playbooks/undo.md`; `fallbacks/operate`;
  a new `scripts/tt_docs_check.sh` under the skill; tests in
  `tests/test_tt_scaffold.py`, `tests/test_tt_uninstall.py` and a new
  test file for the docs check.

## Tasks

- [ ] T001 Branch; Gate 1; `docs/research/prior-art.md` notes from
  Context, each dated with its commit.
- [ ] T002 DS1: tests first (a broken link fails, a good one passes, a
  URL is skipped; BSD and Git Bash behaviour), then the script and the
  stack wiring.
- [ ] T003 DS3: README tables and naming; index check in DS1's script with
  a positive and a negative case. Tables and naming done 2026-12-22
  (`onboarding-v2.md`, completed); the index check waits for DS1.
- [ ] T004 DS2: decision template, `playbooks/undo.md`; SPEC and decision
  log entry if a requirement changes.
- [ ] T005 DS4: profile keys, operate fallback, S18 route; `GLOSSARY.md`
  lines for new terms.
- [ ] T006 `bash scripts/check.sh`; CHANGELOG line.

## Risks And Recovery

- DS1 false failures (paths in code blocks, placeholders like
  `{{plans}}`): skip fenced blocks and `<...>`, `{{...}}` patterns; tests
  carry each case.
- Index tables drift when an agent forgets a row: DS3's check makes the
  drift a red done command, not a silent gap.
- Existing users' READMEs: `create` rows never overwrite; the new tables
  reach only new projects unless a `block` row is used. Decide in T003.

## Unknowns

- U1: should DS1 also check `SPEC.md` links, or only `docs/`? Decide in
  T002 from what the R52 split creates.
- U2: licenses of MADR, adr-tools and BMAD (the API returned
  NOASSERTION); ideas only until read.

## Decisions

- 2026-12-18 (user): record DS1–DS5 from the docs-layout survey; not
  started.

## Needs your input

- [x] 2026-12-18 — Q1: DS4 default for the debt list. Options: (a)
  `docs/debt.md`; (b) a file in the plans folder as OpenAI does; (c) no
  key, debt stays in plans. Recommend (a): one place outside the plan
  lifecycle. Blocks: T005.
  Answered 2026-12-22 (user): (a) `docs/debt.md`.
- [x] 2026-12-18 — Q2: should DS3's tables reach existing projects (a
  `block` row that rewrites part of the README) or only new ones?
  Recommend new ones only, with the `adopt` playbook offering it.
  Blocks: T003.
  Answered 2026-12-22 (user): new projects only; `adopt` offers the
  tables to existing ones.

## Progress

- [ ] Gate 1 when the user opens this plan.

## Validation

- Focused proof: the docs-check tests (positive and negative), scaffold
  and uninstall tests.
- End-to-end proof: scaffold a scratch project, break one link, see its
  done command fail; fix it, see it pass.
- Done command: `bash scripts/check.sh`.

## Result

Written before the plan moves to the completed folder.
