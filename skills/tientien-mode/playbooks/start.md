# Start from an idea (S1)

Read when the repo is empty (nothing but `.git`) or the user wants to build
something new ("I want to build X"). The chain below is SPEC R12; copy its
steps into the todo list. Each "yes" is the user's; never assume one.

1. Setup: no profile → `playbooks/init.md` step 1 only (detect, write
   nothing); its setup line and dry run join step 3's message. The done
   command stays empty until the stack's scaffold sets it.
2. Interview: `cap:clarify`, else `fallbacks/clarify/FALLBACK.md`. It runs
   unless the idea is small and the user says to skip the questions
   (then "Skip" below). The stack is a choice in it (constraints and
   trade-offs), with a recommended answer that fits the goal; record it.
3. One approval, one message, one "ok?":
   - init's setup line and dry run (`playbooks/init.md` step 2);
   - the project `SPEC.md` draft, whole, from `templates/spec.md` with
     the interview's answers: purpose, users, Principles (MUST /
     SHOULD), scope and non-goals, user stories with priorities (P1 is
     the MVP, each with an independent test), Clarifications,
     Assumptions;
   - the scaffold's files for the stack (`python-uv` or `node`): the rows
     of `scaffold/manifest.txt`, `scaffold/new-project.txt` and
     `scaffold/stacks/<stack>/manifest.txt`. Any other stack has no adapter
     yet: say so, list init's files only, and make the first milestone add
     the package file, ignore rules (`.env` included), one real test and
     the check command;
   - the milestones for `SPEC.md` (SPEC R50): MVP first, then by
     dependency, then by value over risk; each names its stories, `Done
     when` from their acceptance, a size tier, what it depends on, and
     Status `planned`.
   A change the user asks for is made and the message shown again.
4. On the yes, in order: init steps 3–4 (profile, mode, blocks); the
   `SPEC.md` file (version 0.1, ratified today, milestones in it), added
   to the profile's `authority`; `sh <skill folder>/scripts/tt_scaffold.sh
   --root . --stack <stack>` (its dry run output shown), then the same
   with `--apply`, which sets the done command when it is empty. No
   adapter: the same two runs without `--stack`, so the `AGENTS.md` block
   names the new authority.
5. Done command: run it; it must pass on the scaffold's smoke test. Paste
   the result lines. A failure is fixed in the bounded loop, never
   skipped. No adapter and `done` empty: say `no project check`; the first milestone ends
   with a command that passes, written to `done`, and one more
   `tt_scaffold.sh --root . --apply`, so the block names it.
6. Check: `sh <skill folder>/scripts/tt_check.sh --root .` passes.
7. First milestone: set its Status to `active`; its size tier decides
   the artifact (`references/work-types.md`: small none, medium one plan
   file, large a plan and a spec folder; both open Gate 1). Open it, then say the
   next step in one line and wait for "go".
8. Commit per Gate 2 (`core/autonomy.md`): on the default branch, branch
   first; one commit for the spec, one for the scaffold.

## Skip

"Skip the questions" (or the like) for a small idea (SPEC R12): no
interview. Build the smallest version that meets the message, with a
test, and run it. The final report lists the assumptions made, then
step 3's message with a one-paragraph `SPEC.md` draft and no
milestones beyond the one built. Nothing is committed before its yes
(SPEC R5); on the yes, steps 4–6 and 8. On a stack with no adapter the
build itself is that first milestone: it brings the ignore rules and the
check command step 3 names, and `done` holds it from the start. The skip holds for that message
only; a medium or larger idea keeps the interview, said in one line.

Done check: `SPEC.md` approved, the done command green with its output
shown (no adapter: `no project check` said), `tt_check.sh` ok, milestones
approved, the first milestone opened;
on the skip route, the built code's test run shown, the assumptions
listed, and no commit before the yes.
