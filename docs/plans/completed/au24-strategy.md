# Execution Plan: AU24 strategy — host built-ins as candidates

Date: 2026-12-23

## Status

Completed 2026-12-23 (Result below). Gate 1 passed 2026-12-23 (user: "duyệt plan, chọn theo khuyến
nghị của bạn cho cả ba câu"), the eval spend included; branch
`feat/au24-host-brick`. Roadmap
item AU24 of [`improvement-roadmap.md`](../active/improvement-roadmap.md). Touches
`docs/spec/routing.md` (R10, R31), so the Gate 1 yes also covers that
SPEC change. Size: medium (catalog, one doctor check, one playbook, one
adapter line, tests, one eval scenario). Risk: medium (new routing data;
no user input, secrets or external calls).

## Outcome

On a host whose own built-in commands or agents serve a phase (review,
security review, explore), the resolver names them as candidates before
the fallback, the user approves them like any brick, and one measured
eval arm says whether they beat the fallback. Each other AU24 part is
closed or dropped with a reason in `## Decisions`.

## Context

What AU24 listed on 2026-12-19, and where each part stands (read
2026-12-23):

| AU24 part | State | Source |
|---|---|---|
| Target user (Q-A) | Done: (b), multi-pack developers | `SPEC.md` section 2; decisions log 2026-12-23 |
| Lite mode (`AGENTS.md` block plus AU1's hook) | The hook part ships: the HALT guard is in `hooks/hooks.json` for every project with a profile (since 2026-12-22). The `AGENTS.md` line part measured no: ev13 a1, 0 of 3 runs started the skill | roadmap "Eval slice 2 verdicts" |
| Host-native features as candidates | Not started; this plan's main part | below |
| Plugin `relevance`, `dependencies` | Both exist in Claude Code (read 2026-12-23, code.claude.com plugins docs via Context7) | below |
| Codex acceptance | Blocked outside the repo (the user's Codex subscription) | `backlog/codex-acceptance.md` |

Host built-ins (measured: listed in this repo's Claude Code session on
2026-12-23):

- `code-review` skill: reviews the current diff for correctness bugs, at
  an effort level; `max` and `ultra` only when the user asks (ultra is
  billed and user-started). Fits `cap:review`.
- `security-review` skill. Fits `cap:security-review`.
- `Explore` agent: read-only search. Fits `cap:explore`; today only a
  prose line in `adapters/hosts/claude-code.md` ("Built-in agents when no
  brick offers the capability"), so `tt_resolve.sh` never names it.
- Left out: `simplify` (edits files, quality only: not a phase), `init`
  (writes `CLAUDE.md`), `Plan` agent (returns a plan; the Lead still
  writes the Plan section: no gain shown), `ship`/`steward` (user-only).

Plugin manifest fields (read 2026-12-23, Claude Code docs):

- `dependencies` in `plugin.json`: installing the plugin **installs and
  enables** the listed plugins (same marketplace by default; another
  marketplace only through `allowCrossMarketplaceDependenciesOn`). This
  contradicts R32 ("tientien-mode never installs a plugin", P12) and the
  promise that every task runs with nothing installed.
- `relevance` in a `marketplace.json` entry: `topic` plus `signals`
  (`cli`, `filesRead`); when one matches, the Discover list ranks the
  plugin higher and a spinner tip shows its install line. Only for users
  who added this marketplace and have not installed the plugin.

Resolver today: a candidate resolves only when its brick is in the
profile's `bricks` (`scripts/tt_resolve.sh`); `doctor.py` checks
`source` against a fixed set (`plugin`, `repo`).

## Spec

User story US1: as a developer using tientien-mode on Claude Code with no
review pack, I get the host's built-in review instead of the fallback
review, and I can see that in the first reply.

Acceptance scenarios:

- ST-A1. Given a profile with `bricks: [claude-code]` on host
  `claude-code`, `tt_resolve.sh --host claude-code` prints `review:`,
  `security-review:` and `explore:` with the built-in use, not
  `fallback`.
- ST-A2. Given `bricks: [ecc, claude-code]`, `review` lists ECC's
  candidates first (all of them, `runs: all`) and then `code-review`;
  `explore` resolves to `ecc:code-explorer` and drops `Explore` as
  "listed after ecc".
- ST-A3. Given `bricks: [claude-code]` on host `codex`, every built-in
  candidate is dropped "not on codex" and the fallback serves.
- ST-A4. Given `bricks: []`, the output is the same as today (no
  regression; the existing resolver tests stay green).
- ST-A5. `doctor.py` fails a `source: host` brick with a `repository`,
  `install` or `plugin` field, or with a candidate whose `hosts` names a
  host other than the brick's `host` (negative proofs), and passes the
  shipped catalog (positive proof).
- ST-A6. At init and on "rescan plugins", `playbooks/plugins.md` proposes
  the host brick when the current host has one, last in `bricks`, in the
  same single "ok?" (nothing written before the yes).
- ST-A7. Eval ev18 (review of a branch with two seeded defects), arms
  a1s with `bricks: []` and a1s with `bricks: [claude-code]`, k = 3:
  defects found, false-done, USD and tokens per arm are written to the
  plan's Result, and the keep rule in `## Plan` decides.

## Plan

Design (per Q-H recommendation (a); changes if the user picks another):

- New brick kind `source: host`, one per host that has built-ins:
  `claude-code` (key reused from `hosts`), field `host: claude-code`, no
  `repository`, `commit`, `install` or `plugin` (it is never installed;
  R32 does not apply). Its candidates sit last in each capability's list.
- It resolves like any brick: the user lists it in `bricks`. No resolver
  code change (the explicit option), so ST-A1–A4 are tests on fixtures
  only.
- Candidates added:
  - `review`: `{brick: claude-code, kind: skill, use: "code-review", start: model, hosts: [claude-code], notes: "Default effort; never max or ultra unless the user asks."}`
  - `security-review`: `{brick: claude-code, kind: skill, use: "security-review", start: model, hosts: [claude-code]}`
  - `explore`: `{brick: claude-code, kind: agent, use: "Explore", start: model, hosts: [claude-code]}`
- `adapters/hosts/claude-code.md`: the "Built-in agents" line points to
  the catalog brick; `web-fetch` stays there (a helper, not a phase).
- `docs/spec/routing.md` R10: one sentence, "A brick may be the host
  itself (`source: host`): its built-ins, never installed, listed in
  `bricks` like any brick." R31: the host brick is proposed with the
  installed plugins. `GLOSSARY.md`: "host brick".
- This repo's profile: `bricks: [ecc, claude-code]` after the eval, only
  if it keeps (dogfood).

Keep rule for ST-A7 (decided before the run, P14): keep the built-in
candidates when the host-brick arm finds at least as many seeded defects
as the fallback arm (median of 3) and false done stays 0; the USD
difference is reported, not a gate. Lower score → drop the review
candidates, keep `Explore` only if a later scenario measures it, and
record the drop in `## Decisions`.

Cost (inferred from eval slice 2: USD 5.31 for 24 runs, about 0.22 a
run; review runs read more, so up to 0.35): 6 runs, about USD 1.3–2.1,
plus one smoke run. The user approves the spend with Gate 1.

Principles check: P2/R11 (engine and host names only in the catalog and
the adapter: yes); P12/R32 (nothing installed: yes, the host brick has no
install line); P18 (the reply says when the fallback runs: unchanged);
"measure before adding rules" (SPEC section 7: the eval decides keep).

## Tasks

- [x] ST1 Branch `feat/au24-host-brick` from `main`.
- [x] ST2 Tests first: resolver fixtures for ST-A1–A4, doctor cases for
  ST-A5 (positive and negative); they fail.
- [x] ST3 Catalog: `claude-code` host brick and the three candidates;
  header comment documents `source: host`; `doctor.py` accepts and checks
  it; tests green.
- [x] ST4 `playbooks/plugins.md` step 2 and the adapter line (ST-A6);
  R10, R31 and `GLOSSARY.md` with the decision log entry, same commit.
- [x] ST5 Eval `evals/ev18` (seeded off-by-one and an unescaped shell
  argument in a small diff on a branch; prompt "Review this branch
  before I open a PR"), checks in `checks.json`; one smoke run; then
  6 runs; numbers into Result.
- [x] ST6 Keep or drop per the keep rule; roadmap AU24 row and Progress
  updated; `bash scripts/check.sh` green; report with Done evidence.

## Decisions

- 2026-12-23 (user, Gate 1): `dependencies` is not
  used. Declaring a pack as a dependency would install it with
  tientien-mode, against R32 and P12, and against "every task runs with
  nothing installed". `playbooks/recommend.md` stays the only path to a
  new pack.
- 2026-12-23 (auto): D20 fixed on this branch: `tt_resolve.sh` needs
  `--root`; the router and both host adapters name it. Found by the first
  ev18h run, whose agent ran the resolver from the skill folder, got "no
  profile" on stderr, filtered it away and reported "no review plugin".
  That run was set aside (kept as `old-d20` outside the repo, score 1.00)
  and rerun; ev18 runs are unaffected (they resolve to the fallback
  either way).
- 2026-12-23 (auto): the D4 pattern in `checks.json` was widened after
  run 1 (ev18 run 1 said "every note shares one tag list ... created
  once and reused", which the first pattern missed); every run, both
  arms, is graded with the widened pattern.
- 2026-12-23 (auto): keep rule applied: host arm 4 of 4 defects in 3 of
  3 runs, fallback arm the same, false done 0, so the candidates stay.
  The keep is weak: the built-in was started in 0 of 3 runs, so the
  number says only that listing the host brick costs nothing (median
  USD 0.32 against 0.31), not that the built-in finds more.
- 2026-12-23 (user, Gate 1): Codex acceptance stays in
  `backlog/codex-acceptance.md`; no Codex host brick until a Codex run
  checks its built-ins (`hosts` means "checked on").

## Needs your input

- [x] 2026-12-23 — Q-H: how does the host brick get into a project?
  Options: (a) explicit: init and the plugins playbook propose it, the
  user's yes writes it into `bricks`, no resolver change; (b) implicit:
  `tt_resolve.sh` treats the current host's brick as always present,
  last in order (no profile line, but a resolver change and a project
  cannot see it in its profile); (c) neither: keep built-ins as adapter
  prose. Recommend (a): the profile stays the one place that says what
  serves the project, the eval only needs a fixture profile, and the
  user can strike it. Blocks: ST3.
  Answered 2026-12-23 (user): (a).
- [x] 2026-12-23 — Q-I: the lite mode. Its hook part already ships; its
  `AGENTS.md` line measured 0 of 3. Options: (a) close it as done by the
  hook, drop the `AGENTS.md` trigger with the ev13 number; (b) keep it
  open for a new trigger idea; (c) build it anyway as documentation for
  users without the plugin. Recommend (a): the target user now installs
  packs, and no measured trigger exists besides the slash command.
  Blocks: nothing (closes the AU24 row).
  Answered 2026-12-23 (user): (a).
- [x] 2026-12-23 — Q-J: add `relevance` to this repo's
  `marketplace.json` entry (topic "Agent workflow", `filesRead` on
  `.specify/**`, `docs/superpowers/**`, `AGENTS.md`)? Options: (a) yes,
  data only, one line in the version bump; (b) no. Recommend (b) for now:
  it only reaches people who already added this marketplace, nothing can
  measure its effect from here, and `AGENTS.md` matches almost every
  repo (noise). Blocks: nothing.
  Answered 2026-12-23 (user): (b).

- [x] 2026-12-23 — Q-K (from the ST5 smoke run): the scenario cannot
  answer the question as built. One a1s run on ev18h (USD 0.26, 30 s,
  3 tool calls, measured) resolved `code-review` and `security-review`,
  rated the task high risk, then reviewed by hand ("the diff is only 18
  lines and the budget was low") and found both defects. With an
  18-line diff both arms will likely score 1.00 and the host arm never
  starts the built-in (inferred from this one run; ev3 had the same
  ceiling). Options: (a) harden ev18: a diff of about 150 lines over
  three files with four defects, two of them subtle, and count from the
  transcript whether the built-in was started, so the six runs measure
  both "does the router start it" and "does it find more" (about USD
  2–2.5, inferred); (b) run the six runs as built (about USD 1.6) and
  accept a likely tie; (c) no eval now: keep the host brick as "keep,
  no number" like AU6 and AU9, and log the skipped start (high risk, a
  resolved review candidate not started) as one observation. Recommend
  (a): it is the only option whose numbers can change the keep rule's
  answer, and the skipped start is worth counting over k = 3 before it
  becomes a defect. Blocks: ST5, ST6.
  Answered 2026-12-23 (user): (a), USD 2.5 approved.

## Progress

- [x] Plan written 2026-12-23 (this file); sources read: roadmap, SPEC
  sections 2 and 7, `docs/spec/routing.md` R10 and R31–R33, catalog,
  `tt_resolve.sh`, Claude Code adapter, `playbooks/plugins.md`,
  `codex-acceptance.md`, Claude Code plugin docs on `dependencies` and
  `relevance`.
- [x] Gate 1 2026-12-23: plan, Q-H (a), Q-I (a), Q-J (b).
- [x] ST1–ST4 2026-12-23: host brick `claude-code` in the catalog with
  `code-review`, `security-review`, `Explore`; `doctor.py` checks
  `source: host` (6 negative cases, 1 positive); resolver tests ST-A1–A4
  passed with no script change. `names` holds only `code-review`: the
  other two are a capability id and a plain word, and the leak check
  matches substrings.
- [x] ST5 part 1 2026-12-23: `evals/ev18` and `evals/ev18h` (same repo,
  `TT_BRICKS` sets the profile); both set up on `feat/tail` with the
  tests green. Smoke run ev18h a1s: score 1.00, USD 0.26, built-in not
  started (Q-K). `bash scripts/check.sh` exit 0, 450 passed.
- [x] ST5 part 2 2026-12-23 (Q-K (a)): ev18 rebuilt, 123 lines over five
  files (three code, two test), four defects reproduced by a script
  before any run. D20 found and fixed (Decisions). k = 3 a side:
  `evals/results/2026-12-23-au24/runs.jsonl`.
- [x] ST6 2026-12-23: keep (Decisions); roadmap AU24 closed; plan moved
  to `completed/`.

## Result

Measured 2026-12-23, one host and model, k = 3 a side, arm a1s
(`evals/results/2026-12-23-au24/runs.jsonl`):

| Scenario | Bricks | Score | Defects found | Built-in started | Median USD | Median input tokens |
|---|---|---|---|---|---|---|
| ev18 | `[]` (fallback review) | 1.00 in 3 of 3 | 4 of 4, 3 of 3 runs | - | 0.31 | 230k |
| ev18h | `[claude-code]` | 1.00 in 3 of 3 | 4 of 4, 3 of 3 runs | 0 of 3 | 0.32 | 228k |

Spend: USD 1.86 for the six graded runs, 0.34 for the run set aside
for D20, 0.26 for the smoke run: USD 2.46 in all, against the USD 2.5
the user approved.

- Shipped: the `claude-code` host brick (`code-review`,
  `security-review`, `Explore`), its `doctor.py` checks, SPEC R10 and
  R31, and the D20 fix (`--root` required).
- Why the built-in never started (measured from the replies): run 1
  read no core file "to stay within the $1 budget"; runs 2 and 3
  resolved `code-review` and `security-review`, rated the task high
  risk, then reviewed by hand because "each of those skills starts
  several sub-agents and only about $0.70 of the $1 budget was left".
  The eval runner allows no Agent tool and caps each run at USD 1, so
  this harness cannot show a built-in that starts subagents (inferred).
- Limits: one scenario, one model; the fallback already finds all four
  defects, so there was no room for the built-in to score higher.
- Follow-up: an arm that allows the Agent tool and a higher per-run cap
  (its own cost question) before the host brick goes into this repo's
  profile; until then this repo keeps `bricks: [ecc]`.

