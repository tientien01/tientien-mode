# Tasks: the other host builds a part, and the Lead can change host

`S/` is `skills/tientien-mode/`. Tests come before the code they prove.

## Phase 1: Foundation

- [X] T001 Approved text in `docs/spec/autonomy.md` (R19), `docs/spec/onboarding.md` (R14); Builder mapping in `.tientien/profile.yaml`

## Phase 2: US1, the other host builds

- [X] T002 [US1] tests in `tests/test_tt_run.py`: needs `--allow`, one writer, blocked, nothing changed, Claude without a shell, base commit
- [X] T003 [US1] `S/scripts/tt_run.sh`
- [X] T004 [US1] `S/roles/builder.md`, `S/references/agents.md`, `S/adapters/second-model/`, `GLOSSARY.md`, `CHANGELOG.md`
- [X] T005 [US1] probe kept as `evals/probe-claude-writer.sh`
- [X] T006 [US1] live: a synthetic part, Codex for Claude and Claude for Codex; each host alone

Checkpoint: independent review; the done command is green.

## Phase 3: US2, change host

- [X] T007 [US2] acceptance tests in `tests/test_tt_lead.py`, by the Lead
- [X] T008 [US2] `S/scripts/tt_lead.sh`, built by Codex (the real part)
- [X] T009 [P] [US2] state from a subfolder and the mark at the start: `tests/test_session_state_hook.py`, `S/hooks/scripts/tt_hook.sh`
- [X] T010 [US2] `S/fallbacks/session/FALLBACK.md`, `S/core/autonomy.md`, `S/adapters/hosts/`, `S/templates/plan.md`
- [X] T011 [US2] live: handover both ways, before and after a check, and with an open session

Checkpoint: independent review; the done command is green.

## Phase 4: US3, count and close

- [X] T012 [US3] counts and decisions in `docs/plans/completed/two-hosts-2.md` and `docs/decisions/log.md`
- [X] T013 5.2 of `SPEC.md` after the live runs; the report in `docs/milestones/`

## Trace

| Requirement or story | Tasks |
|---|---|
| US1, FR-001 to FR-004 | T001 to T006 |
| US2, FR-005, FR-006 | T007 to T011 |
| US3, FR-007 | T012 |
