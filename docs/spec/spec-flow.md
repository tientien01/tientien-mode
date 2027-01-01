# Intent, spec-driven flow and spec budget

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.10 Intent and spec-driven flow (prior art 4.3)

- R29. **Intent interview** (`cap:clarify`). Runs for S1 unless the user
  skips it for a small idea (R12); for S4/S5
  at medium size or above or high risk; whenever a high-impact category is
  Missing; and on request ("clarify").
  - Coverage list, each marked Clear / Partial / Missing: goal and users;
    in scope and out of scope; data and domain; UX flow; non-functional
    (performance, security, privacy, accessibility); integrations; edge
    cases and failures; constraints and trade-offs; terminology; done
    signal (acceptance).
  - One question at a time, highest impact × uncertainty first, each with
    a recommended answer and a one-line reason; options when they help;
    "you decide" is recorded as an Assumption.
  - **No fixed number of questions.** It ends when the user says done,
    stop, enough or proceed; **or** when the agent judges it has enough:
    no high-impact category is Missing and what remains can be stated as
    Assumptions. Then it stops asking and gives its recommendation: goal,
    non-goals, acceptance and next step in 3–5 lines, and waits for "ok"
    (P17); medium work does not wait here, its one approval is Gate 1.
    The user can keep going instead.
  - Every 5 questions, one progress line (categories clear / left) so the
    user can stop early.
  - Each answer is recorded at once as `Q → A` under `## Clarifications`
    with the date (before the user approves the spec: in
    `.tientien/state/interview.md`), so an interrupted interview resumes.
- R30. **Size tier** (scope only). `small`: ≤ 3 files and none of the
  large signals. `large`: ≥ 10 files, a breaking change to a public
  interface or schema (a command, flag, endpoint or field removed,
  renamed or changed in meaning; stored data that needs a migration),
  or a new user-facing dependency. An addition that keeps old callers
  and old data working is not breaking. `medium`: everything else.
  Authority files and security-sensitive areas are not size signals:
  they open Gate 1 and make the risk tier high. Gate 1 also opens for
  medium and large work. Small work that builds what an authority file
  already asks for does not open it; editing that file does. A milestone
  contract (R50) the user approved is the Gate 1 approval of the medium
  plans it lists, and of a listed plan that is large only by its number of
  files. For each plan it names the files or folders the plan may change.
  After each plan a script compares the changed files with that list, and
  an independent review runs when the plan is large; the next plan starts
  after both. A plan opens Gate 1 again when it leaves the contract, breaks
  an interface or stored data, adds a dependency, or touches an authority
  file or a security-sensitive area. A milestone's `Size` in
  the project `SPEC.md` is the starting tier: the agent raises it only
  for a large signal it names, never lowers it. The profile may override
  the thresholds (`size_tiers`). Gate 1, R41 and the bricks started for
  a phase use it: small work with low risk runs the fallbacks unless the
  user names a brick, and `runs: all` starts every match for high risk,
  the first match for medium, none for low.
- R41. **Artifacts scale with size** (P9):
  - project: `SPEC.md` holds purpose, users, **Principles** (MUST/SHOULD,
    version line `Version | Ratified | Last amended`), scope and non-goals,
    milestones with the MVP first, Clarifications, Assumptions;
  - small: no spec files; the task, its acceptance and the done command;
  - medium: one plan file in the profile's `plans` folder; sections
    appear when their phase runs (R50);
  - large: a folder `<specs>/<NNN-short-name>/` (the profile's `specs`,
    default `docs/specs/`) with `spec.md` and `tasks.md`; the plan file
    stays in the `plans` folder and links the folder, so resume and
    what-next find it;
  - any tier with a plan: a data model when stored data needs a
    migration, contracts when an interface breaks, research when a new
    dependency or an open technical choice is in play; medium writes them
    as plan sections, large as files in the spec folder (`data-model.md`,
    `contracts/`, `research.md`).
  - Something unexpected that changes the work goes into the plan's
    `Discoveries`, with its evidence, before the next edit; with no plan
    file, into the commit message and the reply.
  - Spec content: user stories with priority (P1 = MVP) and an independent
    test each; acceptance scenarios as Given / When / Then; `FR-001`
    requirements with MUST; measurable, technology-agnostic `SC-001`
    success criteria; edge cases; key entities; assumptions; at most 3
    open `[NEEDS CLARIFICATION]` markers. No implementation detail.
- R42. **Plan** (`cap:plan`): technical context, then a principles check
  against `SPEC.md` Principles before design and again after; a violation
  is either removed or justified in a complexity table.
- R43. **Tasks** (`cap:tasks`): `- [ ] T001 [P] [US1] description with
  file path`; phases setup, foundational, one per user story in priority
  order ending in a checkpoint where that story is testable on its own,
  polish. `[P]` only for tasks on different files with no dependency.
- R44. **Analyze** (`cap:analyze`): read-only check across spec, plan and
  tasks: duplication, ambiguity, underspecification, principle conflicts
  (always critical), coverage gaps (every requirement and story has a
  task; every task traces to one). Required before implement for large,
  optional for medium; fixes only after the user's yes. A requirements
  checklist ("unit tests for requirements") is optional for large or
  authority-touching work.
- R45. **Implement** (`cap:implement`): task by task in phase order;
  tests first where the spec has acceptance scenarios; mark `[X]`; the
  done command passes at each checkpoint, then commit (R8); a failing
  sequential task stops the line after the bounded fix loop.
- R46. **Verify** (`cap:verify`): each acceptance scenario is shown
  passing, as an automated test or by running the real app; proxies
  (it compiles, a file changed, the agent says so) are not evidence. Where
  the app cannot be run, the gap is reported (links candidate C2).
- R50. **Roadmap: from the project `SPEC.md` to milestones.** The level
  above R41–R46 (one feature):
  - After the user approves the project `SPEC.md`, the agent proposes the
    milestone list **inside `SPEC.md`'s Milestones section** (no new file,
    P9). Each milestone names: the user stories it covers, `Done when`
    taken from their acceptance scenarios, a size tier (R30), and the
    milestones it depends on.
  - Order: the MVP (P1 stories) first, then by dependency, then by value
    over risk. The user approves the list with one "ok"; it is not
    settled by "it can be reverted" (P17).
  - Loop: one active milestone at a time. It opens a plan (R41 by size)
    and runs the W1 chain (R42–R46). After `playbooks/milestone-ship.md`,
    what-next (R14) proposes the first unfinished milestone whose
    dependencies are done, as move 1.
  - Contract: the user may approve a milestone once, by its contract: goal,
    non-goals, `Done when`, the plans in order, the choices the user would
    notice, and what the agent may decide alone. It is logged in
    `## Decisions` and covers that milestone only. Push, PR, merge and tags
    stay HALT. The milestone ends with a report in the user's chat language,
    `docs/reports/<NNN>-<name>.md`, built from the records of its plans
    and checked against git. A plan or wave that has its own report (R22) is
    linked there, not told again. A project that has only `docs/milestones/`
    keeps that folder. Only the user marks it accepted; an unread
    report blocks no merge the user asks for.
  - Amending the project spec: when feature work shows `SPEC.md` is wrong
    or missing something, the agent PARKs, proposes the amendment with a
    version bump (`Last amended`, R41), and waits for the user's yes; it
    never edits the authority silently. Milestones the change touches are
    re-checked by analyze (R44).
  - The plan template holds Status, Outcome, Decisions, Needs your
    input and Progress, plus a list of optional sections (Spec,
    Clarifications, Plan, Tasks in the R43 format, and the rest) and the
    phase that adds each; resume reads Progress, never a heading.
- R56. **Decision record.** A choice gets a record when all three hold: undoing
  it later is costly, a later reader would ask why, and a real alternative
  was rejected. The record names the sources with the date they were read,
  and what would reopen the choice. Any other choice is one line in the
  plan's `Decisions`.
- R55. **Glossary.** A project's `GLOSSARY.md` (repo root) holds one line
  per settled term: the term, its meaning, where it is defined. It is
  created when clarify (R29) settles the first term, never as an empty
  file (P9). Analyze (R44) flags a second name for a glossary term and a
  term used against its definition; an R17 trigger (one concept named
  two ways) suggests it; join (R38) shows it. This repo keeps its own
  `GLOSSARY.md`, and a test fails on a defined term without a line
  (`tests/test_glossary.py`).

## 6.14 Context budget for specs

Measured 2026-12-10, before this section was added: this `SPEC.md` was
750 lines, about 55 KB (about 14k
tokens, inferred at 4 characters per token); §6 is 45 % of it, §4 21 %.
The plugin never reads it at run time (runtime reads `SKILL.md` and
`core/`, about 9 KB), so the cost falls on agents developing this repo.
Project `SPEC.md` files written by tientien-mode (R41) will hit the same
problem for every user.

- R51. **Split this repo's spec** by stability and reader. Requirement IDs
  (P*, R*, S*, W*, D*) never change, so references survive the move.
  1. §4 Prior art → `docs/research/` (research notes, not authority).
  2. §10 Known defects → the active plan in `docs/plans/active/`
     (execution state, not product truth, P16).
  3. §8 Decisions → `docs/decisions/` (one line or one file each).
  4. If `SPEC.md` is still past about 400 lines: it keeps purpose,
     principles, scope, milestones and an ID → file table; §6 splits by
     area into `docs/spec/<area>.md` (routing, onboarding, spec-flow,
     work-types, hosts).
  Every reference to a moved section (README, plans)
  is updated in the same commit; a `doctor.py` or test check fails on a
  link to a missing section or file. Steps 1–3 cut about 30 % without
  touching a requirement. Steps 1–3 done 2026-12-10 (794 → 627 lines);
  check: `tests/test_doc_links.py`. Step 4 done 2026-12-22 (688 → 204
  lines), with the areas autonomy and harness added to the five named
  above; check: `tests/test_spec_split.py`.
- R52. **Split and read rules for project specs** (R41):
  - Split: the project `SPEC.md` stays an index: purpose, users,
    Principles, scope, the milestone list (R50), Clarifications,
    Assumptions. Feature detail lives in `<specs>/<NNN-short-name>/`
    (R41). When `SPEC.md` passes one screen (the R17 trigger), the agent
    proposes moving detail out; it moves nothing without the user's yes.
  - Archive: when a milestone ships, its feature folder is marked done
    and is not read by default any more; it stays in git and in the repo.
  - Read: a route reads only the Principles section, the active
    milestone and the active feature folder; any other part is read only
    when the task touches it (a requirement ID, a file, a named feature).
    The first reply (R3) names what was read.
