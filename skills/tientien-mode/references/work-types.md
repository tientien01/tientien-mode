# Work types

Read when routing (`SKILL.md`, Routing) and when writing the final
report. Every task is one work type, or a chain of them (W4 → W1:
investigate, then fix). The type decides the phases, the evidence that
counts as done, and the gate (SPEC R47–R48). Each `cap:<id>` resolves in
`catalog/bricks.yaml`; with no brick it runs its fallback file.

## Types

| Type | The user wants | Phases | Done = this evidence | Not evidence | Gate |
|---|---|---|---|---|---|
| W1 Change | code that behaves as intended: build, fix, change, refactor, upgrade, migrate, add tests | `cap:clarify` (by size) → `cap:specify` → `cap:plan` → `cap:tasks` → `cap:analyze` (large) → `cap:implement` → `cap:verify` → `cap:review` → `cap:finish`; flag: behavior change or preserving | done command green, or `no project check` stated and the task's own checks run; each acceptance scenario passing; preserving work: same behavior before and after, plus a compatibility check for upgrades and migrations | "it compiles", a file changed, the agent says so | Gate 1 by size, Gate 2 |
| W2 Understand | an answer: how it works, where it is used, what a change affects, why it was decided | `cap:explore` → `cap:explain` | every claim cites `file:line`, a command run or a commit, labelled; traces walked | plausible prose without a location | read-only |
| W3 Decide | a choice: architecture, technology, trade-off, estimate | `cap:decide` | a decision record, or the line in the plan's `Decisions` when R56 asks for no record, with alternatives, criteria and reasons, approved by the user | the agent's preference alone | always the user's call |
| W4 Investigate | a proven cause: bug, incident, flaky test, regression commit, bottleneck | `cap:debug` → W1 | a reproduction, and an experiment showing the cause | a likely cause; a fix that hides the symptom | production access: HALT |
| W5 Audit | findings: review, security, smells, duplication, conventions, vulnerable dependencies | `cap:audit` | each finding with location, evidence and severity; false positives checked; fixes go through W1 | a list of generic best practices | read-only |
| W6 Document | docs, guides, diagrams that match the code | `cap:document` | every command in the doc ran; every name and path exists; diagram edges match real calls | docs that read well but were not checked | authority files: Gate 1, then the explain brief (`cap:explain`) before shipping |
| W7 Operate | a change in a real environment: deploy, rollback, secrets, monitoring, backups | `cap:operate` | the observed state of the environment, and a recorded rollback path | "the command exited 0" | HALT before every action |
| W8 Measure | a better number | `cap:improve-metric` (baseline → W1 → re-measure) | before and after with the same method, noise stated | one run; a different method | Gate 2 |

By size (`references/agents.md`): small W1 skips specify, plan, tasks and
analyze (the task and its acceptance are the spec); medium keeps them in
one plan file (a brick's own artifacts stand in where its skill serves a
phase, `references/agents.md`); large adds a spec folder and runs analyze before
implement.

## Situations

| Situation | User says something like | Type |
|---|---|---|
| S1 Start from an idea, empty repo | "I want to build X" (empty repo) | `playbooks/start.md`: W3 → W1 |
| S2 Join or adopt an existing repo | "I just cloned this, where do I start?" | `playbooks/adopt.md`: W2 |
| S3 Fix a bug | "X is broken" | W4 → W1 |
| S4 Add a feature | "Add X" | W1 (change) |
| S5 Change existing behavior | "X should do Y instead" | W1 (change) |
| S6 Refactor | "Clean up X, keep behavior" | W1 (preserving) |
| S7 Learn / understand code | "How does X work?", "Explain this diff" | W2 |
| S8 Review before merge, or of any finished work | "Review my branch", "is it really done?" | W5, scoped to the branch diff (`cap:review`); finished work of any kind: `../review-work/SKILL.md` |
| S9 Improve a metric | "Make X faster / more accurate" | W8 |
| S10 Resume earlier work | "Continue where we left off" | `cap:session` (resume), then the paused type |
| S11 Don't know what's next | "What should I do now?" | `playbooks/next.md` |
| S12 Agent keeps making the same mistake | "Stop doing X", "improve the harness" | `playbooks/harness-improvement.md` |
| S13 Join a repo that already has a profile | "I'm new on this team, how do we work here?" | W2 over the profile, plans, glossary and `AGENTS.md` (`playbooks/join.md`) |
| S14 Disagree with a decision the agent took alone | "Undo the choice you made" | W1 on the decision's commits, after the user's yes (`playbooks/undo.md`) |
| S15 Make a design or technology choice | "Monolith or microservices?", "Estimate this" | W3 |
| S16 Investigate without a known bug | "Prod is down", "this test is flaky", "which commit broke X?" | W4 (production: HALT) |
| S17 Audit for quality or security | "Check for vulnerabilities", "is this API safe?" | W5 |
| S18 Write or update documentation | "Document this module", "draw the architecture" | W6 |
| S19 Deploy or operate | "Deploy to staging", "roll back" | W7 |
| S20 Upgrade or migrate | "Upgrade React", "migrate this data" | W1 (preserving) with a compatibility check; a live data move is W7 |
| S21 Write or strengthen tests only | "Add tests for X", "raise coverage" | W1 (preserving, tests only: no production code changes) |

## Done evidence

The final report of every task ends with a "Done evidence" list: one item
per evidence its type requires (a chain: every type in it), each labelled
`measured`, `inferred` or `guess`. A missing item makes the status
`not done: <gap>`, never "done". Code work of medium or large size adds the
path of its report (`fallbacks/finish/FALLBACK.md`, step 3). Work with a yardstick adds each of its points, met, not
met or not checked, with proof; every report names the shortcuts taken, or "no shortcuts" (`references/yardstick.md`, SPEC R62).
