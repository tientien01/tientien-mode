# What next (S11)

Read when the user asks what to do now, or gives no task in a repo that
has a profile. SPEC R14. Read-only: it proposes, the user picks.

1. Read, and label what each source said:
   - the active plans in the profile's `plans` folder: open Progress
     steps, and open items under `## Needs your input`;
   - when the friction log is on (`core/principles.md`),
     `.tientien/state/friction.md`: entries since the last harness review;
   - reports in `docs/reports/` (older projects: `docs/milestones/`) not accepted yet: name them in one line;
   - `git status` and the current branch: uncommitted work, unpushed
     commits;
   - the last CI run when the host can read it (for example `gh run list
     --limit 1`); otherwise "CI: unknown";
   - the Milestones section of `SPEC.md`: the first milestone not
     `shipped` whose dependencies are all `shipped` (SPEC R50).
2. Rank three moves by value over risk. Each is one line: the move, its
   source (plan step, parked question, milestone, CI run, branch state),
   and the reason. A parked question that blocks most open steps comes
   first. With no active plan, move 1 is the next milestone: opening it
   sets its Status to `active` and starts W1 with the artifact its size
   tier names (`references/work-types.md`); when it needs several plans,
   offer one approval for all of them (Milestone contract, `core/autonomy.md`); with no milestones either,
   move 1 is to define them (the milestones part of
   `playbooks/start.md` step 3, on the existing `SPEC.md`).
3. End with "Reply 1, 2 or 3, or name another task." Change nothing.

## Inbox review

On "inbox", "what needs my input?" or `tt-inbox`: the inbox is every open
item under `## Needs your input` in the profile's `plans` folder, plus,
when the friction log is on, its lines after the last `reviewed` line (SPEC
R14); no file of its own. List them, count first. Then walk them one at a time, oldest first:
the item, its options and recommendation; the user answers or skips.
Record an answer on its line (`Answered YYYY-MM-DD: …`, the box ticked)
and act on it only through the route it needs. Friction lines are only
read here. While the log is on, append the `reviewed` line
(`templates/friction.md`) when the walk ends, and offer
`playbooks/harness-improvement.md` if a signal repeats.

Done check: three moves, each tied to a source read in step 1; an inbox
review answered or skipped every item and wrote only answers, plus the
`reviewed` line when the friction log is on.
