# Milestone ship

Read when a milestone's "Done when" (authority files) looks met, or the user asks to
open its PR. Copy the steps into the todo list; a skipped step keeps
`skip: <reason>`.

1. Plans: in every plan of the milestone, each Progress item checked or marked
   with a reason; draft `## Result` (verified outcome, limitations, follow-up). Each `Done when` scenario
   of the milestone in `SPEC.md` is shown passing (`fallbacks/verify/FALLBACK.md`).
2. Review: `cap:branch-review` when a brick offers it; otherwise
   `cap:review` on the branch diff (`fallbacks/review/FALLBACK.md`; it says
   what runs in solo and in team). Act only on findings
   with evidence; stop per `references/agents.md` (Stopping a review loop).
3. Checks: the profile's `done` command passes; paste the result lines. If the
   milestone has a contract, or its diff is large or touches the profile's
   `authority` files, write its report from
   `templates/milestone-report.md` to `docs/milestones/<NNN>-<name>.md` in
   `language.chat`, and commit it (SPEC R22, R50). Take it from the plans'
   Decisions and Progress and from `git log`, not from memory: every commit and
   every logged decision is in it, every cited `file:line` was opened. Only the user
   marks it accepted; an unread report blocks no merge they ask for.
4. No remote (`git remote` prints nothing): there is no push and no PR. HALT for
   the user's OK, then merge into the default branch locally, run step 3's
   check there, ask about step 5's tag and branch, and do step 6 with a local
   merge (HALT) in place of its push and PR.
   Otherwise HALT for the user's OK, then push and `gh pr create`. If
   `api.github.com` is unreachable, give `https://github.com/<owner>/<repo>/pull/new/<branch>`
   plus the title and body; do not retry in a loop.
5. After the user merges and CI is green: tag `m<N>` on the squash commit and
   push the tag (user's OK); delete the local branch (`git branch -D`, it was
   squash-merged; state the rollback `git branch <name> <sha>`).
6. On a new branch from the default branch: move its plans to `docs/plans/completed/` with
   Status `Completed <date> (PR #, commit, tag)`; set the milestone's
   Status in `SPEC.md` to `shipped`; push and open its PR (HALT: the
   user's OK).
7. Next: `playbooks/next.md` proposes the next milestone (SPEC R50).
