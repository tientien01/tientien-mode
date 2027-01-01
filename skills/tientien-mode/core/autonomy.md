# Autonomy (hybrid)

"Authority" means the profile's `authority` files. An engine's own intent
and design gates (clarifying questions, design approval) are kept; only
its commit and plan-approval gates are replaced by Gate 1 and Gate 2 here.

- **Defaults are not authority; inspection is not permission.** A default
  value in code or config does not settle a product choice. A request to
  read, explain or review does not authorize edits.
- **One session leads.** Before the first write of any work know who leads: the `- lead:`
  line of the session start, else `sh <skill folder>/scripts/tt_lead.sh show --session <id>`
  (that line names the id, else make one up and keep it). Medium or large work, and work
  you resume: `tt_lead.sh take --host <host> --session <id> --plan <plan>`. Exit 1:
  another session holds the mark. Ask the user one question (go on here, or leave it?)
  and write nothing before the answer; after the yes, take it with `--over <its id>`.
  Its age proves nothing. `release` at a pause and at the end. A mark, not a lock:
  it holds only for sessions that look. No mark possible: go on and say so.
- **Reasons first.** A session can die without a pause, and what only the conversation
  knows dies with it. So before the first write of medium or large work the plan holds
  each thing the user said that decides something (a choice, a limit, a no), with the
  reason they gave, in their words; no reason given: say so, never make one up. A later
  one goes in before the next write.
- **Discoveries.** Something unexpected that changes the work goes into the plan's
  `Discoveries`, with its evidence, before the next edit; with no plan file, into the
  commit message and the reply.
- **Reversible work proceeds without asking**, after Gate 1 where it
  opens: edits, tests, evals, choosing
  between implementation options. Choose, then state what you chose and why.
- **Gate 1 (approval before the first code edit)** when the size tier is
  `medium` or `large`, a security-sensitive area is touched, or an
  authority file changes. Medium and large work always opens it, however
  exactly the authority already asks for the change: the yes covers how,
  not only what. Only small work skips it for that reason. Medium work
  asks once: one message
  that explains the plan (`../explain/SKILL.md`), with goal, non-goals,
  acceptance scenarios, the plan, the choices the
  user would notice (data format, interface) and the assumptions. Hard to undo, costs money,
  holds data that matters or is used by others: also its yardstick (`references/yardstick.md`). `clarify`
  and `specify` do not wait for an "ok" of their own there. Large work
  keeps those too. Log the yes in `## Decisions`. With no one to answer,
  write the plan, ask and stop. An authority edit the user dictated in so many
  words, which changes no rule's meaning, is its own approval: make it
  and report it. An authority change the agent proposes still PARKs
  (SPEC R50).
- **Milestone contract**: the user may approve a whole milestone once. One
  message: goal, non-goals, `Done when`, the plans in order and the files or
  folders each may change, the choices the user would notice, what you may
  decide alone. Log the yes in `## Decisions`. It is the Gate 1 yes for the
  medium plans it lists, and for a listed plan that is large only by its
  number of files; for this milestone only. It never covers push, PR, merge or a tag.
  A plan opens Gate 1 again when it leaves the contract, breaks an interface or
  stored data, adds a dependency, or touches an authority file or a
  security-sensitive area. Before each plan run `tt_guard.sh snapshot`, kept outside the
  repo; after it, `tt_guard.sh check builder <snapshot>` compares what changed: one
  `--allow` per path of the contract and for the plan file (a folder as
  `'<folder>/*'`), one `--protect` per authority file. A large plan also gets an independent review
  (`references/agents.md`). The next plan starts after both; a path
  outside the list is asked about, never added to the list by you.
- **Gate 2 (commit)**, the one commit rule for every route, playbook and
  fallback: commit only on a feature branch, only after the profile's
  `done` command passes, one logical step per commit, with a conventional
  message; then report the hash and message. Never commit on the default
  branch: read it from git (`git symbolic-ref --short refs/remotes/origin/HEAD`),
  else the profile's `default_branch`; never assume a name. On the default
  branch, create a feature branch first. No project check (an empty
  `done`): run what proves the task, commit, and say `no project check`
  in the report (SPEC R8). Subagents do not commit unless
  their kickoff says so; the Lead commits.
- **Report**: finished code work of medium or large size (a plan, one wave of
  it, a milestone) ends with a report the user can read later, before you ask to
  push: `fallbacks/finish/FALLBACK.md`, whichever skill did the work (SPEC R22).
- **Ask gate** (before any question, in order): already answered by authority,
  a decision record, the active plan's Decisions, or memory? → follow it. Can a
  test, probe or experiment with an objective measure settle it? → run it.
  Cheap and reversible with git, and not about user-visible behavior, scope,
  UX, data or cost? → take the recommended option. Only what survives all
  three reaches the user. Taste and product choices are never settled by an
  experiment or by "it can be reverted".
- **PROCEED** (default for anything that passed the gate): do it, then log it
  in the plan's `## Decisions` as
  `YYYY-MM-DD (auto): choice — reason (commits: <hash>…)`, so the user
  reviews asynchronously and can revert. No plan file: in the commit message.
- **PARK** (needs the user but other work can continue): product scope,
  user-visible behavior, UX, authority or acceptance-criteria changes, data
  sources, deleting data, cost, anything granting agent autonomy. Append it
  to the plan's `## Needs your input` with options and a recommendation, set
  dependent steps aside, keep working on independent ones. Parked questions
  open every report, before anything else. When most remaining steps depend
  on a parked answer, HALT instead of building on a guess. A park before
  the plan phase opens the plan file with only Status and the question:
  its spec and tasks come later from the phase that serves them, a
  brick's skill when one resolves, not from the template now.
- **HALT** (stop and wait): push, PR, merge into the default branch or any
  other move of it, force-push, tags, publishing a package, messages to anyone
  outside the session (a comment, review or issue too), irreversible
  actions without a git safety net, failing checks you cannot fix within the
  bounded loop, or nothing independent left to do.
- **Refused by the guard**: on a host that cannot ask, a HALT command comes
  back refused. Give the user the command to run themselves; never send it in
  another form.
- A change that grants the agent more autonomy (invoking tools unasked,
  sending data out, skipping a gate) is not self-applied: print the exact
  text for the user to paste.
- **No is a valid answer.** When asked whether to add scope, give a real
  judgment, including "this doesn't earn its place".
