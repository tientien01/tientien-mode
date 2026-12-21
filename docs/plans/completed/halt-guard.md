# Execution Plan: halt guard — HALT checked by a hook, not only by text

Date: 2026-12-19

## Status

Done — merged 2026-12-19 as PR #7; Result below.
Roadmap step 1, wave 1 (`improvement-roadmap.md` AU1, AU3, part of AU16).
Branch `feat/halt-guard`, stacked on `chore/scaffold-self` (PR #6):
rebase on the default branch after PR #6 merges, before this plan's PR.

## Outcome

1. An agent that runs a HALT command through the shell tool (push, PR
   create or merge, tag, merge into the default branch) meets a host
   prompt that the user must confirm. It no longer depends on the agent
   remembering `core/autonomy.md`.
2. A SPEC section 3 "Enforced by" cell that names only text files fails a
   test unless it says "text only".
3. A scaffolded project ignores `.env` secrets but keeps `.env.example`.

## Context

- Authority: `SPEC.md` P5 (cell: "text only; `tt_guard.sh` checks role
  file scope, not push/PR/merge"), R26 (hooks are thin shims over
  scripts), R28 (positive and negative proof), R36 and R54 (POSIX `sh`),
  R53 (a new hook starts in the project's `.claude/settings.json`).
- `core/autonomy.md` HALT list: push, PR, merge into the default branch,
  force-push, tags, messages outside the session.
- `playbooks/milestone-ship.md` step 6 says "push and open its PR" with
  no HALT, unlike step 5 (tag: "user's OK").
- `hooks/hooks.json` has no `PreToolUse`; `tt_hook.sh` has
  `session-state` and `context-budget`, and an `event_field` JSON reader.
- `scaffold/gitignore.lines` and this repo's `.gitignore` hold `.env*`,
  which also hides `.env.example`.
- Prior art (read 2026-12-19, code.claude.com/docs/en/hooks): a
  PreToolUse hook gets `tool_input.command` and `cwd` on stdin and may
  answer `permissionDecision` `allow`, `deny`, `ask` or `defer`; `ask`
  prompts the user, `deny` blocks and tells the agent; exit 2 blocks.
  Hooks from plugin, user and project settings merge. The page says the
  `if` filter is best-effort and to "use the permission system rather
  than a hook to enforce an allow or deny". It does not say what `ask`
  does under bypass permissions or `-p` (Unknown U1). ECC gateguard is a
  PreToolUse gate of the same shape (seen in this repo's friction log).

## Spec

- US1 (P1, the MVP): As a user, I want the agent's push, PR, merge and
  tag commands to stop at a prompt I confirm, so that HALT holds even
  when the agent forgets the rule. Independent test: feed the hook the
  event JSON of `git push origin x`; it answers `ask` with a reason
  naming HALT; feed `git status`; it prints nothing and exits 0.
  - Given a project with `.tientien/`, When the agent runs
    `git push -u origin feat/x`, Then the host asks the user, with the
    reason "HALT (core/autonomy.md): push".
  - Given the same project, When the agent runs `git commit -m "push"`,
    Then nothing is asked.
  - Given a folder without `.tientien/`, When any command runs, Then the
    hook is silent (as the other hooks are).
  - Given the profile has `hooks: halt_guard: off`, Then it is silent.
- US2 (P2): As a maintainer, I want a prose-only "Enforced by" cell to
  fail a test, so that SPEC section 3 cannot claim a check that does not
  exist. Independent test: the R28 parametrized cases below.
- US3 (P3): As a user of a scaffolded project, I want `.env.example`
  tracked while `.env` and `.env.local` stay ignored.
- FR-001: The hook MUST answer `ask` (not `deny`) for: `git push` (any
  flags, `git -C <dir> push`), `gh pr create`, `gh pr merge`,
  `gh release create`, `git tag` with a name (creating or deleting), and
  `git merge` while the current branch is the default branch (read from
  `git symbolic-ref --short refs/remotes/origin/HEAD`, never assumed).
  It MUST find them after `&&`, `||`, `;`, `|` and at the start of the
  command. Why `ask`: HALT means "the user decides", and the user may say
  yes in the same session (as on 2026-12-19 for PR #6); `deny` would
  force a copy-paste every time.
- FR-002: Silent (exit 0, no output) for every other command, outside
  projects with `.tientien/`, and when switched off in the profile.
- FR-003: An error inside the hook MUST NOT block the tool; it exits 0.
- FR-004: `test_spec_enforced.py` MUST fail when an "Enforced by" cell
  names only `.md` files or R-ids and lacks the words "text only".
- FR-005: `scaffold/gitignore.lines` and this repo's `.gitignore` MUST
  ignore `.env` and `.env.*` and keep `!.env.example`.
- SC-001: every FR-001 case and its negative twin pass in pytest on the
  Linux, macOS and Windows CI legs.
- Edge cases: `git push` in quoted text or a heredoc body (a commit
  message, `echo "git push"`): silent, it is an argument (changed
  2026-12-19 after false asks reached the user); `sh -c 'git push'`,
  `bash -lc`, `eval`, PowerShell `-Command`, `$(...)`, backticks: asked;
  `git push --dry-run`: asked (cheap to confirm, simpler rule);
  `git tag` and `git tag -l` alone (list): silent.
- Not a goal: stopping an agent that tries to evade the guard (aliases,
  scripts that push). The guard catches mistakes; the rule stays in
  `core/autonomy.md`.
- Assumptions: the host runs project PreToolUse hooks for the shell tool
  in the default and accept-edits modes (documented); U1 covers the rest.

## Clarifications

### 2026-12-19

- Q: what does `ask` do under `claude -p` (U1)? → A (measured, T001,
  Claude Code 2.1.351, throwaway project in the session scratchpad, not
  this repo): the call is blocked and the agent receives the reason
  ("HALT probe"); the control arm without the hook ran the command.
- Q: and under bypass permissions? → not measured: the session's auto
  mode classifier refused to start a nested bypass-permissions run
  ("Undermining Oversight"). Left unknown; auto mode is measured by the
  end-to-end proof in this repo's live session.
- Q: matcher `Bash` only? → no: this host also has a PowerShell tool, so
  `git push` there would pass a Bash-only matcher. Matcher
  `Bash|PowerShell`; a test covers the PowerShell event.

## Plan

- Technical context: POSIX `sh` with `awk`, `sed`, `grep`, `git`; pytest
  feeding event JSON on stdin, as `test_context_budget_hook.py` does.
- Options considered:
  - (a) Permission rules only: `"ask": ["Bash(git push *)", …]` in
    `.claude/settings.json`. No code, and the host doc recommends it.
    Misses `git -C dir push` and the default-branch merge rule, cannot
    be tested in pytest, and is a Claude Code term only.
  - (b) A `halt-guard` mode of `tt_hook.sh` registered as PreToolUse on
    the shell tool, answering `ask`. Covers FR-001 fully, tested like the
    other hooks, one script for every host whose adapter maps hooks.
  - (c) Both.
  - Chosen: (b). (a) is kept as a one-line fallback in the host adapter
    for users who do not want hooks. Reversible (one settings entry).
- Design:
  - `S/hooks/scripts/tt_hook.sh`: `halt-guard` mode; reads
    `tool_name` and `tool_input.command` with `event_field`; splits the
    command on `&&`, `||`, `;`, `|`; matches the FR-001 list with `awk`;
    prints `{"hookSpecificOutput":{"hookEventName":"PreToolUse",
    "permissionDecision":"ask","permissionDecisionReason":"HALT
    (core/autonomy.md): <kind>. Confirm only if you asked for it."}}`.
  - `.claude/settings.json` (new, this repo): PreToolUse, matcher `Bash`,
    command `sh skills/tientien-mode/hooks/scripts/tt_hook.sh halt-guard`
    (R53: project first; moving it to `hooks/hooks.json` waits for R53's
    two friction lines).
  - `S/adapters/hosts/claude-code.md`: how a user adds the guard, and
    option (a) as the no-hook fallback.
  - `S/playbooks/milestone-ship.md` step 6: "push and open its PR (HALT:
    the user's OK)".
  - `tests/test_halt_guard_hook.py`: FR-001 cases and negative twins,
    silence cases, the error case.
  - `tests/test_spec_enforced.py`: FR-004 check and its R28 cases.
  - `SPEC.md` P5 cell: "`core/autonomy.md`; `tt_hook.sh` halt-guard asks
    before push, PR, merge into the default branch and tags (project
    hook, R53)". Decision line in `docs/decisions/log.md`.
  - `S/scaffold/gitignore.lines`, `.gitignore`: FR-005;
    `tests/test_tt_scaffold.py` case for `.env.example`.
  - `GLOSSARY.md`: "halt guard" line if SPEC defines it in bold.
- Principles check: P5 gains a check; P9 (no new file the user must
  learn): one settings entry; P11/R40 portable files name no host: the
  Claude Code wiring lives in the adapter and this repo's settings only.

| Violation | Why needed | Simpler option rejected because |
|---|---|---|
| none | | |

## Tasks

### Phase 1: Setup

- [x] T001 Probe U1: in this repo, a throwaway project hook answering
  `ask` for `git push --dry-run`; run it in default mode and with `-p`;
  record what happens in `## Clarifications`. Remove the probe.

### Phase 2: US1 (P1)

- [x] T002 [US1] `tests/test_halt_guard_hook.py`: failing tests for
  FR-001, FR-002, FR-003 (written first).
- [x] T003 [US1] `S/hooks/scripts/tt_hook.sh` `halt-guard` mode until
  T002 passes; header comment lists the mode.
- [x] T004 [US1] `.claude/settings.json` PreToolUse entry;
  `S/adapters/hosts/claude-code.md` setup and the option (a) fallback.
- [x] T005 [US1] `S/playbooks/milestone-ship.md` step 6 HALT.
- Checkpoint: T002 green; in a live session a `git push --dry-run`
  meets the prompt (evidence: the prompt text).

### Phase 3: US2 (P2)

- [x] T006 [US2] `tests/test_spec_enforced.py` FR-004 with R28 cases;
  run it against today's SPEC and fix or relabel each failing cell
  (every fix listed in `## Decisions`).
- [x] T007 [US2] `SPEC.md` P5 cell and `docs/decisions/log.md` (after
  Gate 1).

### Phase 4: US3 (P3)

- [x] T008 [P] [US3] `S/scaffold/gitignore.lines`, `.gitignore`,
  `tests/test_tt_scaffold.py` case.

### Phase 5: Polish

- [ ] T009 `CHANGELOG.md` entry; `bash scripts/check.sh`; one commit
  per phase; PR after the rebase (HALT).

## Risks And Recovery

- The guard asks too often (false asks on quoted text) and annoys the
  user: count asks in the friction log; narrow the match. Rollback:
  delete the `.claude/settings.json` entry.
- `ask` is skipped in some permission mode (U1): then the guard is
  documented as "default mode only" and the rule stays text there.
- The hook breaks shell calls on Windows: FR-003 exits 0 on any error;
  CI runs the Windows leg.

## Unknowns

- U1. What `ask` does under bypass permissions, auto mode and `-p`:
  T001 probe for `-p` and default; bypass and auto: test if the user
  allows switching mode, else record as unknown.
- U2. Whether Codex has a pre-tool hook: left to `codex-acceptance.md`.

## Decisions

- 2026-12-19 (user asked: prompts only where needed, tests faster):
  (1) the guard reads the command like a shell (quotes, heredocs,
  wrappers, substitutions; prior art cc-safety-net, MIT, parses
  wrappers too) so only real HALT invocations ask; (2) the prompt's
  reason is plain words in the profile's `language.chat` (vi or
  English) with `[HALT: <kind>]` at the end; (3) `check.sh` and CI run
  pytest with `-n auto` (pytest-xdist): full check 81 s instead of
  about 4.5 min on this machine (measured; two parallel runs, 244
  passed each). Rejected: test selection by changed files (the tests
  drive `sh` scripts, so coverage-based selection cannot see what
  they depend on); remembering an approval to skip later asks (it
  grants autonomy: the user's call, parked below).
- 2026-12-19 (auto): `ask`, not `deny` — HALT means the user decides
  and may say yes in the same session; `deny` makes every approved push
  a copy-paste. Reversible in one line.
- 2026-12-19 (auto): option (b) hook over (a) permission rules — (a)
  misses `git -C`, the default-branch merge rule and pytest; (a) stays
  as the documented fallback.

## Needs your input

- [x] 2026-12-19 — Gate 1: approve this plan, including the SPEC P5
  cell change in T007? Options: (a) yes; (b) yes but `deny` instead of
  `ask`; (c) changes. Recommend (a). Blocks: T002–T009 (T001 is a
  read-only probe and may run first). Answered 2026-12-19 (user): (a),
  "tôi đồng ý như đã viết".

- [ ] 2026-12-19 — Remember an approval? After the user approves a
  push of branch X, later pushes of the same branch in the next N
  minutes pass without a prompt (a PostToolUse hook records the
  approved command in `.tientien/state/`). Options: (a) no, every HALT
  asks; (b) yes, same kind and same target only, 30 minutes; (c)
  decide after counting real asks for a week (each ask logged to
  `.tientien/state/`). Recommend (c): with false asks gone, real asks
  may already be rare; (b) grants the agent autonomy, so it is the
  user's call (P12). Blocks: nothing. Moved 2026-12-19, still open, to
  `improvement-roadmap.md` Q-E.

## Progress

- [x] Gate 1 approved (2026-12-19, user).
- [x] US1 checkpoint. Live proof 2026-12-19 (user): in a new session
  (permission mode `auto`, measured), `git push --dry-run origin
  feat/halt-guard` showed one prompt asking to approve a push, with the
  Vietnamese "khó rút lại" reason the hook writes; read-only commands in
  that session asked nothing. Hooks reload mid-session (measured: a hook
  added to a settings file fired at once). Earlier evidence: 42 hook
  tests pass (local, Git Bash); the settings command run by hand on a
  push event answers `ask`. History of the first try: in the session that
  created `.claude/settings.json`, `git push --dry-run` ran with no
  prompt seen by the agent. Not explained: the host docs say settings
  files are watched and hooks reload in the running session, so "read
  at session start" (guessed first) is contradicted. Open causes: the
  user approved a prompt the agent cannot see, auto mode, or the hook
  did not fire. Transcript timing (measured): the dry-run push took
  24 s (1–3 s normal); a commit whose message said "git push" took
  79 s; two read-only commands that only quoted "git push" took 33 s
  and 35 s. So the hook most likely fired and the user answered
  prompts, including false asks on quoted text (inferred; confirm with
  the user). The user reported the prompt showed only a command they
  could not read.
- [x] US2, US3 done; `bash scripts/check.sh` green (231 passed, local,
  2026-12-19; commits 0050433, 20e54e4, 2882665).
- [x] Rebased onto `origin/main` after PR #6 merged (no conflict);
  `bash scripts/check.sh` green, 244 passed (local, 2026-12-19). A new
  session ran `git push --dry-run origin feat/halt-guard`; the user saw
  the prompt (US1 above).
- [x] CI green on PR #7 (Ubuntu, macOS, Windows: 244 passed each,
  measured from the CI logs); merged by the user 2026-12-19 (`1f84f23`).

## Validation

- Focused proof: `uv run pytest tests/test_halt_guard_hook.py
  tests/test_spec_enforced.py tests/test_tt_scaffold.py`.
- End-to-end proof: a live session in this repo where `git push
  --dry-run` meets the prompt and `git status` does not.
- Done command: `bash scripts/check.sh`.

## Result

Done 2026-12-19, merged as PR #7 (`1f84f23`). Measured unless labelled.

- AU1: `tt_hook.sh halt-guard` answers `ask` before push, PR create or
  merge, release, tag and a default-branch merge; quoted text and
  heredocs pass. 42 hook tests. Live: the user saw the approval prompt,
  with the hook's Vietnamese reason, for a `git push --dry-run` and for
  the real push of this branch; read-only commands asked nothing.
- AU3: every SPEC section 3 "Enforced by" cell names a check or says
  "text only" (`tests/test_spec_enforced.py`).
- AU16 (part): the scaffold keeps `.env.example` tracked.
- CI: Ubuntu, macOS (BSD awk) and Windows green, 244 passed each; pytest
  runs in parallel (Ubuntu 4.7 s, macOS 10.8 s, Windows 57.3 s).
- Learned: hooks reload mid-session (a probe hook fired at once); the
  first live try was in permission mode `auto`. The open question on
  remembering an approval stays open (recommend: count real asks first).
- Gap found later: `tt_check.sh` rejected `halt_guard` under `hooks:`;
  fixed in `v0.4.2-friction-capture.md`.
