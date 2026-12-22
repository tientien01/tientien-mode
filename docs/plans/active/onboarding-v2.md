# Execution Plan: onboarding v2 — the first task is not lost, fewer approvals

Date: 2026-12-22

## Status

Active — waiting for Gate 1 and three answers below. Size: large (it
changes `SPEC.md` R2, R12, R13, R29 and the scaffold, R15). Risk: low
(text, scaffold lines, tests; no user data). Priority step 8 of
`improvement-roadmap.md`: AU13, AU14, the rest of AU16, and
`docs-scaffold-v2.md` D3.

## Outcome

- O1 (AU13). In a repo with code and no profile, a first message that is
  a task gets init's one "ok?" and then the task, in the same session.
  The adopt health report runs only when asked ("what is this repo?",
  "where do I start?", or no task). Proof: `evals/ev9` a1s.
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

- Authority: `SPEC.md` R2 (situation detection), R5 (one "ok?"), R12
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

- [ ] 2026-12-22 — Q1 (AU13 and AU14, changes R5, R12, R13, R29): the
  baseline (Validation) refutes the premise. The task was never lost:
  6 of 6 a1s runs did it, and 0 of 6 wrote a profile; they skipped init,
  adopt and the interview on their own ("I skipped them so this small
  change stayed small"). The gap is the opposite one: the agent breaks
  R5 ("init runs first") and R12/R29 ("interview for S1 always") when
  the task is small or the user says "skip". Options: (a) make the
  authority match the behaviour, with a floor: a small, low-risk task
  in a repo without a profile runs first, and the final report offers
  init in one line (setup line and dry run on the yes); "skip the
  questions" on an empty repo builds with the assumptions listed, and
  a medium or larger idea keeps the interview, in one combined approval
  (setup, spec, scaffold, milestones) instead of six; (b) enforce
  today's text (init and interview first, every time), with a check in
  ev9 and ev10 that a profile or a setup line appears; (c) leave both
  as they are until a larger scenario shows harm. Recommend (a): it
  keeps what the runs did well (task done, 1.00, cost close to a0) and
  puts back a written rule the agent can follow, so the same skip is no
  longer a silent breach. Blocks: T002–T004.
- [ ] 2026-12-22 — Q3 (AU16): ignore all of `.tientien/state/`? Today
  only `mode`, `hook.log`, `halt-asks.log` and `context-budget.last`
  are ignored; `friction.md` is committed, so a team shares it. Options:
  (a) ignore the folder, `friction.md` becomes personal (the harness
  review reads each person's own); (b) ignore the folder except
  `!.tientien/state/friction.md`; (c) keep the list of files. Recommend
  (b): one line covers every future state file, and the shared
  friction log stays shared. Blocks: T005.
- [ ] 2026-12-22 — Q2 (Gate 1): approve this plan as T001–T007 with the
  answers to Q1 and Q3? Blocks: everything after T001.

## Tasks

- [ ] T001 Gate 1 (this plan); branch; prior-art notes at a pinned
  commit in `docs/research/prior-art.md`.
- [ ] T002 SPEC and decision log for Q1 and Q3 as answered (one commit).
- [ ] T003 O1: router S2 row, `adopt.md`, `init.md` step 5; ev9 gains a
  check for the outcome Q1 picks (init offered, or a setup line); rerun.
- [ ] T004 O2: `start.md`, clarify fallback; ev10 gains the same kind of
  check, plus a medium-idea scenario that must still interview; rerun.
- [ ] T005 O3: scaffold lines, README section, `git init` offer; tests
  first in `test_tt_scaffold.py` and `test_tt_uninstall.py`.
- [ ] T006 O4: the two READMEs with naming rule and index table; the
  manifest test stays green.
- [ ] T007 `bash scripts/check.sh`; CHANGELOG; GLOSSARY for any new
  term; roadmap AU13, AU14, AU16 ticked.

## Progress

- [x] Baseline scenarios ev9 and ev10 written and run (Validation).
- [ ] Gate 1 when the user answers Q1–Q3.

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
