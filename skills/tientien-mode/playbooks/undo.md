# Undo an auto decision (S14)

Read when the user disagrees with a choice the agent took alone ("undo
the <X> choice, use <Y>"). SPEC R39, R7. Nothing changes before the
user's yes in step 3.

1. Find the decision: search the `## Decisions` sections of the plans in
   the profile's `plans` folder (active, then completed) for `(auto)`
   lines about the choice. One match: use it. Several: list them, one
   line each, and ask which. None: say so and stop; offer to treat the
   request as a new W1 change.
2. Show what a revert changes: the commits the line names
   (`(commits: <hash>…)`); for each, `git show --stat <hash>` and the
   commits after it that touch the same files (`git log --oneline
   <hash>..HEAD -- <files>`). A later commit on those files means a plain
   revert may conflict or undo later work: say so. A line with no commit
   hashes: show the files the decision names instead, labelled `inferred`.
3. Ask once: revert these commits on the feature branch, then apply
   `<Y>` as a W1 change? Never on the default branch (Gate 2): on it,
   create a feature branch first.
4. After the yes: `git revert --no-commit <hash>…` newest first; on a
   conflict, stop, show it, and wait (`git revert --abort` restores).
   Run the done command, then commit the revert (Gate 2: only after it
   passes).
5. Mark the decision line: append ` — overridden <YYYY-MM-DD> by the
   user: <Y>`; never delete it. Only when the friction log is on
   (`core/principles.md`), append to `.tientien/state/friction.md`
   (`templates/friction.md` format): `- <YYYY-MM-DD> | auto decision
   overridden | <decision line, revert commits> | <the rule that let it be
   taken alone>`.
6. If `<Y>` needs work, run it as W1 from `cap:clarify` by size.

Done check: the revert commits exist on a feature branch, the done
command passes, the decision line says `overridden`, and, when the log is
on, one friction line names it.
