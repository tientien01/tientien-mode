# Onboarding, triggers and learning

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.4 Onboarding

- R12. **Start from idea (S1)**: intent interview (R29) until the user
  says done or the agent judges it has enough → one message holds the
  setup line (R5), the project `SPEC.md` draft (R41) built from the
  answers, the scaffold dry run and the milestone list (R50), with one
  "ok?" → on the yes: the spec is written (it becomes the authority),
  scaffold, done command passes on a smoke test (on a stack with no
  adapter: the first milestone adds both), profile + `AGENTS.md`,
  milestones → the first milestone (user story P1, the MVP) becomes the
  first feature plan. A small idea with "skip the questions" (or the
  like) skips the interview: the agent builds it with a smoke test,
  lists its assumptions in the final report, and asks the same one
  "ok?" before any commit (R5). The skip holds for that message only.
- R13. **Adopt a repo (S2)**: when asked ("what is this repo?", "where
  do I start?") or with no task; a first message that is a task follows
  R5 instead. A read-only first pass. A Scout maps the repo
  and runs its tests, then the agent writes a health report and 3 next moves
  ranked by value and risk, then proposes the profile. The report has:
  - stack, authority sources, how to run, test status, risks;
  - **one traced path**: install → start → ready → use → evidence → clean
    up, each step labelled per P14;
  - **missing capabilities**: what the agent cannot run, observe or verify,
    with evidence, instead of invented commands;
  - **rules vs checks**: each documented rule or existing check marked
    Enforced, Partially enforced, Unenforced rule, Check lacking authority,
    or Unknown;
  - each proposed change with: the failure it prevents, evidence, target
    file, content, unknowns, how a fresh run would show it helped.
  In team mode, the Skeptic audits the proposal in a fresh context before
  the user sees it.
- R14. **What next (S11)**: read active plan, inbox (every open "Needs
  your input" line in the plans folder plus friction lines not yet
  reviewed when the log is on; no file of its own), `git status`, last CI,
  and the Milestones section of `SPEC.md` → 3 ranked moves with one-line
  reasons. With no active plan, move 1 is the next milestone per R50.
  A session that leads work leaves a mark with its host, session, branch and
  plan. A session that finds the mark of another one asks the user before
  its first write. The mark is no lock.
- R15. **Base scaffold (installed payload)**:
  - The exact file list is declared in the manifests in
    `skills/tientien-mode/scaffold/` (`manifest.txt` for every project,
    `new-project.txt` and the stack's own for a new one); a test keeps the
    manifests and the shipped files in sync.
  - `AGENTS.md`: the tientien-mode part sits between
    `<!-- TIENTIEN:BEGIN -->` and `<!-- TIENTIEN:END -->` (≤ 15 lines);
    text outside the markers belongs to the user and is never changed.
    `tt_check.sh` (R54) fails on a missing, duplicated or out-of-order
    marker pair. It carries the daily rules for an agent that has not
    started the mode: the check command and the project's tool rules as
    detected, when to ask the user, what not to read. Rules outside the
    block win over it.
  - The check command is the one the project already uses, found in its
    docs, a runner or CI, and shown with its source. It is `inferred` until
    it has run here, then `measured`. None found: `done` stays empty. One
    that cannot start on this machine is reported with what is missing, not
    written.
  - In a repo that has files, setup adds only `.tientien/profile.yaml`,
    `.tientien/.gitignore` and the `AGENTS.md` block; a `CLAUDE.md` that
    does not import `AGENTS.md` gets `@AGENTS.md` inside the same markers.
    A missing `.env` ignore rule is reported, not added.
  - Plans, decisions and logs are created on first use, in the project's
    own folders when it has them.
  - A new project on a known stack also gets a README, ignore rules, a
    package file, a check script and one passing test; on any other stack
    `done` stays empty until there is a real check. Start-from-idea also
    writes the `SPEC.md` skeleton.
  - Templates gain `## Unknowns` (plan, runbook) and
    `## Alternatives Considered` (decision); a runbook template for
    adopt-repo.
  - A stack adapter (python-uv, node first) fills only the done command,
    package file and test runner. Commands it proposes are labelled
    `guess` (P14) until the done command passes them, then `measured`.
- R16. **Write only after yes**: onboarding first prints a dry run (files to
  create, files that exist, files to merge between markers) and writes only
  after the user's yes, unless the profile turns on auto-scaffold. Existing
  files are kept (merge) by default; replacing one needs the user's explicit
  choice and leaves a backup.

## 6.5 Grow-as-you-go triggers

- R17. When a trigger fires (lasting decision, multi-session work, SPEC past
  one screen, same mistake twice, repeated procedure, a metric matters,
  second contributor), the agent suggests the matching artifact at the end
  of its reply (≤ 3). Declines are recorded and not repeated. "SPEC past
  one screen" suggests the split in R52. The same procedure or correction
  seen twice, or a proved fix that took several tries, suggests a skill: an
  existing one, a change to one, or a new one through `make-skill`. It is
  written only after the yes, and kept only when a trial with it is better
  than one without.

## 6.7 Learning and understanding (S7, P10)

- R21. Explain route: the `explain` skill. It says what the thing is, follows
  one real example, gives the reason and what was rejected, what can go wrong,
  and what the person must do. For a change it also names the places to read
  and how to undo it.
- R22. **Every finished piece of code work of medium or large size leaves a
  report** the user can read later: `docs/reports/<NNN>-<name>.md`, in the
  profile's `language.chat`. A piece is a plan, one wave of a plan, or a
  milestone, whichever is finished first. It is written after the checks
  pass, before the user is asked to push, and committed with the work.
  It is written for a reader who may not know the field, and is understood
  without opening a link: the background, what was done step by step and
  which steps matter most, the changes, the decisions, the limits to know.
  Medium: every part, shorter; an empty one is left out. Large or
  authority-touching work and a milestone: every part of the template. No
  fixed length: background, reasons and what a number means are never cut
  to save words. Small work: the final reply says it, no file. Only
  the user marks a report accepted, and an unread one blocks nothing. The
  report is written with the `work-report` skill: each change is told by
  an example, shows the code that does it where that helps, and gives a
  check the reader can run, or says why there is none. `tt_report.sh`
  compares it with the code. Which agent did what, sessions and cost stay
  in the plan. A project that has only `docs/milestones/` keeps that folder.
- R23. **Clear by default.** Each reply says first what the result means for
  the person, gives the reason, and explains a special term where it first
  appears. Lines a route puts first (guard, header, parked questions) come
  before it. No setting makes this less. Teach-back questions only when the
  person asks. An old profile's `explain_level` has no effect and gets one note.
- R60. **Rephrase and help.** `rephrase` turns a request into clear terms,
  shows what it assumed, and starts no work before the yes. `help` shows the
  state of the project, what is not set up and three next steps, read from
  the files as they are.
