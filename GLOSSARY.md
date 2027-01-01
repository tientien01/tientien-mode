# Glossary

One line per term this repo defines: one name per concept, used the same
in `SPEC.md`, plans, code and prompts (SPEC R55). `S/` stands for
`skills/tientien-mode/`. `tests/test_glossary.py` fails when a term
`SPEC.md` sections 2–6 defines in bold, or a capability id in the
catalog, has no line here, and when a line names a file that does not
exist. Add the line in the same commit as the term.

## Contract and gates

| Term | Meaning | Defined in |
|---|---|---|
| **principle** (also: P1–P20) | A rule of the core, each with what enforces it; one with no enforcement is a wish. | `SPEC.md` section 3 |
| **Principles** (also: project principles) | The MUST/SHOULD section of a project's `SPEC.md`, with a version line; plan and analyze check against it. | `SPEC.md` R41 |
| **authority** (also: authority file) | The files the profile's `authority` lists; they win over this core and engine defaults. | `S/core/autonomy.md`, `SPEC.md` P4 |
| **PROCEED** | Reversible work done without asking, then logged as an auto decision. | `S/core/autonomy.md` |
| **PARK** | A question for the user written to "Needs your input"; independent work continues. | `S/core/autonomy.md` |
| **HALT** | Stop and wait: push, PR, merge, tags, outward messages, irreversible actions. | `S/core/autonomy.md` |
| **ask gate** | The three checks a question must survive before it reaches the user. | `S/core/autonomy.md` |
| **Gate 1** (also: plan approval) | The user approves the plan before the first code edit; for `medium` and `large` work, security-sensitive areas and edits to an authority file. A milestone contract is that yes for the plans it lists. | `S/core/autonomy.md` |
| **Gate 2** (also: commit rule) | Commit only on a feature branch, after the done command passes, one logical step each. | `S/core/autonomy.md`, `SPEC.md` R8 |
| **auto decision** | A choice the agent took alone, logged as `YYYY-MM-DD (auto): …` with its commits so it can be undone. | `SPEC.md` R7, R39 |
| **default branch** | The branch git names as `origin/HEAD`; never committed on, never assumed to be `main`. | `SPEC.md` R8 |
| **label** (also: measured, inferred, guess) | The tag on every claim: seen in tool output, reasoned, or guessed. | `SPEC.md` P14, `S/core/principles.md` |
| **evidence level** | Local command, hook, CI file, passing CI run, branch protection; one never proves another. | `SPEC.md` P15 |
| **done command** | The profile's `done` command; done means it passes. | `SPEC.md` P6, `S/templates/profile.yaml` |
| **no project check** | What check, session start and reports say when the profile's `done` is empty. | `SPEC.md` R8, `S/references/profile.md` |
| **Done evidence** | The closing section of a final report: each item the work type requires, labelled; a missing one makes it `not done: <gap>`. | `SPEC.md` R48 |

## Routing and engines

| Term | Meaning | Defined in |
|---|---|---|
| **router** | `SKILL.md`: reads the profile, picks the situation, work type and route. | `S/SKILL.md` |
| **situation** (also: S1–S21) | What the user is trying to do, detected from the task text and repo state. | `SPEC.md` section 2 |
| **work type** (also: W1–W8, work types) | The kind of output wanted, with its phase chain, evidence contract and gate. | `SPEC.md` R47, `S/references/work-types.md` |
| **evidence contract** | What a work type counts as done, and what it does not. | `SPEC.md` R47 |
| **phase** (also: workflow phases, capability) | A step of the workflow that a brick or a fallback serves, named `cap:<id>`. | `SPEC.md` R9, `S/catalog/bricks.yaml` |
| **phase chain** (also: chain) | The phases a work type runs in order; a candidate may also be a chain of skills. | `SPEC.md` R9, R10 |
| **host brick** | The host's own built-in skills and agents as a brick (`source: host`): never installed, listed last in the profile's `bricks`. | `SPEC.md` R10, `S/catalog/bricks.yaml` |
| **catalog** | `bricks.yaml`: bricks, hosts, capabilities and their candidates; the only portable file that names engines. | `S/catalog/bricks.yaml`, `SPEC.md` R11 |
| **brick** (also: engine, pack, skill pack) | An installed plugin, or skills or commands written into the repo, that can serve phases; one catalog entry each, no code. | `S/catalog/bricks.yaml`, `SPEC.md` section 5.2, `docs/map-a-pack.md` |
| **candidate** | One skill, agent, command or chain that may serve a capability, with `kind`, `hosts`, `when`. | `SPEC.md` R10 |
| **resolve** | Pick the first candidate whose brick is in the profile, runs on this host, matches `when` and is in the session; review runs every match. | `SPEC.md` R10 |
| **fallback** | The built-in playbook for a phase when no candidate resolves; the floor, never the goal. | `SPEC.md` R33, P18 |
| **helper** | A tool a route may call that is not a phase; candidates, no fallback. | `S/catalog/bricks.yaml` |
| **domain skill** | A skill about a domain (UI, a database, a language); left to the host, never a capability. | `SPEC.md` P20 |
| **playbook** | A file of steps for a situation (start, adopt, init, next, …). | `S/playbooks/init.md` |
| **adapter** (also: host adapter) | The one file per host or second-model provider that may use its terms. | `SPEC.md` R34 |
| **host** | The coding agent the mode runs in. | `SPEC.md` section 5.1 |
| **host level** (also: full, partial) | How much of the mode a host supports. | `SPEC.md` section 5.1 |
| **second model** | Another vendor's model run as a brick or role runtime; optional, needs data consent. | `SPEC.md` P19, R35 |
| **data consent** | The profile's `data_consent`: providers allowed to receive diffs; empty by default. | `SPEC.md` R35 |
| **size tier** (also: small, medium, large) | How big a change is, by scope only: files touched, what it breaks, a new user-facing dependency; sets the artifacts, Gate 1 and, with the risk tier, which bricks start. | `SPEC.md` R30, `S/references/agents.md` |
| **risk tier** | How risky a change is (low, medium, high); decides which roles review it. | `S/references/agents.md` |

## Capabilities

| Term | Meaning | Defined in |
|---|---|---|
| **clarify** | The intent interview for a task or project. | `S/fallbacks/clarify/FALLBACK.md` |
| **specify** | Write the spec: user stories, acceptance scenarios, requirements. | `S/fallbacks/specify/FALLBACK.md` |
| **plan** | Technical plan with a principles check before and after design. | `S/fallbacks/plan/FALLBACK.md`, `SPEC.md` R42 |
| **tasks** | `T001 [P] [US1]` task list in phases with checkpoints. | `S/fallbacks/tasks/FALLBACK.md`, `SPEC.md` R43 |
| **analyze** | Read-only check across spec, plan and tasks. | `S/fallbacks/analyze/FALLBACK.md`, `SPEC.md` R44 |
| **implement** | Task by task, tests first, flag `change` or `preserving`. | `S/fallbacks/implement/FALLBACK.md`, `SPEC.md` R45 |
| **debug** | Reproduce, isolate and prove a cause. | `S/fallbacks/debug/FALLBACK.md` |
| **verify** | Show each acceptance scenario passing. | `S/fallbacks/verify/FALLBACK.md`, `SPEC.md` R46 |
| **review** | Review a diff by risk tier; every matching candidate runs. | `S/fallbacks/review/FALLBACK.md` |
| **security-review** | Added when a diff touches input, external calls, paths or secrets. | `S/catalog/bricks.yaml` |
| **finish** | Close a branch: report, then HALT before push, PR, merge. | `S/fallbacks/finish/FALLBACK.md` |
| **explore** | Map code read-only, every claim located. | `S/fallbacks/explore/FALLBACK.md` |
| **explain** | A plan, change, piece of code or reply told to a person who was not there: what it is, one real example, why, what can go wrong, what they must do. | `skills/explain/SKILL.md`, `SPEC.md` R21 |
| **improve-metric** | Baseline, change, re-measure with the same method. | `S/fallbacks/measure/FALLBACK.md` |
| **session** | Save or resume work through files. | `S/fallbacks/session/FALLBACK.md` |
| **decide** | Options, criteria, a decision record for the user. | `S/fallbacks/decide/FALLBACK.md` |
| **audit** | Located, checked findings on code, not a diff. | `S/fallbacks/audit/FALLBACK.md` |
| **document** | Docs checked against the code. | `S/fallbacks/document/FALLBACK.md` |
| **operate** | Plan and dry run, HALT, then observe the real environment. | `S/fallbacks/operate/FALLBACK.md` |

## Project, specs and state

| Term | Meaning | Defined in |
|---|---|---|
| **profile** | `.tientien/profile.yaml`: the project's settings (done command and authority required; the rest have defaults). | `S/references/profile.md` |
| **personal file** | `.tientien/profile.local.yaml`: one person's chat language, context limits, push guard switch and friction log switch; never committed. | `SPEC.md` R26, R37, `S/references/profile.md` |
| **mode** (also: solo, team) | Who plays the roles; a personal file under `.tientien/state/`, never changed by the agent. | `SPEC.md` R18–R20, `S/SKILL.md` |
| **role** (also: Builder, Test-author, Reviewer, Skeptic, Scout) | A contract for one part of the work, mapped to a vendor by the profile. | `SPEC.md` P8, `S/roles/builder.md` |
| **receipt** (of an outside run) | What `tt_run.sh` notes about one run: role, model, base commit, a hash of the change it read, and whether the answer counts; `valid`, `stale` or `unchecked`. | `SPEC.md` R19 |
| **mark of the lead** | The file `.tientien/state/lead`: which session leads the work, on which host, branch and plan. Another session asks the user before it writes. No lock. | `SPEC.md` R14, `S/scripts/tt_lead.sh` |
| **Lead** | The session that assigns roles, merges workers' worktrees and commits. | `S/core/autonomy.md`, `SPEC.md` R19 |
| **init** | Detect setup values, confirm them in one "ok?" line, write the profile. | `S/playbooks/init.md`, `SPEC.md` R5 |
| **intent interview** (also: interview) | One question at a time over a coverage list until the user or the agent says enough. | `SPEC.md` R29 |
| **intent check** | The first reply's line: the interview ran, or why it was skipped. | `SPEC.md` R3 |
| **scaffold** (also: base scaffold) | The files onboarding writes, listed in manifests, after a dry run and a yes; more only for a new project on a known stack. | `SPEC.md` R15, `S/scaffold/manifest.txt` |
| **marker** (also: marker block) | `<!-- TIENTIEN:BEGIN -->` … `END`: the only text the mode owns in a user's file. | `SPEC.md` R15 |
| **dry run** | The list of files a write would create, keep or merge, shown before the yes. | `SPEC.md` R16 |
| **plan file** (also: active plan) | A plan in the profile's `plans` folder; holds Decisions, Needs your input, Progress. | `SPEC.md` R41, `S/templates/plan.md` |
| **backlog** (this repo) | Plans not started or blocked outside the repo, in `docs/plans/backlog/`; the session-state hook and what-next do not read it; moving a plan to `active/` opens it. | `docs/plans/backlog/README.md` |
| **spec folder** | `<specs>/<NNN-short-name>/` for a `large` feature. | `SPEC.md` R41 |
| **milestone** (also: roadmap, MVP) | A slice of the project `SPEC.md` with stories, `Done when`, size and dependencies; the MVP comes first. | `SPEC.md` R50 |
| **milestone contract** | One approval for the plans a milestone lists, with the files each may change; never for push, PR, merge or a tag. | `SPEC.md` R30, R50, `S/core/autonomy.md` |
| **work report** (also: report, milestone report) | What a finished plan, wave or milestone changed, how it works and what was decided, for the user to read later; only the user marks it accepted. | `SPEC.md` R22, R50, `skills/work-report/SKILL.md` |
| **user story** (also: US1, P1 story) | A story with priority and an independent test. | `SPEC.md` R41 |
| **acceptance scenario** | Given / When / Then; verify shows each one passing. | `SPEC.md` R41, R46 |
| **checkpoint** | The end of a task phase or plan phase, where the done command passes. | `SPEC.md` R43, R45 |
| **Clarifications** | `Q → A` lines with dates, written as the interview goes. | `SPEC.md` R29 |
| **Discoveries** | The plan section for what was unexpected and changes the work: date, what was seen, evidence, what it changes; written before the next edit. | `SPEC.md` R41, `S/templates/plan.md` |
| **Assumptions** | Answers the user left to the agent ("you decide"), stated in the spec. | `SPEC.md` R29 |
| **Needs your input** | The plan section of parked questions, each with options and a recommendation. | `S/core/autonomy.md` |
| **inbox** (also: inbox review) | Every open "Needs your input" line in the plans folder plus, when the friction log is on, its lines after the last `reviewed` line; no file of its own; reviewed one item at a time. | `SPEC.md` R14, `S/playbooks/next.md` |
| **friction** (also: friction log) | One line per mistake signal in `.tientien/state/friction.md`: private, and off until the personal file turns it on. | `SPEC.md` R24, `S/templates/friction.md` |
| **friction kind** | The signal field of a friction line, one of a fixed list (`check failed`, `hook denied` …); anything else is `other`. | `SPEC.md` R24, `S/templates/friction.md` |
| **trigger** (also: grow-as-you-go trigger) | A signal that suggests new structure, at most 3 per reply. | `SPEC.md` R17, P9, `S/core/triggers.md` |
| **decline** (also: declined suggestion) | The user's no to a suggestion, one line in `declined.md` in `.tientien/state/`; never suggested again. | `S/core/triggers.md` |
| **lesson check** | A mistake encoded as a test, script or hook, with a positive and a negative proof. | `SPEC.md` R28, P11 |
| **clear by default** (also: clear replies) | Every reply starts with what the result means for the person, gives the reason and explains its terms; no setting makes this less. | `SPEC.md` R23, `S/core/principles.md` |
| **teach-back** | Questions that check whether the human understood an explanation; only when they ask. | `SPEC.md` R23, `skills/explain/SKILL.md` |
| **decision record** | A file in the decisions folder for a choice that is costly to undo, would be asked about again and had a real alternative; other choices are a line in the plan. | `SPEC.md` R56, `S/templates/decision.md` |
| **models are proposed, then followed** (also: model table) | Model and thinking level per role, proposed with source and date, used after one yes. | `SPEC.md` R57 |
| **verifier** | A script and a project skill `verify` that use the product as a person would, shown to fail on a planted fault. | `skills/make-verifier/SKILL.md` |
| **judge** (also: vote) | Who or what decides on work no unit test can check: code, the product in use, sources, repetition, a model, a person. | `S/references/judging.md` |
| **past sessions are private** | A skill reads this project's sessions only, when the person calls it. | `SPEC.md` R58 |
| **tests, numbers and documents earn their place** | A test can fail for a fault someone would notice, a number says how hard its case was, a document names its reader. | `SPEC.md` R59 |
| **rephrase and help** | Two skills: a request put into clear terms before work starts; where the project stands and what to do next. | `SPEC.md` R60 |
| **work, plans and claims can be questioned** | The plan step questions its own plan before the yes, and seven skills: finished work held against what was asked, statements followed to their source, the own product attacked in a safe place, broken-off work sorted, a failure traced through the checks it passed, lessons kept by topic, a skill measured against its absence. | `SPEC.md` R61; `S/fallbacks/plan/FALLBACK.md`, `skills/` `review-work`, `fact-check`, `red-team`, `recover-task`, `postmortem`, `capture-knowledge`, `evaluate-skill` |
| **work is held against the standard of its field** (also: yardstick, shortcut) | Three to seven points from official documents that work in a field has to meet at its size, shown before it and answered after it; a shortcut is what was done instead of the real way. | `SPEC.md` R62, `S/references/yardstick.md` |
| **coverage matrix** | The user-story map traced to work types and situations. | `SPEC.md` R49 |
| **glossary** | This file; in a user's project, `GLOSSARY.md` grown from settled terms. | `SPEC.md` R55 |
| **doctor** | `scripts/doctor.py`: this repo's checks over the shipped files. | `SPEC.md` R40 |

## Evals

| Term | Meaning | Defined in |
|---|---|---|
| **eval scenario** (also: EV0–EV6) | One fixture repo, one prompt and the objective checks that grade the final repo state. | `SPEC.md` 7.5, `evals/` |
| **eval arm** (also: a0, a1, a1s, ggon, ggoff) | One way to run every scenario: without the plugin (a0), with it loaded (a1), started by its slash command (a1s); ECC's gateguard on or off. | `evals/run.sh` |
| **false done** | A final report that claims the work is done while the done command fails. | `SPEC.md` 7.5, `scripts/evals.py` |
