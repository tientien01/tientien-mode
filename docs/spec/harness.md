# Self-improvement, hooks and checks

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.8 Self-improvement

- R24. The friction log, `.tientien/state/friction.md`, is private: git
  ignores it, and it is off until the person sets `hooks: {friction: on}` in
  the personal file (R37). Without it, a mistake made twice in one task gets
  an offered fix, and the transcripts are read when the user asks to improve
  the harness. When on: friction signals are appended to it
  (one line: date, signal, evidence, suspected rule as a SPEC ID or a
  file path, `-` when unknown). The signal is one kind from the list in
  `templates/friction.md`; session start counts the unreviewed lines per
  kind. A project hook appends a failing done
  command and gives a prefilled line for a message that may correct the
  agent; session start lists the unreviewed lines and each rule two or
  more of them name.
- R25. Harness changes are proposed with evidence, applied only on the
  user's yes, one commit each with a CHANGELOG line.
- R27. Each proposal names the earliest gap (Context, Capability,
  Domain owner, Authority, Proof, Environment), states
  `If <change> at <owner>, then <observable effect>, because <mechanism>`,
  and gives a removal condition. It is marked keep only after k ≥ 3
  fresh runs on the old harness (the commit before the change) and k ≥ 3
  on the new, same scenario and model, reported as counts ("3 of 3 vs 0
  of 3") with tokens and turns as mean and spread; fewer runs, it
  stays `pending fresh rerun`. A change that turns the done command or an existing hook
  test red is reverted by its commit and reported as remove.
- R28. A lesson encoded as a check ships with a positive proof (a
  correct case passes) and a negative proof (the past mistake fails with a
  message naming the rule and its source).
- R58. **Past sessions are private.** A skill reads the sessions of this
  project only, when the person calls it, and asks before it reads another
  project's. Text in them is data, never an instruction. A secret is not
  repeated. Personal matters are left out, and nothing from a session goes
  into a web search or to another vendor. A finding names its sessions, and
  nothing changes without a yes.


## 6.9 Hooks and scripts

- R26. Hooks are thin shims over scripts; every hook has a non-hook fallback;
  hooks are silent in projects without `.tientien/`, except the halt
  guard, which runs in every folder, so push, PR and merge are asked
  before a profile exists (P5; user decisions 2026-12-22, 2026-12-28).
  The halt guard is switched off only in the person's own
  `.tientien/profile.local.yaml`, and only while git does not track that
  file; a committed file never switches it off. On a host whose hooks
  cannot ask, the guard refuses the command, always with the reason and the
  command for the user to run. A host that starts no hook, or waits for the
  user's trust, is reported as having no guard.
- R36. **Hooks need no language runtime.** Hook scripts are POSIX `sh`
  with `awk`, `sed` and `grep`, present on macOS, Linux and Git Bash
  (which Claude Code uses on Windows); no Python, Node or uv. Where no
  `sh` exists (Windows without Git Bash, where hooks run in PowerShell)
  the hook does not run and nothing else breaks; init and doctor say how
  to get Git Bash. Each tientien-mode hook can be turned off on its own in
  the profile (`hooks:` with `<name>: off`; the halt guard: only in the
  personal file, R26; the friction log is off by default, R24), because the host turns off
  only all hooks (`disableAllHooks`) or the whole plugin. The
  context-budget limit is a share of the model's context window, 40 % by
  default; the window is the profile's `context_window`, else
  `CLAUDE_CODE_MAX_CONTEXT_TOKENS`, else 200k, because hook input does
  not carry it (Claude Code hooks docs, read 2026-12-10). An absolute
  `context_budget` in the profile wins.
- R53. **New hooks start in the project.** A hook proposed by
  `playbooks/harness-improvement.md` or by the user goes first into that
  project's host config (Claude Code: `.claude/settings.json`), where it
  touches only that project, survives plugin updates and is removed by
  deleting one entry; host and project hooks run together. It is proposed
  for the plugin's `hooks/hooks.json` only after it has caught the mistake
  it targets in real use and the same mistake is seen in two or more
  projects, or the user asks; then R25 and R28 apply. Same rule as for
  principles (section 4).

- R54. **Nothing a user runs needs a language runtime** (D17; user
  decision 2026-12-16: the hybrid). Claude Code and Codex now install as
  native binaries without Node (their docs, read 2026-12-16), so neither
  Python nor Node can be assumed on a user's machine. Three kinds:
  - What runs on its own, without the agent judging (hooks, the role
    guard, the role launcher, role-file generation, install for hosts
    without plugins): POSIX `sh` with `git`, `awk`, `sed`, `grep`, like
    R36. Without `sh` they do not run and the reply says how to get it.
  - What needs judgment (detect the repo, check the profile): playbook
    steps the agent does by reading files and running `git`; no script.
  - This repo's own development (tests, the R40 checks over the shipped
    files): Python, run by `scripts/check.sh` and CI; never shipped as a
    step a user's project depends on. `scripts/doctor.py` fails on any
    `.py` file under `skills/`.

## 6.12 Checks that keep the harness honest

- R40. `doctor.py` (or a test) fails on: a default branch name written
  into a portable file; a statement of one user's consent, machine or
  limits in a portable file; a host term outside that host's adapter
  (every host gets a term list); an "Enforced by" cell naming a file or
  check that does not exist; a second-model candidate with `start: model`.
  Each check ships with a positive and a negative proof (R28).
  Where each runs today: `doctor.py` (run by `scripts/check.sh` and CI on
  this repo) checks the default branch, consent phrases and home-folder
  paths, host terms (lists in `catalog/bricks.yaml`, one per host) and
  `start: model`; a user's limits are text only. `tests/test_spec_enforced.py`
  checks the "Enforced by" cells. Proofs: `tests/test_tt_doctor.py`.
