# Milestone ship

Read when a milestone's "Done when" (authority files) looks met, or the user asks to
open its PR. Copy the steps into the todo list; a skipped step keeps
`skip: <reason>`.

1. Plan: every Progress item checked or marked with a reason; draft `## Result`
   (verified outcome, limitations, follow-up). Each `Done when` scenario
   of the milestone in `SPEC.md` is shown passing (`fallbacks/verify/SKILL.md`).
2. Review: `cap:branch-review` when a brick offers it; otherwise
   `cap:review` on the branch diff (`fallbacks/review/SKILL.md`; it says
   what runs in solo and in team). Act only on findings
   with evidence; stop per `references/agents.md` (Stopping a review loop).
3. Checks: the profile's `done` command passes; paste the result lines. If the
   diff is large or touches the profile's `authority` files, write the brief
   from `fallbacks/explain/SKILL.md` before step 4.
4. HALT for the user's OK, then push and `gh pr create`. If `api.github.com`
   is unreachable, give `https://github.com/<owner>/<repo>/pull/new/<branch>`
   plus the title and body; do not retry in a loop.
5. After the user merges and CI is green: tag `m<N>` on the squash commit and
   push the tag (user's OK); delete the local branch (`git branch -D`, it was
   squash-merged; state the rollback `git branch <name> <sha>`).
6. On a new branch from the default branch: move the plan to `docs/plans/completed/` with
   Status `Completed <date> (PR #, commit, tag)`; set the milestone's
   Status in `SPEC.md` to `shipped`; push and open its PR (HALT: the
   user's OK).
7. Next: `playbooks/next.md` proposes the next milestone (SPEC R50).
