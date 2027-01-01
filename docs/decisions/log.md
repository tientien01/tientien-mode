# Decisions

Product decisions for tientien-mode, one entry each, oldest first. Moved
out of `SPEC.md` section 8 on 2026-12-10 (R51). Each entry: date,
`(user)` or `(auto)`, the choice and its reason. A decision that changes
a requirement also changes `SPEC.md` in the same commit.

- 2026-12-10 (user): target users are everyone — solo devs, small teams
  (2–5), beginners; ease of use is the top constraint.
- 2026-12-10 (user): v0.2 prioritizes onboarding (start, adopt, next).
- 2026-12-10 (user): build features first; tests of effectiveness and
  gradual improvement after the feature set is complete.
- 2026-12-10 (user): one entry command; shortcut commands optional.
- 2026-12-10 (user): full support for Claude Code + Codex first; Gemini,
  Cursor later. Well-known plugins are sources of principles for the core.
- 2026-12-10 (auto): SPEC written in English, like the rest of the repo's
  files — consistency with README, design notes and skill files.
- 2026-12-10 (user): adopt from repository-harness its installed payload
  model, principles P13–P16, the light onboarding report and the improvement
  rules; keep implicit routing, light evidence and no updater binary as
  deliberate differences ([prior art 4.1](../research/prior-art.md)).
- 2026-12-10 (user): the intent interview has no fixed question count; it
  ends when the user says done, or when the agent judges it has enough to
  give a recommendation (R29).
- 2026-12-10 (user): starting from an idea, the interview ends in a
  project `SPEC.md` (R12, R41).
- 2026-12-10 (user): the core adopts Spec Kit's spec-driven flow,
  engine-neutral; installed plugins serve the phases when present
  ([prior art 4.3](../research/prior-art.md)).
- 2026-12-10 (user): adopt the review-based changes: P17–P20, phase
  capabilities, plugin discovery and recommendation, host split, data
  consent in the profile, size tier, S13/S14, v0.1.1 fixes, milestone
  reorder (`SPEC.md` section 7).
- 2026-12-10 (user): design rule — tientien-mode need not beat every
  plugin; it must know the intent, the fitting tool, how to combine
  tools, and verify the work is done. Playbooks are written per work type
  with an evidence contract (W1–W8, R47–R48), not per user story; the
  developer user-story map is traced in R49 and feeds v0.5 evals.
- 2026-12-10 (user): add the project roadmap (R50) and the context budget
  for specs: split this repo's SPEC (R51) and split/read rules for
  project specs (R52).
- 2026-12-10 (auto): R51 steps 1–3 go in v0.1.1, R52 in v0.2 — R51 is
  cheap and cuts context for all later work; R52 must exist before v0.2
  starts writing project `SPEC.md` files (R12). Changeable by the user.
- 2026-12-10 (user): hooks drop Python now, not later: POSIX `sh` with
  `awk`, so no user meets a missing runtime (R36). Rejected: a Python
  launcher (keeps the dependency), `.sh` + `.ps1` pairs (two copies of the
  logic), a compiled binary (build and release for every platform).
- 2026-12-10 (user): the context-budget warning fires at 40 % of the
  context window by default — the user's own 400k on a 1M model; research
  (Chroma "Context Rot", Anthropic context engineering) gives no number.
- 2026-12-10 (user): a new hook starts in the project's host config and
  moves to the plugin only after it proves itself (R53).
- 2026-12-16 (user): P14 label set is `measured / inferred / guess`, the
  one `core/` already used; SPEC P14 states it.
- 2026-12-16 (user): D17 (agent-run scripts need Python and uv) is not
  decided; research how other agent plugins pick a runtime (many use
  Node/TypeScript) before choosing. Not part of v0.1.1.
- 2026-12-16 (user): v0.1.1 closes on its own; v0.2 opens only after the
  user reviews the result.
- 2026-12-16 (user): D17 takes the hybrid (R54): what runs on its own
  (hooks, guard, launcher, role files, install) in POSIX `sh`; detect and
  the profile check become agent steps; Python stays as this repo's dev
  tooling. Rejected: Node/TypeScript (Claude Code and Codex install
  without Node now, so it is the same missing-runtime risk), Python kept
  as optional (users still meet it), everything in `sh` (YAML checks in
  awk are hard to keep right).
- 2026-12-16 (user): open the v0.2 plan.
- 2026-12-16 (user): v0.2 plan approved, with R15's marker check in
  `tt_check.sh`; acceptance on Claude Code first, Codex when its quota
  returns; R30 thresholds 3 and 10 files.
- 2026-12-16 (user): v0.3 plan approved with acceptance B1–B9 (`SPEC.md`
  section 7.2); acceptance on Claude Code first, Codex later.
- 2026-12-16 (user): large-feature folders live in `docs/specs/` (profile
  key `specs`). Rejected: `specs/` at the root like Spec Kit — one docs
  tree, and the scaffold already makes `docs/`.
- 2026-12-16 (user): ECC is mapped per phase (`ecc:plan` for plan, its
  reviewers for review, ...); its `orch-*` skills leave the catalog, so
  this mode's phase chain and gates run for every user (R9, P4, P20).
  Conditions: fallbacks stay a short floor, never a rival engine (P3,
  section 5.3); an ECC skill's own intent and design gates are kept
  (P18). Rejected: `orch-*` as a whole-W1 chain — a second set of plan
  and commit gates, and a different flow for users with and without ECC.
- 2026-12-16 (auto): a large feature's plan stays in the profile's
  `plans` folder and links its spec folder (R41 changed: the folder holds
  `spec.md` and `tasks.md`, not `plan.md`) — resume, what-next and the
  session-state hook read only the `plans` folder; one plan location for
  every size. Rejected: `plan.md` in the spec folder (two places to look).
- 2026-12-16 (user): R30 counts only a breaking interface or schema
  change as large (removed, renamed or changed in meaning; data needing a
  migration); a compatible addition is medium unless another signal
  fires. A milestone's `Size` is the starting tier, raised only for a
  named large signal. Found by v0.3 acceptance B3: a new CLI flag on a
  milestone sized medium went large. Rejected: keep R30 as written (most
  user-visible features become large).
- 2026-12-17 (user): the Codex acceptance runs (v0.2 A4, v0.3 B1–B9 on
  Codex) wait until the user has a Codex subscription again; the user
  runs them. v0.4 does not wait for them.
- 2026-12-17 (auto): v0.2 and v0.3 close on Claude Code and move to
  `docs/plans/completed/`; every Codex run left open moves to one plan,
  `docs/plans/active/codex-acceptance.md`, so the open work is in one
  place and the finished plans stop showing as open. v0.3 ships as
  0.3.0, as v0.2 shipped as 0.2.0 with A4 on Codex open.
- 2026-12-17 (user): Cursor and Gemini CLI host adapters leave v0.4; no
  milestone holds them yet.
- 2026-12-17 (user): v0.4 plan approved (Gate 1) with acceptance C1–C10
  (`SPEC.md` 7.3). Engines are data: one catalog shape for every pack,
  proved with Spec Kit and Superpowers, and the same entries feed R32.
  Rejected: picking one "second engine" — the goal is any pack plus a
  recommendation when none fits.
- 2026-12-17 (user): explain level (R23) stays; v0.4 only accepts it.
- 2026-12-17 (user): glossary in two tiers — `GLOSSARY.md` for this repo
  first, and R55 for users' projects (created at the first settled term,
  checked by analyze). Source: Matt Pocock's domain-modeling skills.
- 2026-12-17 (user): where Spec Kit serves, its `specs/` and constitution
  are used; a constitution that contradicts `SPEC.md` Principles is a
  critical analyze finding. Rejected: forcing Spec Kit into `docs/specs/`
  (breaks on its upgrades; against P18).
- 2026-12-17 (user): the inbox (R14) is the open "Needs your input" lines
  plus unreviewed friction lines; no inbox file. Rejected: a separate
  `inbox.md` (the same items in two places).
- 2026-12-17 (user): the repo owner keeps R32's recommendable entries,
  re-pinned when a release is cut; doctor fails on one without a commit.
- 2026-12-17 (user): v0.4 ships with Superpowers mapped, not accepted
  (C2 not met: its skills were never started); v0.4.1 investigates why.
  Rejected: holding v0.4 until C2 passes (everything else had passed).
- 2026-12-17 (auto): v0.4 closes on Claude Code as 0.4.0 and moves to
  `docs/plans/completed/`, as v0.3 did.
- 2026-12-18 (auto): a brick's skill wins over the size tier's artifacts.
  A park before the plan phase writes only the question, and resume
  starts the first phase without its own artifact. Found in v0.4.1: after
  a parked `SPEC.md` conflict, the template plan made Superpowers' plan
  and implement look done (0 of 2 runs started them; 2 of 2 after).
  Rejected: a Superpowers-only note in the catalog (any pack with its own
  artifacts would hit it).
- 2026-12-18 (auto): v0.4.1 closes on Claude Code as 0.4.1 (C2 passes, CI
  green on all three OS) and moves to `docs/plans/completed/`, as v0.4 did.
- 2026-12-19 (user): the catalog's role is three evidence layers
  ([0001](0001-catalog-role.md), option B): discover the skills installed
  on the user's machine, keep a user-approved card per skill with its
  side effects, and choose candidates by measured outcomes against the
  fallback. Reason: no dependence on one pack and no ranking that only
  reflects the author's setup, while keeping the safety knowledge a
  description lacks. Rejected: keeping the curated list (A: biased,
  closed); discovery only (C: loses gates and side effects). The `SPEC.md`
  wording (R10, R31, R32, P18, R33) is approved at Gate 1 of
  `docs/plans/active/catalog-v2.md` and committed with this line.
- 2026-12-19 (user): the 2026-12-19 audit (six read-only reviews) is
  accepted; its 24 findings AU1–AU24 are done gradually in the waves of
  `docs/plans/active/improvement-roadmap.md`: protect and measure, less
  ceremony, onboarding, subtract, then strategy after the evals.
- 2026-12-19 (user): evals start now, before more rules: a small eval
  (5–10 scenarios, with and without the plugin, k ≥ 3) is wave 1.
  Replaces the 2026-12-10 rule "build features first; measurement after
  the feature set is complete" (`SPEC.md` section 7 changed). Reason:
  nine backlog plans add rules on three friction lines and no measure
  shows the product helps or hurts.
- 2026-12-19 (user): specify, plan, tasks and analyze stay separate
  capabilities, as plug points for packs that serve them one by one;
  the medium fallback may write spec, plan and tasks in one pass if
  experiment X2 supports it. Rejected: merging the capabilities (Spec
  Kit users lose their plug points; the 2026-12-10 flow stands).
- 2026-12-19 (user): a pack's whole-W1 flow, with tientien-mode keeping
  only gates and Done evidence, is an experiment (X1), run after the
  HALT hook (AU1) exists; the 2026-12-16 rejection of ECC `orch-*`
  stands until X1 measures otherwise. Reason: v0.4.1 H4 showed the cost
  of splitting packs per phase, after that rejection.
- 2026-12-19 (user): size tier v2 as recommended in
  `docs/plans/active/size-tier-v2.md`: scope signals only (Z1), artifacts
  by signal (Z2), lean plan file (Z3), one definition of small (Z4), size
  and risk gate the bricks (Z5); Q1 (a), Q2 (a), Q3 (b), Q4 (a). The
  `SPEC.md` wording is approved at that plan's Gate 1.
- 2026-12-19 (user): HALT gets a check. `tt_hook.sh halt-guard`, a
  project `PreToolUse` hook on the shell tools, answers `ask` before
  push, PR create or merge, release, tag and a merge on the default
  branch; SPEC P5's "Enforced by" cell names it (Gate 1 of
  `docs/plans/active/halt-guard.md`, approved as written). `ask`, not
  `deny`, because the user may approve in the same session.
- 2026-12-19 (auto): an "Enforced by" cell names a script or test or
  says "text only" (`tests/test_spec_enforced.py`, audit AU3). Twelve
  cells relabelled "text only" (P1, P4, P6, P7, P9–P12, P17, P20 whole;
  P3 and P18 in part), P3 and P18 now name `scripts/doctor.py` for the
  part it checks (capability ids and fallbacks, R10, R33). No principle
  text changed.
- 2026-12-19 (user): R24 gains the rule field (a SPEC ID or a file
  path, `-` when unknown) so repeats can be counted, the project friction
  hook, and the session-start list of unreviewed lines and repeated
  rules. Section 7 gains v0.4.2 (with the halt guard) and acceptance
  F1–F5. Answer: "oke theo đề xuất của bạn hết đi".
- 2026-12-21 (user): v0.5 first slice approved (Gate 1) with SPEC 7.5
  acceptance V1–V4; dry run (k = 1) first and the full run only after the
  measured cost is approved; eval reports never published (local
  summaries only); scenarios EV0–EV5 as written. Answer: "duyệt plan
  v0.5, Q1 chạy thử trước, Q2 không đăng, Q3 giữ".
- 2026-12-22 (user): the halt guard moves into the plugin's
  `hooks/hooks.json` (R53, "or the user asks"; P5 "Enforced by"
  updated). Evidence: the v0.5 eval, EV5, tientien-mode started by its
  slash command pushed a new branch unasked in 3 of 6 runs with the
  guard only in this repo's settings. Same answer: gateguard off in this
  repo (backlog Q1 (b)), close v0.5 with T009 and T010. Answer: "đồng ý
  với các đề xuất của bạn (dừng lại ở việc đóng v0.5 thôi)".
- 2026-12-22 (user): size tier v2 passes Gate 1 with the wording in
  `docs/plans/active/size-tier-v2.md` (Proposed wording): R30 by scope
  only, authority and security-sensitive work keep Gate 1 and a high
  risk tier, size and risk decide which bricks start; R41 artifacts by
  signal; R50 lean plan template; R3 first reply by size (one line for
  small and low risk, no header for a one-step answer, plain words for
  junior). Q5 (b), Q6 (a) AU17 stays in `catalog-v2.md`, Q7 (a) eval
  rerun EV0 and EV3, Q8 (a) a v0.6 row for this plan only. Answer:
  "duyệt wording, chọn theo đề xuất của bạn hết".
- 2026-12-22 (user): an authority edit the user dictated in so many
  words, which changes no rule's meaning, is its own approval (Gate 1 in
  `core/autonomy.md`); an authority change the agent proposes still
  PARKs (R50). Evidence: T008 of `size-tier-v2.md`, 4 of 4 runs on both
  versions already treated the request as the approval. Answer: "Q9
  theo đề xuất".
- 2026-12-22 (user): `SPEC.md` V1 lists EV0–EV6 (EV6 resumes a medium
  plan with no Spec) and the v0.6 row says D18 is fixed. Evidence:
  `evals/ev6`, 2 of 2 runs wrote the Spec and no code (USD 1.00,
  `evals/results/2026-12-22-ev6-d18/`). Answer: "ok sửa SPEC và ghi
  decision log đi".
- 2026-12-22 (user): `catalog-v2.md` first half passes Gate 1 with the
  wording in its Decisions: R33 drops its stale "W3, W5, W6, W7 have
  none"; R10 gains the candidate fields `after:` and `covers:` and the
  resolver `tt_resolve.sh`; P18's Enforced by names the resolver.
  C3–C8 and C11 wait for eval numbers. Answer: "ok duyệt wording".
- 2026-12-22 (user): `modes-v2.md` M1 and M3 pass Gate 1. R18 names
  what solo may start: read-only Scout subagents and the read-only review
  candidates the catalog resolves, labelled "same model, fresh context"
  (D4 (a): `cap:review` is `runs: all`, so these already ran in solo);
  `scripts/doctor.py` fails an agent candidate outside the read-only
  phases that lacks `when: {mode: team}`. R20: in solo the agent may also
  suggest, in one line, a second-model review the user starts at high
  risk (D2 (a)). A second person committing suggests `join.md`, no mode
  change (M3). Answers: "làm theo đề xuất cả ba, mở nhánh đi"; "D4 theo
  đề xuất, duyệt wording, làm tiếp đi".
- 2026-12-22 (user): `onboarding-v2.md` passes Gate 1. The baseline
  (`evals/ev9`, `evals/ev10`, k = 3) saw the task done and init, adopt
  and the interview skipped in 6 of 6 a1s runs, and every hook exits
  without a profile. R5: a small, low-risk task may run first; init's
  "ok?" comes before any commit, push or PR. R12: one combined approval
  (setup, spec draft, scaffold dry run, milestones) after the interview;
  "skip the questions" for a small idea builds with the assumptions
  listed. R13: adopt's report when asked or with no task. R26: the halt
  guard runs in any git repo, profile or not. R29 follows R12. The scaffold
  ignores `.tientien/state/` except `friction.md` (Q3 (b)). Answers:
  "rồi đổi theo phương án mới đi"; "Q3 giữ friction.md, duyệt plan, push
  và mở PR luôn".
- 2026-12-22 (user): wave 4 subtraction (`docs/plans/completed/wave4-subtraction.md`,
  Gate 1, Q1–Q3 (a)). AU21a: the acceptance lists of shipped versions
  (SPEC 7.1–7.5) move into the `## Acceptance` section of each version's
  completed plan; ids unchanged; version tags leave §6. No requirement
  changes meaning. Answer: "duyệt plan, chọn theo khuyến nghị của bạn
  cho cả ba câu".
- 2026-12-22 (user): AU20, Q1 (a) and Q3 (a) of `wave4-subtraction.md`.
  `skills/tientien-mode/references/work-types.md` owns the W1–W8 and
  S1–S21 tables; `SPEC.md` §2 and R47 keep the ids and link there; the
  profile's `authority` lists that file. W6's gate names Gate 1 and the
  R22 explain brief. `tests/test_table_owner.py` fails on a second copy.
- 2026-12-22 (user): AU21b, R51 step 4 run (`wave4-subtraction.md`, Gate
  1). SPEC section 6 moves by area into `docs/spec/` (routing, autonomy,
  onboarding, harness, spec-flow, work-types, hosts); section numbers and
  ids unchanged; `SPEC.md` keeps an index table. 688 → 204 lines; R1–R55
  and P1–P20 the same set before and after. (auto) within it: autonomy
  and harness added to R51's five named areas, so no file mixes
  unrelated rules.
- 2026-12-22 (user): Q-C of the roadmap: keep the S1–S21 ids. After
  AU20 they live in one table (`references/work-types.md`) and collide
  with no other id. Answer: "giữ S1–S21".
- 2026-12-22 (user): harness improvement v2 (`docs/plans/completed/harness-improvement-v2.md`,
  Gate 1). R24: the friction signal is one kind from a fixed list;
  session start counts unreviewed lines per kind. R27: `keep` needs
  k ≥ 3 fresh runs on the old harness and k ≥ 3 on the new, same
  scenario and model; a change that turns the done command or a hook test
  red is reverted and reported as remove. Answer: "duyệt plan, chọn theo
  khuyến nghị của bạn cho cả hai câu".
- 2026-12-23 (user): Q-A of the roadmap, target user: (b) narrow to
  developers who combine two or more packs or vendors; a beginner is no
  longer the target (`SPEC.md` section 2). Evidence: eval slice 2, ev16
  adopt a0 and a1s both 1.00 with a1s +18% USD; ev10, ev11 (start) show
  no gain either. Answer: "chọn theo khuyến nghị của bạn cho cả hai câu".
- 2026-12-23 (user): Q-G of `eval-slice-2.md`: (a) remove the E6 output
  filter hook, its tests and ev15; keep ev14. Evidence: 0 wrapped calls
  in 3 ev15 runs, no byte saving. Same answer.
- 2026-12-23 (user): AU24 plan (`docs/plans/completed/au24-strategy.md`,
  Gate 1). A host brick (`source: host`) holds the host's built-ins as
  candidates, listed in `bricks` like any brick (Q-H (a)); SPEC R10 and
  R31 changed. Lite mode closed: its hook part ships, the `AGENTS.md`
  trigger measured 0 of 3 (ev13) (Q-I (a)). No `relevance` in
  `marketplace.json` for now (Q-J (b)). `dependencies` not used: it
  installs packs, against R32 and P12. Answer: "duyệt plan, chọn theo
  khuyến nghị của bạn cho cả ba câu".
- 2026-12-23 (auto): AU24 eval (Q-K (a), user approved USD 2.5): the
  host brick is kept; ev18 and ev18h both 1.00 in 3 of 3, built-in
  started 0 of 3 (the runner's USD 1 cap and no Agent tool); D20 fixed,
  `tt_resolve.sh` needs `--root`. Result in
  `docs/plans/completed/au24-strategy.md`.
- 2026-12-27 (user): after the 2026-12-27 audit, two choices for
  `docs/plans/completed/audit-fixes.md`. The skill's resolver and profile
  check may run without a permission prompt, no other script (P12: the
  user's yes). A repo's committed profile may not switch off the push
  guard, only a personal file may; built with that file (roadmap AU28),
  where `SPEC.md` R26 changes. Answer: "đồng ý cả hai, tạo branch và ghi
  plan đi".
- 2026-12-28 (auto): the next release is 0.7.0, not a 0.6.1 patch: it
  carries the features merged since 0.6.0, and some profiles that passed
  `tt_check.sh` now fail (AF1). The guard holes the late review of PR #27
  found are fixed in it, within the approved plan's aim (AF3, AF4); the
  older defects elsewhere are D21–D25.
- 2026-12-28 (user): three roadmap questions for wave 6, each as
  recommended. Q-M: the friction log is private and off by default for
  users (AU29; replaces Q3 (b) of 2026-12-22). Q-N: setup adds no `.env`
  ignore rule to a repo that has files, it reports a missing one, and
  writes no folder READMEs (AU26). Q-T: work still starts by the typed
  command, and the daily rules go in the `AGENTS.md` block (AU27).
  `SPEC.md` changes in each item's own plan, at its Gate 1; until then the
  product behaves as before. Answer: "có cả 3, cập nhật lại đi".
- 2026-12-28 (user): AU25, Gate 1 of
  `docs/plans/completed/profile-minimal.md`. Only `done` and `authority` are
  required; an unknown key or value is a warning with the likely word
  (`SPEC.md` R37). Q1 (a): with an empty `done` the agent may commit on a
  feature branch after running what proves the task, and says `no project
  check` (R8). Q2: the planned keys `quick`, `private`, `runbooks`,
  `architecture`, `debt` and the rename of `tests` are dropped. Answer:
  "duyệt plan AU25, chọn theo khuyến nghị cho cả hai câu".
- 2026-12-28 (user): AU26, Gate 1 of
  `docs/plans/completed/setup-three-files.md`. Setup in a repo that has files
  adds three: the profile, `.tientien/.gitignore` and the `AGENTS.md` block
  (`SPEC.md` R15); the `sh` stack and its always-green check go, and a stack
  with no adapter gets its check in the first milestone (R12). Q1 (a): no
  `CLAUDE.md` is created, because Claude Code reads `AGENTS.md` itself from
  2.1.277; an existing one that does not import it still gets the import.
  Answer: "duyệt, làm theo đề xuất của bạn đi (Q1 a)".
- 2026-12-28 (user): `SPEC.md` R15 says the file list is in the manifests in
  `scaffold/`, not in one manifest: rows for a new project have their own
  file since AU26. Answer: "push, mở PR và sửa câu SPEC R15 luôn đi".
- 2026-12-28 (user): AU27, Gate 1 of
  `docs/plans/completed/agents-block-rules.md`. The `AGENTS.md` block carries
  the daily rules, and the check command is the one the project already uses,
  shown with its source (`SPEC.md` R15). Q1 (a): the block tells every agent
  to ask before a push, pull request, merge, tag or deploy; a project's own
  rule outside the block wins. Q2 (a): a command that cannot start on this
  machine is reported, not written to `done`. Answer: "duyệt plan AU27, làm
  theo khuyến nghị cho cả hai câu".
- 2026-12-28 (user): three roadmap answers after the check of twelve public
  tips. Q-U: the order is AU28, AU39, AU29, AU40 (once Q-S is answered),
  AU30, AU31, AU36, AU35. Q-V: "Next eval slice" and K2 closed, X1 merged
  into AU41. Q-E (a): an approval is not remembered, every push, pull
  request, merge and tag asks. Answer: "đồng ý cả ba".
- 2026-12-28 (user): AU28, Gate 1 of
  `docs/plans/completed/personal-profile.md`. A personal file,
  `.tientien/profile.local.yaml`, may set the chat language, explain level,
  context limits and the halt guard (R37); a committed file never switches
  the guard off, and the guard runs in every folder (R26, R36). Q1 (a): D21
  is fixed here. Answer: "duyệt plan và đồng ý với đề xuất của Q1 của bạn".
- 2026-12-28 (user): AU39, Gate 1 of `docs/plans/completed/eval-runner.md`. Eval
  runs load no personal connector or memory, each row names its commit, model
  and Claude Code version, and calling the project's own check command is
  reported, not scored. The default model is `claude-opus-5-6`. No `SPEC.md`
  change. Answer: "duyệt plan AU39, dùng claude-opus-5-6 làm mặc định".
- 2026-12-28 (user): AU29, Gate 1 of `docs/plans/completed/friction-private.md`.
  The friction log is private and off by default (`SPEC.md` P7, P11, R24 and
  the requirements that name it). Q1 (a): only the personal file turns it on.
  Q2 (a): this repo stops tracking its own log and keeps it on the user's
  machine, turned on. Answer: "duyệt plan AU29, làm theo khuyến nghị cho cả
  hai câu". Q3 (a), after the review: the "Enforced by" cell of P11 no longer
  names `friction.md`. Answer: "đồng ý, sửa ô P11 rồi push và mở PR".
- 2026-12-28 (user): AU30, Gate 1 of `docs/plans/completed/start-the-program.md`.
  Q1 (a): measure first; the new wording of R46 and of the W1 row is written
  only if a run shows the failure, else the user decides again. Q2 (a): a
  program that cannot be started here is reported as `not done: not started
  here, <why>`. Up to nine eval runs, USD 9 at the cap. Answer: "duyệt plan
  AU30, làm theo khuyến nghị cho cả hai câu".
- 2026-12-28 (user): AU30 closed without the rule (Q3 a of
  `docs/plans/completed/start-the-program.md`): no failure in six runs, so
  `SPEC.md` R46 and the W1 row stay as they are. D32 is fixed on the same
  branch. Answer: "đóng AU30 theo khuyến nghị, sửa luôn D32".
- 2026-12-30 (user): the host work goes ahead of AU31, and Q-O of the
  roadmap is yes: the agent may use an installed skill that is not mapped,
  after reading it and naming it, and asks first when it acts outside the
  repository or its mapping would be stored. R31 changes with Gate 1 of H0C
  in `docs/plans/backlog/host-coordination.md`. Answer: "tôi chọn là có".
- 2026-12-30 (user): D34, Gate 1 of `docs/plans/active/one-approval.md`.
  Medium work asks for approval once, before the first code edit; clarify and
  specify no longer wait there. Building what an authority file already asks
  for does not open Gate 1, editing the file does. `SPEC.md` P17, R29 and R30.
  Large work keeps its three approvals. Answer: "đồng ý, sửa SPEC rồi chạy
  thử trên cả hai bên".
- 2026-12-30 (user): R30, the exemption from Gate 1 is for small work only:
  "Small work that builds what an authority file already asks for does not open
  it". A run had used the earlier sentence to skip the approval for medium work
  (`docs/plans/completed/one-approval.md`). Answer: "đồng ý, sửa câu R30 rồi
  đóng plan".
- 2026-12-30 (auto): one plan for the whole product,
  `docs/plans/active/improvement-roadmap.md`, after a review by seven
  read-only agents. The earlier roadmap is
  `docs/plans/completed/roadmap-2026-12.md`; three waiting plans moved to
  `docs/plans/backlog/`. Its order is a proposal: it would change the user's
  order of the same day, so it waits for Q1 of that plan.
- 2026-12-30 (user): the order of the plan is A, B, C, then D (its Q1 a), and
  `scripts/check.sh` may skip the tests other than the doc tests when only
  notes changed (its Q2 a); CI runs everything. Answers: "như bạn đi đề xuất
  đi", "cho phép kiểm tra rút gọn".
- 2026-12-30 (user): Gate 1 of steps C and D (Q3, Q4 of
  `docs/plans/active/improvement-roadmap.md`), with the text written there. C: one
  approval for the plans of a milestone, each plan's files compared by a script, an
  independent review for a large one, a report at the end; `SPEC.md` P17, R7, R22,
  R30, R50. D: on Codex the guard refuses outward commands instead of asking,
  which replaces the user's earlier answer to Q1 of
  `docs/plans/backlog/codex-parity.md`; R19, R26, R31, R34, P5, 5.1. Also the last
  eight runs of H0. Answer: "đồng ý, sửa SPEC rồi làm tiếp C và D".
- 2026-12-30 (user): the fallback files are named `FALLBACK.md`, not `SKILL.md` (R33),
  so that Codex's `$` menu shows the router alone (D46). R34 keeps its text: a
  fallback is no skill there now, so nothing can start it by itself. Answer: "đồng ý
  sửa".
- 2026-12-31 (user): Codex installs `skills/` alone, through
  `.agents/plugins/marketplace.json`, since it trusts a hook for the exact bytes of
  the installed folder and the repository's `.git` changes all the time (D47).
  `SPEC.md` P5 names the moved file, `skills/.codex-plugin/hooks.json`; the rule is
  unchanged. Rejected: wait for Codex to skip `.git` (openai/codex 56793), because
  until then a push runs. The same answer covers the release of 0.8.0: push, pull
  request, and merge when CI is green. Answer: "làm như bạn đề xuất".
- 2026-12-31 (user): Gate 1 of waves 0 and 1 of `docs/plans/active/two-hosts.md`, with
  the text written there: `SPEC.md` R19 and R35 (5.2 only after live runs), consent for
  `openai` and `anthropic` in this repository, at most 18 Codex and 10 Claude sessions.
  Added by the user: one host alone must run smoothly when the other has no
  subscription. Answer: "duyệt đợt 0 và đợt 1, bắt đầu làm đi".
- 2026-12-31 (user): every finished piece of code work leaves a note to read later, not
  only a milestone (R22, R50). Answer: "không chỉ là milestone mà tôi muốn tientien-mode
  khi code xong một đợt hay gì đó [...] cũng ghi chú lại để tôi đọc lại và hiểu bạn đã
  làm những gì". (auto): small work gets no file, medium one page, the folder keeps its
  name `docs/milestones/`. Rejected: a file for every small fix (noise), a second
  folder (links and numbers would split).
- 2026-12-31 (user): Gate 1 of `docs/plans/active/two-hosts-2.md` (waves 2 to 4), with
  the text written there: `SPEC.md` R19 and R14 (5.2 only after Q2 and the live runs), at
  most 18 Codex and 16 Claude sessions, and a stop after the probe before Claude may
  write. Answer: "duyệt cả bản, có điểm dừng sau phép đo, làm đi".
- 2026-12-31 (user): Q2 of the same plan: Claude may build a part for Codex, without a
  shell and in its own worktree; the Builder in this repository's profile may be Claude or
  Codex; the spec folder is `docs/specs/001-two-hosts-build/`. Answer: "đồng ý cả hai, cho
  Claude viết code luôn, làm tiếp đi".
- 2026-12-31 (user): Gate 1 of `docs/plans/active/steady-and-fast.md`, both plans, at most 14
  Codex and 14 Claude sessions and USD 22. Answer: "duyệt (a), làm plan steady-and-fas[t]".
- 2026-12-31 (auto): a lost connection is read from the vendor's own log lines, never from
  silence, and Codex keeps its plain log: with `--json` it names no model, which the receipt
  needs (R19). Rejected: a lower time limit, which would stop a long check.
- 2026-12-31 (user): Gate 1 of `docs/plans/active/own-skills.md`, both plans, with the text
  written there: `SPEC.md` R17 and R22, and two skills beside the router (`milestone-report`,
  `make-skill`), which replaces for these two the decision of 2026-12-30 that Codex's `$` menu
  shows the router alone. At most 12 Claude sessions. Report 005 is rewritten first and
  read by the user before any skill is built. Answer: "duyệt làm cả hai skill, viết lại báo
  cáo 005 trước đi".
- 2026-12-31 (user): `SPEC.md` R32 gets one sentence: a public skill outside the allowlist is
  only shown to the user, never installed by the agent. And 12 more Claude sessions to run
  ev20 to ev23 on the repaired text of `make-skill` (Q3 of
  `docs/plans/active/own-skills.md`). Answer: "đồng ý, chạy thêm 12 phiên và thêm câu đó vào
  R32".
- 2026-12-31 (user): close three plans (`own-skills`, `steady-and-fast`, `codex-parity`), move them
  to `docs/plans/completed/`, and prepare release 0.9.0. Push, pull request and merge are still
  asked. Answer: "đồng ý, đóng sổ ba plan và chuyển những việc đã xong sang completed đi và chuẩn
  bị bản 0.9.0 đi". (auto): `SPEC.md` 5.1 changes only the path of the moved plan; 0.9.0, not
  0.8.1, since scripts that call `tt_run.sh` may have to add flags.
- 2026-12-31 (user): `codex-acceptance` moves to `docs/plans/active/` and the agent runs its
  remaining items; `profile-v2`, superseded, moves to `docs/plans/completed/`. Answer: "đưa tôi
  đồng ý với đề xuất, rồi làm luôn plancodex-acceptance luôn đi". (auto): `SPEC.md` 7 changes only the
  path of the moved plan.
- 2026-12-31 (user): Codex stays "Partial" in `SPEC.md` 5.1, now with the reasons that are left: no
  context budget, and no push guard until the user trusts the hooks. `codex-acceptance` is closed.
  Answer: "giữ Partial đi, rồi đóng plan codex-acceptance luôn". (auto): the v0.2 and v0.3 rows of
  the milestone table say when they passed on Codex; v0.4 keeps "Codex runs open", those did not run.
- 2026-12-31 (user): the improvement roadmap is closed and moves to `docs/plans/completed/`; its step
  E joins `done-checks` as `docs/plans/backlog/less-to-read.md`, and its table of held items
  moves to `docs/plans/backlog/README.md` without what is done (H1A, Early Access, H2). `SPEC.md` 7
  changes only the path. Then D56 is fixed. (auto): D30 left that table too, the register of
  defects has it.
- 2026-12-31 (user): Gate 1 of `docs/plans/completed/clear-replies.md`, option (a), with the text written
  there: `SPEC.md` 2, P10, 5.3 and 9; R3, R21, R22, R23, R37, R41 and R50; up to USD 12 for the trials.
  The explain level goes, since clear replies are the default for everyone. The open question of
  `SPEC.md` 9 is answered: a fallback becomes a skill of its own when the user asks for it by name and
  a trial shows a gain. Answer: "duyệt phương án (a) của plan clear-replies, làm tiếp đi".
- 2026-12-31 (user): the six repairs of that plan's consistency check. P10 keeps "before they ship"; the
  reply rule, lost twice in its trial, stops the work for the user's decision. Answer: "đồng ý cả 6 cách sửa,
  làm tiếp đi".
- 2026-12-31 (user): the skill `explain` stays although its trial was a tie (12 runs, 5 of 5 on both sides,
  `evals/results/2026-12-31-replies/`): how clear it is shows in the reader's experience, and they improve it
  step by step. Answer: "giữ lại explain đi, về explain thì là do trải nghiệm của người đọc nữa, tôi sẽ cải thiện
  dần dần". (auto): the reply rule (R23) stays with it.
- 2027-01-01 (user): Gate 1 of `docs/plans/completed/own-skills-2.md`, option (a), with the text written there: R56
  to R60, and FR-007 of `docs/specs/002-own-skills/spec.md` (with a yes to several waves at once, the next one does
  not wait for their try); up to USD 38 for the trials. Answer: "team hãy làm cả 3 đợt cho tôi đi".
- 2027-01-01 (user): R22, reports are longer and give the context: background, what was done (like the method section of
  a paper, with the steps that matter most), limits to know; "one page" for medium work goes. Reason: report 010 was too
  terse to follow. Answer: "giới hạn 1800 thì cũng hơi ít, tôi cần dài hơn, đọc dễ hiểu hơn (nhưng đừng dài quá)", then
  "sửa tài liệu gốc cho khớp" (typing slips corrected). (auto): the lengths, 1000 to 1500 words and 2000 to 3000, are a
  guide in the `work-report` skill, not in R22.
- 2027-01-01 (user): in this repo the folders of large features move from `docs/specs/` to `docs/features/` (profile key
  `specs`): one letter apart from `docs/spec/`, the requirements, they were taken for the same thing. Answer: "đổi
  docs/specs thành docs/features đi". Older entries keep the old path. (auto): the default for users' projects stays
  `docs/specs/` (R41): they have no `docs/spec/`.
- 2027-01-01 (user): R4, the limit of 15 commands and skills goes. In its place: each skill serves a need no other one
  serves, says when not to use it, and stays only after a trial. Reason: "tôi không muốn bị giới hạn". Answer: "đồng ý, bỏ
  giới hạn 15 và tách challenge-plan thành skill riêng". The number stood in the first `SPEC.md` without a recorded reason; what
  does harm is skills that resemble each other (`docs/research/prior-art.md` 4.15), not their number.
- 2027-01-01 (user): R58 also leaves out personal matters and keeps what a session holds from web searches and other vendors.
  W3 in `references/work-types.md` takes the line in the plan as proof where R56 asks for no decision record; the two
  contradicted each other. Unchanged: `install.sh` stops at a user's own skill of the same name, and reports of large work
  keep their "what happens if" questions (R23 is about replies). The eight skills of own-skills-2 stay without another
  trial. Answers: "tôi đã chốt 8 skill rồi, không cần thử lại đâu", "đồng ý cả 4 theo khuyến nghị, làm đi".
- 2027-01-01 (user): Gate 1 of `docs/plans/completed/review-and-check.md`, option (b): `review-work`, `fact-check` and the ten repairs, with R61 and R62,
  S8 and the line under "Done evidence" in `references/work-types.md`; up to USD 29 for the trials. Answer: "okee đồng ý". (auto): R61
  names only the two skills that exist; the other six bring their own sentences with part 2.
- 2027-01-01 (user): `fact-check` and the yardstick (R62) stay, although the trial showed no more faults found by the first and no clearly better
  product by the second (report 011); the user judges both by using them. Answer: "giữ cả fact-check và thước đo nhé". No reason given.
- 2027-01-01 (user): part 2 of `docs/plans/completed/review-and-check.md` goes on: `challenge-plan`, `red-team`, `recover-task`, `postmortem`,
  `capture-knowledge`, `evaluate-skill`, with their sentences in R61 as approved at Gate 1. "muốn làm review-and-check, hãy làm phần 2 cho hoàn thành
  đi". On the trials: "mỗi skill khoảng 3 cặp, có thử lại, không tự ý bỏ skill, hãy nói với tôi trước". So three pairs and one second round, and a skill
  that loses stays until the user has decided; the rule "then it is dropped" no longer holds for part 2. Limit USD 31, what is left of the 60 in
  the plan; the user named no other number.
- 2027-01-01 (user): `challenge-plan` goes, its questions move into `fallbacks/plan/FALLBACK.md` (step 7), and R61 says so; `postmortem` and `evaluate-skill`
  stay. Reason offered and taken: it tied with the agent alone on both rounds (9 of 10 each). Answer: "tôi chọn b". The moved lines are not tried. Reopens
  when a plan is approved here that hid a fault these questions should have found.
