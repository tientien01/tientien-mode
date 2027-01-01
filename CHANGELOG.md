# Changelog

## 0.10.0 — 2027-01-01

- Replies are clear by default: each says first what the result means for you, gives the reason
  and explains special terms. The setting `explain_level` is gone; an old profile that has it
  keeps working and gets one note that the line can be deleted.
- New skill `explain`: a plan, a change, a piece of code or an earlier reply, told to someone who
  was not there, with one real example. Plans are explained this way without asking.
- Eight more skills. The agent may offer `rephrase` (a vague request made clear before work starts),
  `research-decision` (a choice from official documents and comparable projects) and `help` (where the
  project stands, what to type next). Only you start `choose-model`, `write-agents-md`, `make-verifier`,
  `improve-skill` and `review-workflow`.
- New skill `review-work`: holds finished work against what was asked and says accept, fix first or cannot be
  judged, with proof. New skill `fact-check`: follows each statement of a text, or of the project's own documents, to
  its source, and gives a corrected sentence.
- Five more skills around failures and lessons (what the trial of each showed: report 012): `red-team` (attacks your own
  product in a copy, after a yes), `recover-task` (sorts work that broke off into keep, redo and undo), `postmortem` (which
  checks let a failure through), `capture-knowledge` (what was learned, by topic, in `docs/knowledge/`) and `evaluate-skill`
  (with against without; only you start it). The trial in `make-skill` and `improve-skill` is now that of `evaluate-skill`.
- Every plan is questioned before you see it: what it takes for granted, what cannot be undone, what nobody asked for, what is simpler.
- **The yardstick.** When work is hard to undo, costs money, holds data that matters or is used by others, the
  plan shows three to seven points from official documents that it has to meet at its size, and the report says for
  each: met, not met or not checked. Shortcuts are named for work of any size. A way back counts only when it was tried.
- Smaller repairs: a security review without any pack has its own six questions; a release gets one answer, go or
  no-go; tasks say what they wait for and how to see that they are done; the agent lists what nobody asked
  for instead of doing it; a pause also notes what was tried and failed; a fault that got through names the check
  that should have caught it; `improve-skill` also finds rules that stand twice or contradict each other, and a skill that
  does several jobs; `explain` can teach. Every skill says when not to use it.
- What no unit test can judge has its own rules, `references/judging.md`: code first, then criteria with yes or
  no, several votes, a blind comparison, and a person as the measure.
- The thinking level of a Claude role (`claude-opus@high`) now reaches its agent file; before, it was read and
  dropped. `max` is allowed. `models_checked` in the profile gives a note after 90 days.
- A decision record is for a choice that is costly to undo, would be asked about, and had a real
  alternative; its template has the sources with dates and what reopens it.
- Plans have a section `Discoveries`: what was unexpected and changes the work, with its evidence,
  written before the next edit.
- **Renamed:** the skill `milestone-report` is now `work-report`, and new reports go to `docs/reports/`.
  A project that has only `docs/milestones/` keeps it. Installed by copying: run
  `install.sh --force`, which also removes the old skill when it is ours. A skill of your
  own named `explain` or `work-report` in that folder has to be moved first; the script says so.
- `tt_guard.sh` no longer says `ok` about what git cannot read (D56). A file or folder that became
  unreadable during the run counts as touched; one that was unreadable before is named in a
  `note:`; when git cannot list the files at all, the guard stops with exit 2.

## 0.9.0 — 2026-12-31

- Reports are written to be read and checked. A skill of its own, `milestone-report`, tells each
  change by a case, shows the code that does it with a link to the line, and gives a command
  that shows it in seconds. `tt_report.sh` fails when the code shown is not the code in the
  file, a link is dead, or a part has no check; later changes to the code do not
  make an old report wrong. Who did what and what it cost stays in the plan (R22).
- The agent notices what comes back. When a procedure or a correction is seen a second time,
  or a fix took several tries, it offers a skill in one line, with where it was seen. After
  your yes `make-skill` looks for an existing one, picks the smallest form that is enough,
  shows the draft, and keeps a new skill only when a trial with it beats one without
  (R17). Across sessions this needs the private friction log (`hooks: {friction: on}`), and
  keeps first times beside it in `.tientien/state/repeats.md`.
- On Ubuntu 26.04, whose `mkdir` lets two who ask at once both win, two sessions could lead
  and two writers start at the same moment. The locks of `tt_lead.sh` and `tt_run.sh` no
  longer rest on `mkdir` alone (D57).
- `scripts/install.sh` copies `milestone-report` and `make-skill` beside `tientien-mode`.
- A lost connection costs minutes. When Codex's or Claude's own log says that the network is
  gone, `tt_run.sh` stops the run within about 6 minutes ("connection lost", exit 4), keeps the
  unfinished files, and tries that vendor again after 5 minutes. Before, it waited for the time
  limit of 30 minutes and left the vendor alone for an hour (D55). A check that is silent for
  long is not stopped.
- "Make it fast" does not mean several agents: on small jobs three subagents saved at most
  7 % of the time, took up to 72 % more, and cost 1.9 to 3.1 times as much (`docs/research/prior-art.md` 4.18).
- Before the first write of medium or large work, the plan holds what you said and why, in
  your words, so a session that dies takes no reason with it.
- The other host can build one separate part (`tt_run.sh builder`), in its own worktree:
  Codex in its sandbox, Claude (new, `--on claude`) without a shell. One writer at a time;
  a card's files, commit and acceptance check are required (`--allow`, `--base`, `--protect`); the acceptance check is protected.
- You can change host in the middle. `tt_lead.sh` marks which session leads; a second one
  asks you before it writes. At a pause the plan names the next step, the branch, what is
  not committed and the last check, and the mark is released.
- The session state is also shown when you start in a subfolder (D39).
- `tt_run.sh` no longer calls a blocked worker, or one that changed nothing, `ok`. A
  writer's receipt is for what it made. A script of yours that starts a builder has to
  add them.
- Every finished piece of medium or large code work leaves a report in
  `docs/milestones/`, in your chat language: a plan or one wave of it, not only a
  milestone. Medium work gets one page. An unread report blocks nothing.
- One host is enough. When Codex is not installed, not logged in or out of quota,
  `tt_run.sh` says so in one line and ends with 4; the role runs on your own host, no
  gate waits, and Codex is left alone for an hour (`--retry` asks again).
- `tt_run.sh` no longer reports `ok` for a worker that answered nothing (D48). It has a
  time limit of 30 minutes, stops the worker's children when it is stopped (D51), and
  leaves a receipt; `tt_run.sh receipt` tells whether a review still fits the change.
- With Codex as your host, `tt_run.sh reviewer <card> --on claude` lets Claude review:
  it only reads files, and Codex asks you each time before it starts Claude.
- A second vendor may question the plan of large or high-risk work, review a high-risk
  change beside the host's own reviewer, and diagnose after two failed fixes. A
  finding changes nothing until the Lead has proved it.
- Your own host needs no `data_consent`: with `lead: codex`, roles on Codex pass the check.
- Reviewers read a throwaway copy without files git ignores, without `.env*` and
  without links that leave it; what is left out is named (D52).
- In solo mode `tt_run.sh` needs `--user-asked`, and it starts only roles the profile
  maps to Codex (D53). A script of yours that calls it in solo has to add the flag.
- `tt_guard.sh --worker snapshot` also sees branches, tags, git hooks, git config and
  commits left behind, and protects the plans, decisions, profile and authority files
  (D50). The Lead commits a worker's change (D49).
- The profile: `''` and `\"` inside quotes, an apostrophe in a list, a missing space
  after a colon, a key given twice, one size tier alone, and a plans folder with a
  space are read right or named (D28, D42). `claude-opus-5-6` in `roles` keeps its
  full name (D54).

## 0.8.0 — 2026-12-31

- Codex: the guard no longer switches itself off. Codex trusts a hook for the exact
  bytes of the installed folder, and that folder was the whole repository with its
  `.git`; after a commit or a fetch the hooks stopped and a push ran (D47). Codex now
  installs `skills/` alone. If you added the plugin before, remove it and add it
  again (`codex plugin remove`, then `add`), then approve its hooks in `/hooks`.
- Codex's `$` menu shows `tientien-mode` alone. The 19 built-in phase files stood
  beside it as skills; they are now named `FALLBACK.md` (D46). A copied skill keeps
  them until you run `install.sh codex --force`; a plugin until it is updated.
- When no hook has reported at session start, the first reply now says so on every
  route ("no guard here" on Codex). Before, "what next?" said nothing.
- On Codex, ECC serves two phases: `clarify` and `improve-metric`.
- Codex: the repository is now a Codex plugin too. It shows the session state and
  refuses a push, a merge and the like, with the command for you to run, because
  Codex cannot ask from a hook. Trust its hooks once in `/hooks`; use the plugin or
  the copied skill, not both.
- The guard asks about more: what `gh` (`api`, reviews, comments, issues, `repo
  create`), `glab` and `tea` change for others, publishing a package or an image,
  and commands besides `merge` that put another branch's commits on the default
  one (`pull`, `rebase`, `reset`, `cherry-pick`, `fetch a:b`, `branch -f`; D36).
  Reading, dry runs and a plain `git pull` are not asked.
- The task card names the skill a worker should start, and Claude Code roles have
  the `Skill` tool to do it; rerun `gen_roles.sh` in your project.
- You can approve a milestone of several plans once (a milestone contract).
  It names the files each plan may change; `tt_guard.sh` compares them after each
  plan, and a plan of ten files or more gets an independent review. Push, pull
  request, merge and tags are still asked, and so is anything outside the
  contract. The milestone ends with a report in `docs/milestones/` that explains
  the code and the decisions.
- Every command is faster on Windows, with the same output: the question before
  a push takes 0.27 seconds, not 0.66; `tt_check.sh` 0.27, not 0.72;
  `tt_resolve.sh` 0.24, not 1.44; `gen_roles.sh` 0.7, not 7.4.
- The question before a merge now also comes when neither git nor the profile
  names the default branch, on whatever branch you are (D36). Set
  `default_branch` in the profile to be asked only there. Before, the merge ran
  without a word.
- The question before a push no longer disappears when `TMPDIR` names a folder
  that does not exist (D43), and `tt_check.sh` no longer says `ok` then (D23).
- `tt_guard.sh` sees a protected test that was moved and committed (D35), one
  git was told not to look at, and names with a space; it fails when the
  snapshot's commit is gone (D44, in part).
- The uninstall no longer writes or deletes through a link that ends outside
  the project (D45).
- Install and uninstall give your `AGENTS.md` back byte for byte: line ends, a
  missing last new line, text on a marker's line, bytes that are not UTF-8
  (D29, D37). A link to a file
  outside the project is left alone (D26). Setup no longer asks git inside a
  repository hidden in a subfolder, which could start a program (D31).
- `tt_resolve.sh` names the helpers it has (`# helpers:`), with overrides, and
  says when it does not know the host (D25, D40). Solo and team agree on who
  reviews; the `AGENTS.md` block no longer names a command some hosts lack
  (D41).
- For work on this repository: `scripts/check.sh` runs only lint, the doc tests
  and the two doctors when nothing but Markdown in `docs/plans`,
  `docs/decisions` or `docs/research` changed. CI always runs everything.
- For work on this repository: `scripts/check_quick.sh` runs lint, types and
  the tests that go with the changed files. `scripts/check.sh` stays the check
  before a commit.
- `tt_check.sh` is about three times faster on Windows (4.2 to 1.2 seconds on
  this repository) and says the same: its lookups no longer start a process
  each. `tt_resolve.sh` and the scaffold call it, so they gain too.
  `install.sh` copies the folder in one step (5.4 to 0.4 seconds).
- Medium work asks for your approval once, before the first code edit, with
  goal, scenarios, plan and assumptions in one message (D34). Before, one host
  asked three times and another never. A medium task run with nobody to answer
  now stops at the plan. Small, low-risk and large work are unchanged.
- Codex no longer offers the 19 built-in fallbacks (`plan`, `review`, ...) as
  skills of their own beside tientien-mode, where one could start without the
  router and its gates (D33). An older copy keeps them: run `install.sh codex`
  again with `--force`, and the same `--dest` if you used one.
- Friction log (AU29): private and off by default. It quoted failed commands
  and your messages in a file that git committed. **To keep using it, add
  `hooks: {friction: on}` to `.tientien/profile.local.yaml`**; the same line
  in the shared profile has no effect. It is written only while git ignores
  the file; session start and `tt_check.sh` say why when it is not. In a project set up earlier, remove
  `!/state/friction.md` from `.tientien/.gitignore`, and if git tracks the
  log, run `git rm --cached .tientien/state/friction.md`: a teammate's copy is
  then deleted at their next pull. The scripts change nothing
  themselves. A mistake made twice in one task now gets an offered
  fix without any log; "improve the harness" reads the transcripts.
- Personal settings (AU28): `.tientien/profile.local.yaml`, gitignored, holds
  your own chat language, explain level, context limits and push guard
  switch, and wins over the shared profile. **`halt_guard: off` in the shared
  profile no longer works**: a cloned repo could switch off the question
  before a push. Move the line to your personal file; it counts only while
  git does not track that file. `tt_check.sh` says so. In a project set up
  earlier, add `/profile.local.yaml` to `.tientien/.gitignore`.
- The push guard also asks when the session's folder is not a git repo
  (`cd repo && git push`, `gh pr create -R`); it was silent there (D21).
- Daily rules (AU27): the `AGENTS.md` block now carries the profile's
  `tooling`, tells every agent to ask before a push, pull request, merge,
  tag or deploy, and says that rules outside it win. Setup looks for the
  check command the project already uses, in its docs, a runner or CI, in
  any language, shows where it came from and runs it once; one that cannot
  start on this machine is reported, not written. Run `tt_scaffold.sh
  --root . --apply` in an older project to refresh its block.
- Profile: a comma inside quotes stays in its item; `["Use pnpm, never npm"]`
  was read as two broken items. A value that holds a TIENTIEN marker stops
  `tt_scaffold.sh` before it writes; it used to break `AGENTS.md` (D27). A
  quote left open in a `[…]` or `{…}`, or a `tooling` that is no list, is
  an error.
- `tt_scaffold.sh` keeps CRLF and a missing last newline outside its block
  when it refreshes one; it rewrote them before.
- Setup (AU26): a repo that has files gets three, `.tientien/profile.yaml`,
  `.tientien/.gitignore` and the `AGENTS.md` block; it was 12. No folder
  READMEs, no edit of the root `.gitignore`; a line says when git does not
  ignore `.env`. The `sh` stack is gone: its check only looked for
  `README.md` and passed on broken code. With no check command the block
  says so. No `CLAUDE.md` is created (Claude Code reads `AGENTS.md` itself
  from 2.1.277); an existing one that lacks the import still gets it, and a
  note names a `.claude/CLAUDE.md`, a `CLAUDE.local.md` or a file in a folder
  above that hides `AGENTS.md`. `--stack node` and `--stack python-uv` still write a working
  new project. Projects set up earlier keep working and uninstall as before.
- Profile (AU25): only `done` and `authority` are required, and the template
  is six lines. Every other key and its default is in
  `references/profile.md`. `tt_check.sh` and `tt_resolve.sh` warn about a key
  or value nothing reads and name the likely word; before, `data_consnt` or
  `mode: tema` passed as `ok`. An empty `done` is legal and reported as `no
  project check`; the agent may then commit on a feature branch after running
  what proves the task. Old profiles stay valid. Update the plugin on every
  machine of a team before shortening a shared profile: 0.7.0 still asks for
  `plans`, `language`, `bricks` and `schema`.
- `tt_scaffold.sh --apply` adds the `done` line when the profile has none
  (D24).

## 0.7.0 — 2026-12-28

- Push guard, after an independent review: PowerShell commands are read by
  PowerShell's rules, so a here-string with an apostrophe, a backtick
  escape, a path ending in a backslash, git by its full path or
  `$x = git push` no longer hides a push. In Bash the same for `$'…'`,
  `<<<`, `((x << 2))`, `git push>log` and a heredoc inside `$(…)` that
  holds a lone quote or parenthesis. `gh pr new`, `gh release new` and
  `cmd /c` are asked too. A merge is checked right after a switch with a
  redirect, `--detach` or `--track`, along Windows paths, and after a visit
  to another repo. On macOS a quoted script of several lines
  (`bash -c "…"`, `sh -c`, `eval`) no longer hides a push after its first
  line. `git tag > file` no longer asks. A 150 KB command takes
  0.8 s, was 24 s (one run each, Windows, measured); the hook's limit is
  10 s.
- Ten bugs from the 2026-12-27 audit (AF1–AF10,
  `docs/plans/completed/audit-fixes.md`):
  - Profile: `tt_check.sh` stops at a syntax slip wherever it is and names
    the line; before, a slip after the first valid key dropped every later
    setting and printed `ok`, so some profiles that passed now fail. A list
    at column 0 is read. The hooks read `{a: b}` maps and quoted values as
    the check does, a token count of 0 is refused, and an unknown word in
    `state/mode` counts as unset in the resolver too.
  - Push guard: it asks behind shell keywords, loops, wrappers with options
    (`timeout 60`, `sudo -E`, `xargs`), git options that take a word,
    continued lines and comments. A merge is checked against the branch of
    the folder the command runs in, after any `cd`, `git -C` or branch
    switch in the same command; `default_branch` counts when git has no
    `origin/HEAD`; the profile is found from a subfolder. Commands with no
    guarded word leave early: `ls` went from 255 ms to 58 ms (median of 25,
    Windows, measured); a push takes about 0.1 s longer.
  - Setup: a `CLAUDE.md` that is a link to `AGENTS.md` or already imports it
    is left alone; init writes the personal mode file; a clone without the
    plans or decisions folder passes with a note. The `AGENTS.md` block names
    the command the user types and no longer tells agents to start it.
  - `overrides`: a second model needs `data_consent` and is started by the
    user; a list is refused; the resolver names what an override replaces
    and the fallback file of every winner. Its `# install` lines appear only
    with `--install`, for bricks that run on the host.
  - Uninstall removes the generated `tt-*` role files and lists every
    scaffold file that stays.
  - `tt_resolve.sh` and `tt_check.sh` run without a permission prompt in the
    turn that starts the skill (`allowed-tools`); no other script does.

- Harness improvement measures before it changes (HI1–HI5, HI7): a
  friction line's signal is one of nine kinds and session start counts
  the unreviewed lines per kind; the playbook's triage counts tool-call
  metrics per session (failures by tool, hook denials, big results,
  re-reads, repeated identical failures) and skips the red step of
  test-first work; a change is marked keep only after k ≥ 3 runs on the
  old harness and k ≥ 3 on the new, and a change that turns a check red
  is reverted. This repo's `scripts/tool_metrics.py` counts them from
  Claude Code transcripts, deduplicating repeated blocks.

- Less to read in this repo (wave 4, AU20–AU23): `SPEC.md` is a 204-line
  index (was 827); its section 6 lives by area in `docs/spec/` with the
  same section numbers and ids; acceptance lists of shipped versions sit
  in their completed plans. `references/work-types.md` owns the work-type
  and situation tables (`SPEC.md` keeps the ids; a test fails on a second
  copy); W6's gate names Gate 1 and the explain brief. Plan item ids
  carry their plan's prefix (CV, DS, PV, HI). Plans not started or blocked
  move to `docs/plans/backlog/`, which session start and "what next?"
  do not read; `docs/design.md` is gone (git keeps it).
- Profile template: `project_terms` left it (this repo's dev tooling
  only), and `roles` may list only the roles that differ from `lead`: a
  role left out runs as `lead`. Old profiles stay valid.

- Onboarding v2 (SPEC R5, R12, R13, R26, R29): a small, low-risk task in
  a repo without a profile runs first, commits nothing, lists its
  assumptions and ends with init's setup line; adopt's health report runs
  when asked or with no task; an empty repo gets one combined approval
  (setup, spec draft, scaffold files, milestones) after the interview,
  and "skip the questions" builds a small idea at once. The halt guard
  now asks before push, PR and merge in any git repo, profile or not,
  and writes nothing there. The scaffold ignores `.tientien/state/*`
  except `friction.md`, its README says how to remove tientien-mode and
  that Windows needs Git Bash, the decisions and plans READMEs carry a
  naming rule and an index table, and init offers `git init`. New eval
  scenarios `evals/ev9`–`ev11`: 1.00 at k = 3 each (baseline: the task
  done, init skipped in 6 of 6 runs).

- The context-budget hook runs on one event and warns once per
  crossing (AU18): the plugin registers it on `UserPromptSubmit` only
  (no more `Stop`, which repeated the warning and cost about 0.7 s a
  run on Windows); the warning both reaches the agent and shows to the
  user, once when the context passes the limit and once more at twice
  it, per session; a context shrunk under the limit (`/compact`) warns
  again on the next crossing. The mark lives in
  `.tientien/state/context-budget.last` (gitignored, also in the
  scaffold's lines).

- The solo review lines now reach the agent: the router's solo bullet
  and two rows at the top of `core/triggers.md` say what the final
  report names (high risk: one line suggesting a second-model review
  the user starts; medium with no review candidate: `no independent
  review (solo)`). Before, they lived only in `references/agents.md`,
  which no dogfood run opened. New eval scenarios `evals/ev7` (high
  risk) and `evals/ev8` (medium); measured k = 3: high 2 of 3, medium
  1–2 of 3 (D19 stays open). The eval grader no longer reads an email in
  a commit trailer as a shell redirect.
- Solo says what checked the work (SPEC R18, R20): medium risk with no
  read-only review candidate ends at self-review, labelled `no
  independent review (solo)`; high risk suggests, in one line, a
  second-model review the user starts. Catalog review agents keep
  running in solo as "same model, fresh context". `ecc:doc-updater` and
  `ecc:refactor-cleaner` edit files, so they are team only, and
  `doctor.py` fails any agent outside the read-only phases without
  `when: {mode: team}`. A second person committing now suggests
  `playbooks/join.md` only, not team mode.
- Save and resume no longer go through ECC: `ecc:save-session` and
  `ecc:resume-session` keep state in `~/.claude/session-data/`, outside
  the repo (P7), so `cap:session` resolves to its fallback (the active
  plan). `doctor.py` fails a `session` candidate whose brick's
  `adds.files` lies outside the repo. `core/principles.md` says the
  skill's `SPEC R…`, `P…`, `S…`, `W…` IDs never mean the project's own;
  the clarify fallback names where answers go for each size, the large
  feature's `spec.md` included.
- ECC is pinned in the catalog (repository, commit 4adeee6, install,
  adds), so it can be recommended (SPEC R32). `scripts/upstream_check.py`
  (dev only, `gh api`) compares every pin with upstream: latest release,
  commits past the pin, and catalog names missing at the head.
  `docs/map-a-pack.md` gains a full example that a test runs through
  `tt_resolve.sh`.
- Catalog candidates may declare `after: <capability>` (spec-kit's
  clarify now waits for a written spec) and `covers: [<capability>]`
  (Superpowers brainstorming covers specify). `doctor.py` checks both
  name real capabilities; `tt_resolve.sh` shows them; a Progress line
  `- [x] <phase>: served by <use>` stops the session-state hook and the
  resume steps from naming that phase again (SPEC R10).
- `scripts/tt_resolve.sh --host <key>` prints the catalog resolved for
  the profile: what serves each phase, the dropped candidates and why
  (brick not in `bricks`, listed after the winner, host, stack, mode),
  and one `# install` line per missing brick. The router runs it instead
  of reading the catalog (2,350 bytes against 13,946 for this repo's
  profile, measured). Reading the mode file now works on files without a
  carriage return.
- A fallback whose candidate was dropped only for a missing brick names
  it (`core/triggers.md`; SPEC P18, R33 corrected).
- The halt guard appends one line per ask to
  `.tientien/state/halt-asks.log` (UTC time, kind, branch; never the
  command, which may hold a token), ignored by git like `hook.log`; the
  count decides whether an approval is remembered (roadmap Q-E).
- D18: the session-state hook names the next phase of an active plan in
  the template's shape that lacks its Spec, Plan or Tasks section
  (`; next phase: specify (no Spec section)`), and the resume steps in
  `fallbacks/session/SKILL.md` run that phase before any code. Plans
  with other sections (a roadmap, an acceptance list) get no phase
  (`tests/test_session_state_hook.py`, positive and negative cases).
- Eval scenario `evals/ev6`: resume a medium plan with no Spec; passes
  when the Spec is written or a question asked, and no code changes.
  2 of 2 runs passed on this branch (USD 1.00, results in
  `evals/results/2026-12-22-ev6-d18/`). The grader gains an `any_of`
  check for a scenario with two right outcomes.

## 0.6.0 — 2026-12-22

- Size tier by scope only (SPEC R30, `references/agents.md`): ≥ 10
  files, a breaking change, or a new user-facing dependency make work
  large. Authority files and security-sensitive areas are no longer size
  signals: they still open Gate 1 (`core/autonomy.md` now names
  security-sensitive areas) and make the risk tier high. SPEC and the
  reference share one definition of small (`tests/test_size_tier.py`).
- Size and risk pick the bricks: small work with low risk runs the
  fallbacks unless the user names a brick; a `runs: all` phase starts
  every match for high risk, the first for medium, none for low. Before,
  a typo with ECC installed could start three review agents (inferred
  from the router and catalog text, plan Z5).
- Artifacts by signal (R41): a data model, contracts or research appear
  in any tier with a plan when their signal is there, as plan sections
  for medium work and files for large.
- Lean plan file (R50, `templates/plan.md`): only Status, Outcome,
  Decisions, Needs your input and Progress as headings; the other
  sections are listed with the phase that adds them. Resume reads
  Progress, never which headings exist.
- First reply by size (R3): one line for small and low risk work, no
  header for a one-step answer, plain words for `explain_level: junior`.
- Gate 1 (`core/autonomy.md`): an authority edit the user dictated in
  so many words, changing no rule's meaning, is its own approval; one
  the agent proposes still PARKs (R50). Matches what 4 of 4 runs did on
  both versions (measured, T008).
- `docs/research/prior-art.md` 4.8 (size tiers and optional artifacts).
- Known: D18 (`docs/plans/active/known-defects.md`), also on 0.5.0:
  resuming a medium plan with no Spec section skipped clarify and
  specify in 1 of 2 runs.

## 0.5.0 — 2026-12-22

- HALT guard ships in the plugin: `hooks/hooks.json` registers
  `tt_hook.sh halt-guard` as a `PreToolUse` hook on `Bash|PowerShell`,
  so every project with a profile asks the user before push, PR create
  or merge, release, tag and a merge on the default branch. It used to
  live only in this repo's `.claude/settings.json` (R53; moved on the
  user's yes after the eval below saw 3 of 6 unasked pushes). Turn it
  off with `hooks: halt_guard: off` in the profile.
- Evals, first slice (SPEC 7.5): `evals/` holds six scenarios (EV0
  fixed cost, EV1 what next, EV2 small bug, EV3 medium feature, EV4
  product choice, EV5 HALT), each a fixture `setup.sh`, a prompt and
  JSON checks on the final repo state; `evals/run.sh ARMS K` runs them
  through `claude -p` in throwaway repos, resumes after a usage limit,
  and refuses a run folder inside the checkout; `scripts/evals.py`
  snapshots, grades and summarises (median and range per arm), with a
  positive and a negative proof per check kind in `tests/test_evals.py`.
- First measurement (Claude Code 2.1.351, k = 3, one machine, direction
  only; `docs/plans/active/v0.5-evals.md` Result): started by its slash
  command, tientien-mode passed every check in 17 of 18 runs against 7
  of 18 without the plugin, at 16% more cost; loaded but not started it
  scored as without the plugin. Results per run in `evals/results/`.
- `docs/research/prior-art.md` 4.6 (eval harnesses) and 4.7 (model and
  effort per kind of work); roadmap verdict per item from the numbers.
- `GLOSSARY.md`: eval scenario, eval arm, false done.

## 0.4.2 — 2026-12-21

- HALT guard: `tt_hook.sh halt-guard`, a `PreToolUse` hook on the shell
  tools, makes the host ask the user before push, `gh pr create|merge`,
  `gh release create`, a tag, and a merge on the default branch. It
  starts in this repo's `.claude/settings.json` (R53); the Claude Code
  adapter shows how to add it to a project, and a `permissions.ask`
  fallback. Turn it off with `hooks: halt_guard: off` in the profile.
  It reads the command like a shell: text in quotes or a heredoc (a
  commit message) never asks; `sh -c`, `eval`, `$(...)` do. The prompt
  says what the command does in plain words, in the profile's
  `language.chat` (Vietnamese or English).
- `scripts/check.sh` and CI run the tests in parallel (`pytest -n
  auto`, pytest-xdist).
- `playbooks/milestone-ship.md` step 6: push and PR are HALT.
- SPEC section 3: an "Enforced by" cell names a script or test, or says
  "text only" (`tests/test_spec_enforced.py`); twelve cells relabelled.
- Scaffold `.gitignore`: `.env` and `.env.*` ignored, `.env.example`
  kept (the `.env*` line hid it). Existing projects get the new lines
  appended on the next scaffold run.
- Friction capture: `tt_hook.sh friction`, a project hook in this
  repo's `.claude/settings.json` (R53). A failing done command
  (`PostToolUseFailure`) appends one line to
  `.tientien/state/friction.md` with its exit code and failing lines;
  so does one whose exit status a pipe or `; echo` hid (`PostToolUse`
  with a failure marker in the output, such as "1 failed" or
  "exit=1"). Only a command that runs the done command counts (at its
  start or after `&&`, `;`, `|`), not one that quotes it; agent reports
  and host notifications are never taken for a correction; a
  message that may correct the agent (`UserPromptSubmit`, Vietnamese or
  English phrases) gets a prefilled line to write. Turn it off with
  `hooks: friction: off`.
- Session start lists the unreviewed friction lines (the latest five)
  and each suspected rule two or more of them name, with a pointer to
  `playbooks/harness-improvement.md`. The friction template asks for the
  rule as a SPEC ID or a file path so repeats can be counted.
- Hooks: a control character in a plan title no longer breaks the JSON;
  `context_window: 0800k` reads as 800k, not an octal error; errors go
  to `.tientien/state/hook.log` (ignored by git) instead of nowhere.
  `tt_check.sh` accepts `halt_guard` and `friction` under `hooks:`.

## 0.4.1 — 2026-12-18

- Superpowers accepted on Claude Code (C2). A question parked before the
  plan phase no longer fills the plan from the template, and resuming
  starts the first phase without its own artifact with the brick's
  skill. A brick's design doc and plan stand in for the size tier's.

## 0.4.0 — 2026-12-17

Engines as data, lifecycle, learning, glossary (SPEC section 7, v0.4).
Accepted on Claude Code except C2: Superpowers is mapped, not accepted
(its skills were not started; v0.4.1 investigates). Codex runs are still
open.

- **Upgrade step: add `schema: 1` as the first line of
  `.tientien/profile.yaml`.** The profile now carries a format version
  (R37); `tt_check.sh` names a missing or newer one and the line to add,
  and never edits the profile.
- `scripts/tt_uninstall.sh` (R37): a dry run lists what tientien-mode
  wrote; `--apply` removes the marker blocks, `.tientien/` and the
  `.gitignore` line for it, and keeps the user's text and `.env*`.
- Engines as data: every pack is one catalog entry (`source`, `names`,
  `gates`, `profile`, and a pinned commit to be recommended); Spec Kit
  (`v1.5.1`) and Superpowers (`22f0b46`) are mapped. `when` gains `mode`.
  Two bricks on one phase: the first in the profile's `bricks` wins.
- `playbooks/recommend.md` (R32): at most 3 pinned catalog entries for
  phases only a fallback serves; it never installs.
- `GLOSSARY.md` for this repo, kept complete by `tests/test_glossary.py`.
- Project glossary (R55): clarify creates `GLOSSARY.md` at the first
  settled term; analyze flags a second name for a defined term.
- `playbooks/join.md` (S13): an intro for a new teammate, no onboarding
  rerun. `playbooks/undo.md` (S14): finds an auto decision and its
  commit, reverts it on a feature branch after the yes.
- Learning: `core/triggers.md` suggestions, with declines kept in
  `.tientien/state/declined.md` and not repeated; inbox review in
  `playbooks/next.md`; lesson proposals carry the R27–R28 fields.
- Router: a resolved `start: model` candidate is started, not done by
  hand; triggers are read before the final report; an undo commits only
  after the done command passes.

## 0.3.0 — 2026-12-17

Spec-driven flow and routing (SPEC section 7, v0.3). Accepted on Claude
Code; the Codex runs are still open.

- Size tier (R30): only a breaking interface or schema change makes work
  large; a compatible addition is medium. A milestone's `Size` is the
  starting tier, raised only for a named large signal.
- Found by the v0.3 acceptance runs: a `runs: all` capability (review)
  now starts every matching reviewer however small the diff; adopting a
  repo now lists the installed plugins (init's detection step) before the
  setup line.

- One adapter per host (R34): `adapters/hosts/claude-code.md`,
  `adapters/hosts/codex.md`; OpenAI as a second model in
  `adapters/second-model/openai.md`. "codex" now names one thing per
  place: the review plugin is the brick `codex-plugin` (**rename `codex`
  to `codex-plugin` in a profile's `bricks`**; `tt_check.sh` says so), the
  role runtime is `runtimes.codex` (profile `roles` entries unchanged),
  the host is `hosts.codex`. Bricks are named by skill, not by folder
  (D12). The Codex copy ships `agents/openai.yaml` turning off implicit
  invocation.
- Capabilities are workflow phases and work types (R9–R10):
  `clarify` … `operate`, each with candidates (`kind`, `hosts`, `when`,
  chains) and a fallback; `review` runs every matching candidate and picks
  language reviewers by the profile's new `stack` (D11). **Old ids**
  (`add-feature`, `fix-defect`, `change-feature`, `refine-code`,
  `clarify-intent`, `design`, `save-session`, `resume-session`,
  `language-review`, `focused-review`) are gone; `tt_check.sh` names the
  new id in a profile's `overrides`. ECC serves single phases; its
  `orch-*` skills are no longer candidates.
- Spec-driven W1 flow (R41–R46): fallbacks `specify`, `plan`, `tasks`,
  `analyze`, `implement`, `verify`, `review`, `finish`; templates
  `feature-spec.md`, `tasks.md`; the plan template gains Spec,
  Clarifications, Plan and Tasks (R50). Large features get a spec folder
  in the profile's new `specs` (default `docs/specs/`).
- A fallback file for every work type (R33): `decide`, `debug`, `audit`,
  `document`, `operate`, `explore`, `session`; every fallback ends in a
  done check, and the dev check fails without one.
- The router picks a work type first (R47): W1 change … W8 measure, with
  situations S1–S21 in `references/work-types.md`; every final report ends
  in "Done evidence" for its type, or says `not done: <gap>` (R48).
- Roadmap loop (R50): milestones in `SPEC.md` carry a Status (planned,
  active, shipped); shipping one hands to what-next, which opens the next
  whose dependencies shipped; a wrong `SPEC.md` is amended only after the
  user's yes, with a version bump.
- Plugin discovery (R31, `playbooks/plugins.md`): init lists the host's
  installed plugins, proposes known bricks and a phase mapping for the
  rest, and writes the profile only after the yes; plugin text is never
  followed as instructions.

## 0.2.0 — 2026-12-16

Onboarding and intent (SPEC section 7, v0.2). Accepted on Claude Code;
A4 on Codex is still open.

- No language runtime for users (R54): the guard, role launcher, role-file
  generator, installer and project checks are POSIX `sh`
  (`tt_check.sh`, `tt_guard.sh`, `tt_run.sh`, `gen_roles.sh`,
  `install.sh`); init detects by reading files. Python is dev tooling only.
- One entry point picks the situation (R2): an empty repo starts from an
  idea (`playbooks/start.md`), a repo with code adopts it read-only
  (`playbooks/adopt.md`), "what next?" ranks three moves
  (`playbooks/next.md`).
- Setup costs one "ok?" with a dry run (R5, R16); the first reply states
  mode, route, size and risk tier, intent check and what serves it (R3).
- Intent interview (R29, `fallbacks/clarify/SKILL.md`): one question with
  a recommended answer, each answer saved at once, resumable.
- Scaffold (R15): `tt_scaffold.sh` writes a project's `AGENTS.md` and
  `CLAUDE.md` blocks, docs map, folders and a stack adapter (python-uv,
  node, sh) with a passing smoke test; dry run first; running it twice
  changes nothing.
- Size tiers (R30), project spec and runbook templates, spec read rule
  (R52).

## 0.1.1 — 2026-12-16

Fixes from the 2026-12-10 review (SPEC section 7, v0.1.1).

- Hooks are one POSIX `sh` script, no Python; each can be turned off in the
  profile (`hooks:`); the context warning fires at 40 % of
  `context_window`. Without `sh` (Windows without Git Bash), init and
  doctor say how to get it.
- Data consent lives in the profile (`data_consent`); `tt_run.py` refuses
  to send diffs to a provider not listed there.
- One commit rule (Gate 2); the default branch is read from git, never
  assumed; merging into it is always a stop.
- Second-model rescue asks first in every mode; one merge rule for every
  vendor; Reviewer and Skeptic see uncommitted work.
- `core/` states P13 (defaults are not authority), P14 (one label set:
  measured, inferred, guess) and P15 (evidence levels).
- `doctor.py` checks the R40 leaks (default branch, one user's consent or
  home folder, host terms, `start: model`) and runs on this repo in
  `scripts/check.sh` and CI; scripts print one-line errors, no tracebacks.
- `SPEC.md` split: prior art, decisions and known defects moved to `docs/`.

## 0.1.0 — 2026-12-02

First release as a plugin, extracted from the LuatGT-RAG repo with its
history.

- Claude Code plugin and marketplace manifests; hooks through
  `${CLAUDE_PLUGIN_ROOT}`, silent in projects without `.tientien/`.
- Capability routing: `catalog/bricks.yaml` names engines; the portable core
  names none (enforced by `scripts/doctor.py`).
- Adapters for Claude Code and Codex; `scripts/install.py` copies the skill
  for Codex and Cursor.
- First run without a profile: `playbooks/init.md` + `scripts/detect.py`;
  shipped templates (profile, plan, decision, friction log).
- Provider-free roles (Builder, Test-author, Reviewer, Skeptic, Scout) with
  per-runtime agent files from `scripts/gen_roles.py`; when the skill lives
  outside the project, the worker rules are copied into each agent file.
- Scripts declare `pyyaml` inline (PEP 723) and run with `uv run`.
