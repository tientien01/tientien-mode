# Start from an idea (S1)

Read when the repo is empty (nothing but `.git`) or the user wants to build
something new ("I want to build X"). The chain below is SPEC R12; copy its
steps into the todo list. Each "yes" is the user's; never assume one.

1. Setup: no profile → `playbooks/init.md` (one "ok?"; the done command
   stays empty until step 5).
2. Interview: `cap:clarify`, else `fallbacks/clarify/SKILL.md`. It
   always runs here. The stack is a choice in it (constraints and
   trade-offs), with a recommended answer that fits the goal; record it.
3. Spec draft: draft the project `SPEC.md` from `templates/spec.md` with
   the interview's answers: purpose, users, Principles (MUST / SHOULD),
   scope and non-goals, user stories with priorities (P1 is the MVP, each
   with an independent test), Clarifications, Assumptions. Show it whole
   in the reply and wait for the yes; only then write the file (version
   0.1, ratified today): it is the authority from then on. Add `SPEC.md`
   to the profile's `authority`.
4. Scaffold dry run: `sh <skill folder>/scripts/tt_scaffold.sh --root .
   --stack <python-uv | node | sh>`. Use `sh` when the chosen stack has no
   adapter yet, and say so. Show the output: what it creates, keeps and
   merges. Wait for the yes.
5. Scaffold: the same command with `--apply`. It writes the files, the
   `AGENTS.md` and `CLAUDE.md` blocks, and the profile's done command
   when that is empty.
6. Done command: run it; it must pass on the scaffold's smoke test. Paste
   the result lines. A failure is fixed in the bounded loop, never
   skipped.
7. Check: `sh <skill folder>/scripts/tt_check.sh --root .` passes.
8. Milestones (SPEC R50): propose the list for `SPEC.md`'s Milestones
   section, MVP first, then by dependency, then by value over risk; each
   names its stories, `Done when` from their acceptance, a size tier,
   what it depends on, and Status `planned`. Wait for one "ok"; write it,
   bump `Last amended`.
9. First milestone: set its Status to `active`; its size tier decides
   the artifact (`references/work-types.md`: small none, medium one plan
   file, large a plan, a spec folder and Gate 1). Open it, then say the
   next step in one line and wait for "go".
10. Commit per Gate 2 (`core/autonomy.md`): on the default branch, branch
    first; one commit for the spec, one for the scaffold.

Done check: `SPEC.md` approved, the done command green with its output
shown, `tt_check.sh` ok, milestones approved, the first milestone opened.
