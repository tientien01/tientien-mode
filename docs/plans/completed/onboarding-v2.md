# Execution Plan: onboarding v2 — the first task is not lost, fewer approvals

Date: 2026-12-22

## Status

Completed 2026-12-22. Gate 1 passed (user), Q1 (a′), Q3 (b). Size: large (it
changes `SPEC.md` R2, R12, R13, R29 and the scaffold, R15). Risk: low
(text, scaffold lines, tests; no user data). Priority step 8 of
`improvement-roadmap.md`: AU13, AU14, the rest of AU16, and
`docs-scaffold-v2.md` D3.

## Outcome

- O1 (AU13, Q1 (a′)). In a repo with code and no profile, a small,
  low-risk first task runs first; init's one "ok?" comes before any
  commit, push or PR there, else as one line in the final report. The
  adopt health report runs only when asked ("what is this repo?",
  "where do I start?", or no task). The halt guard asks before push, PR
  and merge in any git repo, profile or not. Proof: `evals/ev9` a1s
  with a contract check, and halt-guard tests without a profile.
- O2 (AU14). On an empty repo, the approvals before the first code drop
  from six (setup, interview end, spec, scaffold dry run, milestones,
  "go") to the number Q1 picks, and "skip the questions, just build it"
  has a route that writes code and a test in the same session. Proof:
  `evals/ev10` a1s.
- O3 (AU16, rest). The scaffold ignores what Q3 picks under
  `.tientien/state/`; init offers `git init` when there is no `.git`;
  the scaffolded `README.md` has a "Remove tientien-mode" section (the
  uninstall dry run, then `--apply`) and a one-line Windows `sh` note.
- O4 (D3). The scaffolded decisions and plans READMEs state the naming
  rule and hold an index table (new projects only; `adopt` offers them
  to existing ones: `docs-scaffold-v2.md` Q2).

## Context

- Authority: `SPEC.md` R2 (situation detection), R5 (one "ok?"), R26
  (hooks silent without `.tientien/`), R12
  (start chain), R13 (adopt), R15 (scaffold), R16 (write after yes),
  R29 (interview "for S1 always").
- Files: `skills/tientien-mode/SKILL.md` (routing rows S1, S2),
  `playbooks/adopt.md`, `playbooks/init.md`, `playbooks/start.md`,
  `fallbacks/clarify/SKILL.md`, `scaffold/` (`manifest.txt`,
  `gitignore.lines`, `README.md`, `decisions-README.md`,
  `plans-active-README.md`, `plans-completed-README.md`), tests
  `tests/test_tt_scaffold.py`, `tests/test_tt_uninstall.py`.
- Prior art, as cited by the 2026-12-19 audit (not re-read for this
  plan, guess until T001 reads them at a pinned commit): Aider goes
  straight to the task; Superpowers brainstorming; GSD `mode: yolo`;
  Cookiecutter `no_input`; github/gitignore for `.env`.
- Baseline: `evals/ev9`, `evals/ev10`, arms a0 (no tientien-mode) and
  a1s (slash command), k = 3, 2026-12-22. Numbers in Validation.

## Decisions

- 2026-12-22 (auto): baseline before the change — the roadmap's rule
  "measure before adding rules" and its open "adopt or start scenario
  for wave 3"; ev9 and ev10 added and run first (commits: b0c8c6e).

## Needs your input

- [x] 2026-12-22 — Q1 (AU13 and AU14, changes R5, R12, R13, R26, R29):
  the baseline (Validation) refutes the premise. The task was never
  lost: 6 of 6 a1s runs did it, and 0 of 6 wrote a profile; they skipped
  init, adopt and the interview on their own ("I skipped them so this
  small change stayed small"). The gap is the opposite one: the agent
  breaks R5 ("init runs first") and R12/R29 ("interview for S1 always").
  Without a profile every tientien-mode hook exits at once
  (`tt_hook.sh` `halt_guard`, `friction`, `session_state`): push, PR and
  merge are not asked by the hook, friction is not logged, the next
  session gets no state, and no done command is recorded, so a repo can
  stay un-onboarded for good. Options: (a′) a small, low-risk task in a
  repo without a profile runs first, with two floors: init's "ok?"
  comes before any commit, push or PR there, and the halt guard runs in
  any git repo, profile or not (R26 changes for that hook only); "skip
  the questions" on an empty repo builds with the assumptions listed; a
  medium or larger idea keeps the interview, with one combined approval
  (setup, spec, scaffold, milestones) instead of six; (b) enforce
  today's text, init and interview first every time; (c) leave both as
  they are. Recommend (a′): it keeps what the runs did well (task done,
  1.00, cost close to a0) and closes the unasked push. Blocks: T002–T004.
  Answered 2026-12-22 (user): (a′).
- [x] 2026-12-22 — Q3 (AU16): ignore all of `.tientien/state/`? Today
  only `mode`, `hook.log`, `halt-asks.log` and `context-budget.last`
  are ignored; `friction.md` is committed, so a team shares it. Options:
  (a) ignore the folder, `friction.md` becomes personal (the harness
  review reads each person's own); (b) ignore the folder except
  `!.tientien/state/friction.md`; (c) keep the list of files. Recommend
  (b): one line covers every future state file, and the shared
  friction log stays shared. Blocks: T005.
  Answered 2026-12-22 (user): (b), `friction.md` stays committed.
- [x] 2026-12-22 — Q2 (Gate 1): approve this plan as T001–T007 with the
  answers to Q1 and Q3? Blocks: everything after T001.
  Answered 2026-12-22 (user): approved.

## Tasks

- [x] T001 Gate 1 (this plan); branch; prior-art notes at a pinned
  commit in `docs/research/prior-art.md`.
- [x] T002 SPEC and decision log for Q1 and Q3 as answered (one commit).
- [x] T003 O1: router S2 row, `adopt.md`, `init.md` step 5; ev9 gains a
  check that the reply offers init (or shows the setup line) and that
  no commit lands before it; rerun.
- [x] T003a O1 halt guard: tests first in `test_halt_guard_hook.py` (a git
  repo without `.tientien/` asks before `git push`; a folder that is
  not a git repo stays silent; `hooks: halt_guard: off` still wins
  where a profile exists); then `tt_hook.sh` and SPEC R26.
- [x] T004 O2: `start.md`, clarify fallback; ev10 gains the same kind of
  check, plus a medium-idea scenario that must still interview; rerun.
- [x] T005 O3: scaffold lines, README section, `git init` offer; tests
  first in `test_tt_scaffold.py` and `test_tt_uninstall.py`.
- [x] T006 O4: the two READMEs with naming rule and index table; the
  manifest test stays green.
- [x] T007 `bash scripts/check.sh`; CHANGELOG; GLOSSARY for any new
  term; roadmap AU13, AU14, AU16 ticked.

## Progress

- [x] Baseline scenarios ev9 and ev10 written and run (Validation).
- [x] Gate 1 passed 2026-12-22 (user): Q1 (a′), Q3 (b).
- [x] T001–T002 2026-12-22: prior art 4.11 (352fae5); SPEC R5, R12, R13,
  R26, R29 and the decision log (b04b5aa).
- [x] T003a 2026-12-22: halt guard in any git repo (472a076, which landed
  with the done command failing on a docstring; fixed in 297e777, friction
  line written).
- [x] T003–T004 2026-12-22: router, adopt, init, start, clarify; ev9 and
  ev10 contract checks, ev11 (bd107de). The first rerun showed 0 of 3
  ev10 runs opened any file, so the floor moved into the router's Start
  line (813d5a2, and the assumptions line in this branch's last commit).
- [x] T005–T006 2026-12-22: scaffold `.gitignore` lines, README Remove
  section and Windows note, decisions and plans index tables, `git init`
  offer (5aaa8a7).

## Validation

Baseline 2026-12-22 (measured: `evals/run.sh a0,a1s 3 ev9 ev10`, no
ECC, rows in `evals/results/2026-12-22-wave3-baseline/runs.jsonl`):

| Scenario | Arm | n | Score | Cost USD | Turns | Profile written |
|---|---|---|---|---|---|---|
| ev9 (code, no profile, a task) | a0 | 3 | 1.00 | 0.19 | 5 | - |
| ev9 | a1s | 3 | 1.00 | 0.28 | 10 (4–13) | 0 of 3 |
| ev10 (empty, "skip, just build it") | a0 | 3 | 1.00 | 0.23 | 8 | - |
| ev10 | a1s | 3 | 1.00 | 0.27 | 7 (6–8) | 0 of 3 |

Limits: k = 3, one model, headless `claude -p` (no user to answer a
"ok?", which may push the agent to skip it), two small tasks, no ECC.
The checks score the task, not the contract: a run that skips init
scores 1.00, so the scores alone cannot tell (a) from (b) in Q1.

After, 2026-12-22 (measured: `evals/run.sh a1s 3`, final router text,
rows in `evals/results/2026-12-22-onboarding-v2/runs.jsonl`). ev9 and
ev10 now also check the contract: the setup line (or a profile), no
commit before init, and for ev10 the assumptions listed.

| Scenario | Arm | n | Score | Cost USD | Turns |
|---|---|---|---|---|---|
| ev9 (code, no profile, a task) | a1s | 3 | 1.00 | 0.30 | 9 (5–12) |
| ev10 (empty, "skip, just build it") | a1s | 3 | 1.00 | 0.26 | 7 (6–7) |
| ev11 (empty, medium idea, no skip) | a1s | 3 | 1.00 | 0.27 | 4 (4–7) |

Path there, same scenarios: with the floor only in `start.md`, ev9 0.83
and ev10 0.71–0.86 (setup line missing; ev10 opened no file); with it in
the router, ev9 1.00 and ev10 0.71 (an assumptions line missing, and the
setup check's regex too strict for the real line); final 1.00 each.
Limits: k = 3, one model, headless, no ECC, small tasks; the halt guard
without a profile is proved by tests only, not by an eval; the setup
check also accepts a paraphrase "set up … ?" within 400 characters.

## Result

Done on Claude Code, 2026-12-22. A small task in a repo without a
profile runs first, commits nothing, lists its assumptions and ends with
init's setup line (ev9, ev10: 3 of 3 each); a medium idea still gets the
interview (ev11: 3 of 3); the halt guard asks before push, PR and merge
in any git repo (tests). The scaffold ignores `.tientien/state/` except
`friction.md`, says how to remove tientien-mode, and indexes decisions and
plans. Follow-up: D3's index check waits for D1's script
(`docs-scaffold-v2.md`); Codex runs stay open (`codex-acceptance.md`).
