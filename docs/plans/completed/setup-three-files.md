# Execution Plan: setup writes three files (roadmap AU26)

Date: 2026-12-28

## Status

Completed 2026-12-28 — merged in PR #30.
Size: large (10 or more files). Risk: high (`SPEC.md` changes; a script that
removes files from a user's repo), raised from medium on 2026-12-28: tests
come from a separate Test-author, then an independent review.

## Outcome

- Setup in a repo that has files adds three: `.tientien/profile.yaml`,
  `.tientien/.gitignore`, `AGENTS.md`. When `AGENTS.md` exists, its block is
  added there and two files are new.
- No check that is always green: a project with no check command says so.
- Plans, decisions and the friction log appear when first used.
- A project set up by 0.7.0 or older can still be removed cleanly.

## Context

- Authority: `SPEC.md` P5, P6, P7, P9; R5, R12, R13, R15, R16, R37, R54.
  Roadmap: [`improvement-roadmap.md`](../active/improvement-roadmap.md) wave 6, AU26.
  User decision Q-N, 2026-12-28: no `.env` rule added to a repo that has
  files, a missing one is reported; no folder READMEs.
- Builds on AU25 (an empty `done` is legal). AU27 writes the block's daily
  rules and finds the check command; AU28 adds the personal file; AU29 turns
  the friction log off by default.

Measured 2026-12-28 at 15f6177, in scratch projects:

| Case | Today |
|---|---|
| Repo with `package.json` and `src/`, scaffold with no `--stack` | 11 new files, plus the profile: 12 |
| That repo's `tests/smoke.sh` | Added to a Node project; only looks for `README.md` |
| Empty `done`, no `--stack`, a file with a syntax error | `done` becomes `sh scripts/check.sh`, which prints `check: ok`, exit 0 |
| `sh` stack rows removed, `done` empty | The block says ``Done command: ``. It passes before every commit`` |
| Only `.claude/CLAUDE.md` or `CLAUDE.local.md` present | A root `CLAUDE.md` is created too |
| No plans or decisions folder | `tt_check.sh` ok; the session-start hook works |
| No `friction.md`, the done command fails | The friction hook creates the file |
| `.tientien/.gitignore` with `/state/*` and `!/state/friction.md` | `mode` ignored, `friction.md` and the profile kept |

`tt_uninstall.sh` reads the same manifest as setup (code read): a row dropped
from it would leave the old `docs/README.md` block, the old `CLAUDE.md` and
the old root `.gitignore` lines behind without a word.

Prior art, read 2026-12-28:

- [Claude Code memory docs](https://code.claude.com/docs/en/memory): from
  v2.1.277 it reads `AGENTS.md` itself when there is no `CLAUDE.md`,
  `.claude/CLAUDE.md` or `CLAUDE.local.md` in the folder or above. When one
  exists, `AGENTS.md` is read only if that file imports it. Before v2.1.281
  some sessions (Amazon Bedrock, telemetry off) read `CLAUDE.md` only.
- [gitignore docs](https://git-scm.com/docs/gitignore): a `.gitignore` in a
  subfolder overrides higher ones; a file under an ignored folder cannot be
  re-included, hence `/state/*` and not `/state/`.

## Spec

| ID | Behavior |
|---|---|
| SF1 | Without `--stack`, `tt_scaffold.sh` writes only the `AGENTS.md` block and `.tientien/.gitignore`, and SF2's import when it applies. It never touches the root `.gitignore` or `.gitattributes`, `README.md` or `docs/` |
| SF2 | No Claude memory file: no `CLAUDE.md` is created (Q1). A `CLAUDE.md` that does not import `AGENTS.md` gets the `@AGENTS.md` block, as today. Only `.claude/CLAUDE.md` or `CLAUDE.local.md` exists: not edited; a note says to add the import, else `AGENTS.md` is not read; a personal import does not cover the team's file. The same note for such a file in a folder above (review) |
| SF3 | The `sh` stack is removed. No `--stack` means no check script, no test, and `done` left as it is |
| SF4 | With `done` empty, the block says `Done command: none yet; say "no project check" in reports` |
| SF5 | In a git repo where `.env` is not ignored, one line: `note: git does not ignore .env`; when `.env` is committed the note says that instead (review). Nothing is changed. A `.tientien/.gitignore` that was there before is kept, with a note when it leaves the state folder exposed (review) |
| SF6 | `--stack node` and `--stack python-uv` (a new project) still write a working project: `README.md`, `.env` rules, `.gitattributes`, package file, check script, a passing test |
| SF7 | Init uses folders the project already has: a decisions folder found (`docs/adr`, `doc/adr`, `docs/decisions`, `adr`) goes in the profile's `decisions` when it is not the default. Whoever writes the first plan, decision or friction line creates its folder or file |
| SF8 | Uninstall knows both layouts: everything it removes or lists today for a 0.7.0 project stays the same |

Acceptance:

1. In a repo with code, `git status` after setup shows exactly the three
   new files (two when `AGENTS.md` exists), and a second run changes nothing.
2. No route leaves a done command that passes on broken code.
3. The three `CLAUDE.md` cases of SF2 behave as written, and a `CLAUDE.md`
   linked to `AGENTS.md` is still left alone.
4. Both stacks give a project whose done command passes.
5. A project set up by the 0.7.0 script uninstalls with today's output.

Not here: finding a check command and the daily rules (AU27), the friction
default (AU29), the README rewrite (AU37), moving old projects to the new
layout (their files work and stay).

## Plan

- Principles check before design: R54 kept (`sh`, `awk`). R16 kept: dry run,
  then a yes. P7 kept: state stays in files, only created later. R15, R12
  and P5's text on files change, so Gate 1.
- `scaffold/manifest.txt`: two base rows and the `CLAUDE.md` row, whose new
  kind `import` writes only into an existing file.
- `scaffold/new-project.txt`: rows for a new project (`README.md`, `.env`
  rules, `.gitattributes`), read only with `--stack`, so the two stacks do
  not each carry a copy.
- `scaffold/uninstall.txt`: every row any version wrote. Only uninstall
  reads it.
- `scripts/tt_scaffold.sh`: SF1–SF6. `scripts/tt_uninstall.sh`: SF8.
- Deleted: `scaffold/stacks/sh/`, the `docs/README.md` block, the three
  folder READMEs. The naming rule in the decisions README moves to
  `templates/decision.md`.
- Text: `playbooks/init.md`, `start.md`, `adopt.md`, `core/principles.md`
  (the signal list is in `templates/friction.md`), `README.md`,
  `GLOSSARY.md`, `CHANGELOG.md`.
- `start.md`, a stack with no adapter: say so, scaffold without `--stack`,
  and the first milestone adds the real test and check command.
- Proposed `SPEC.md` wording, for the Gate 1 yes:
  - R15, replacing its file bullets: "In a repo that has files, setup adds
    only `.tientien/profile.yaml`, `.tientien/.gitignore` and the
    `AGENTS.md` block; a `CLAUDE.md` that does not import `AGENTS.md` gets
    `@AGENTS.md` inside the same markers. A missing `.env` ignore rule is
    reported, not added. Plans, decisions and logs are created on first
    use, in the project's own folders when it has them. A new project on a
    known stack also gets a README, ignore rules, a package file, a check
    script and one passing test; on any other stack `done` stays empty
    until there is a real check." The manifest, marker, template and
    stack-adapter bullets stay.
  - R12: "scaffold, done command passes on a smoke test" gains "(on a stack
    with no adapter: the first milestone adds both)".
- Principles check after design: no violation. No complexity table needed.

## Tasks

Each task: a failing test first, then the change.

- [x] T001 After Gate 1: baseline `bash scripts/check.sh`; `SPEC.md` text and
  a decision log entry; `profile-minimal.md` to `completed/` with its Result.
- [x] T002 SF8 first, before any row goes: `uninstall.txt`, `tt_uninstall.sh`,
  a test on a fixture tree as 0.7.0 wrote it. `tests/test_tt_uninstall.py`.
- [x] T003 SF1, SF3, SF6: manifests, `tt_scaffold.sh`, removal of `sh`
  (after T002). `tests/test_tt_scaffold.py`; the manifest-and-files test
  covers the two new lists.
- [x] T004 SF2, SF4, SF5 (after T003). Same test file.
- [x] T005 SF7 and the texts under Plan (after T003).
- [x] T006 README, glossary, CHANGELOG; roadmap AU26 and
  `backlog/docs-scaffold-v2.md` DS3 marked replaced; `bash scripts/check.sh`.
- [x] T007 Acceptance 1–5 by hand in scratch projects; review of the diff.

## Risks And Recovery

- A teammate on Claude Code older than 2.1.277 gets no rules when there is
  no `CLAUDE.md` (Q1). Init's report names the version needed.
- Uninstall forgets old files: T002 comes first and compares against a
  0.7.0 tree.
- Agents or playbooks expect a folder that is no longer there: T005 checks
  every file that names `plans`, `decisions` or `friction.md`.
- More projects say `no project check` until AU27. That is the true state;
  today's green result hides it.
- Each task can be reverted alone; no user file is migrated.

## Unknowns

- Whether other hosts need more than `AGENTS.md`: Codex reads it (the host
  adapter); others are not tested here.
- Whether agents create the plans folder unasked when they need it: `guess`.
  Text only until AU39 allows an eval.

## Decisions

- 2026-12-28 (auto): `.tientien/.gitignore` still keeps `friction.md` in git —
  AU29 owns that change, and this plan should not make it by the side door.
- 2026-12-28 (auto): the personal `mode` file is still written by init; it is
  ignored by git, so it is not one of the three.
- 2026-12-28 (auto): a new project keeps its `.env` rules — Q-N speaks of
  repos that have files.
- 2026-12-28 (auto): the old rows live in `scaffold/uninstall.txt`, not
  `legacy.txt`: every row any version wrote, one list for uninstall instead
  of two to merge. A test compares it with the live manifests.
- 2026-12-28 (auto): init runs `tt_scaffold.sh --apply` instead of writing the
  block by hand, so the notes of SF2 and SF5 reach the user.
- 2026-12-28 (auto): from the review, four agents, same model, fresh
  context: the notes marked (review) in SF2 and SF5, the block refreshed after
  a profile change, a link at `.tientien/.gitignore` never written through.
  Not taken: a note for `.env.local` (Q-N names `.env`). Older defects: D26,
  D27.
- 2026-12-28 (auto): the code was written while the Test-author wrote the
  tests in another worktree; neither read the other's work.

## Needs your input

- [x] 2026-12-28 — Q1: no `CLAUDE.md` in the project; should setup create one
  that only imports `AGENTS.md`? Options: (a) no, three files; (b) yes, a
  fourth file that also works on Claude Code before 2.1.277. Recommend (a):
  current versions read `AGENTS.md` directly. Against: on an older version
  the rules are missing and nothing says so. Blocks: T004.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`).
- [x] Gate 1, 2026-12-28 (user): the plan, the `SPEC.md` wording, Q1 (a).
- [x] T002–T007, 2026-12-28 (implement served by `ecc:tdd-workflow`, team
  mode). Red: 14 of 39 tests of the Test-author failed on the old code, then
  17 of 43 after the review. Green: all pass. Acceptance 1–5 rerun by hand;
  both stacks' real check command passes.
- [x] PR #30 merged 2026-12-28; CI green on the PR and on `main`.

## Validation

- Focused: `uv run pytest tests/test_tt_scaffold.py tests/test_tt_uninstall.py`.
- End to end: acceptance 1–5. Done command: `bash scripts/check.sh`.
- macOS and Linux: CI after a push (HALT).

## Result

SF1–SF8 shipped: setup in a repo that has files adds three files, was 12.
CI green on the PR and on `main` (runs 52234945603, 52235549874). Older
defects the review found stay open: D26, D27. Not measured: whether an agent
creates the plans folder unasked when it needs one (waits for AU39).
