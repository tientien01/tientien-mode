# tientien-mode

A working contract for coding agents. It decides **who does what**, **when
to stop and ask the human**, and **what evidence counts as done**. *How* is
delegated to whatever you have installed; with nothing installed, every
task still has a built-in fallback.

- Routes each task to a **capability** (`cap:implement`, `cap:explore`,
  `cap:security-review`, ...). An installed engine (skill pack) serves it
  when present; otherwise a plain playbook does.
- **Autonomy with gates**: reversible work proceeds and is logged; authority,
  scope and cost questions are parked for you; push, merge and other
  outward actions always stop.
- **Done = tool-checked evidence**: your done command plus acceptance tests
  the builder did not write; review findings count only with evidence.
- **Roles, not vendors**: Builder, Test-author, Reviewer, Skeptic, Scout are
  contracts; your profile maps each to Claude, Codex or another model.

## Install

Requirements: git and POSIX `sh` (macOS, Linux; on Windows, Git Bash from
Git for Windows). No Python, Node or uv: every script a user runs is `sh`
(SPEC R54). Without `sh` the hooks and role scripts do not run and nothing
else breaks.

**Claude Code** (plugin, this repo is its own marketplace):

```
/plugin marketplace add tientien01/tientien-mode
/plugin install tientien-mode@tientien-mode
```

Start it with `/tientien-mode:tientien-mode [solo|team] [task]`.

**Codex**, as a plugin (session state and a guard that refuses a push; new, tried
in one live session on Windows):

```sh
codex plugin marketplace add tientien01/tientien-mode
codex plugin add tientien-mode@tientien-mode   # then open /hooks in Codex and trust its hooks
```

or, instead of the plugin and without hooks, as a skill in one repository:

```
git clone https://github.com/tientien01/tientien-mode
cd <your project>
sh <path to clone>/scripts/install.sh codex      # -> .agents/skills/ (tientien-mode and the skills below)
```

**Cursor** (Agent Skill, personal): `sh <clone>/scripts/install.sh cursor`
(copies to `~/.cursor/skills/`). Hooks and role launchers are
Claude Code and Codex only in v0.

## Skills

| Skill | What it does |
|---|---|
| `tientien-mode` | The working mode. Only you start it |
| `work-report` | Writes the report of a finished piece of work, in your chat language: what went wrong before, what happens now, the code that does it, and a command to check it. The working mode uses it at the end; you can also ask for it |
| `make-skill` | When a procedure or a correction comes back, turns it into a skill or something smaller: looks for an existing one first, asks before it writes, tries it with and without. The working mode offers it; you can also ask for it |
| `explain` | Explains a plan, a change, a piece of code or an earlier reply to someone who did not follow the work: what it is, one real example, why, what can go wrong, what you must do. Plans are explained this way without asking |
| `rephrase` | Turns a vague request into a clear one before work starts: separate goals, the right terms in plain words, what was assumed, one question. Starts nothing |
| `research-decision` | For "X or Y?": official documents and what comparable projects chose, with links and dates, where your case differs, then a record of what you chose |
| `help` | Where the project stands, what is broken or not set up, three next steps with the text to type, and which skill serves a need |
| `review-work` | For finished work of any kind, from an agent or a person: accept, fix first, or cannot be judged, with each thing you asked for and the proof. Changes nothing |
| `fact-check` | Follows the statements of a text, or of the project's own documents, to their source: right, wrong, or not what the source says, each with a corrected sentence |
| `challenge-plan` | Before you say yes to a plan: go, change this first, or do not do it, with what it wrongly takes for granted, what cannot be undone and what is simpler. Changes nothing |
| `red-team` | Attacks your own running product with input nobody thought of, in a copy and after your yes: what broke, how badly, and the cases to keep as tests |
| `recover-task` | For work that went wrong or broke off: where it really stands, what to keep, redo or undo, and two or three ways on. Changes nothing before you choose |
| `postmortem` | After a failure that got past the checks: every step that let it through, and one or two changes that would have stopped it |
| `capture-knowledge` | Keeps what a piece of work taught in `docs/knowledge/`, by topic, in words you can learn from. Often the answer is "nothing new" |
| `choose-model` | Proposes model and thinking level for each role, with source and date; after your yes agents follow it. Only you start it |
| `write-agents-md` | Cleans up or writes `AGENTS.md`: only what an agent cannot find by itself, each removal with its reason. Only you start it |
| `make-verifier` | A repeatable way to use your product as a person would, shown to fail on a planted fault. Only you start it |
| `improve-skill` | Finds skills that are wrong, unused, doubled or out of date, with evidence, and tries the repair. Only you start it |
| `evaluate-skill` | Measures a skill: the same requests with it and without it, then keep, improve or drop, with the cost. Only you start it |
| `review-workflow` | Reads past sessions of this project and shows habits worth changing. Only you start it |

## First run

In a project without `.tientien/profile.yaml`, the skill runs
`playbooks/init.md`:

1. detects the repo (empty, has a `SPEC.md`, has code), the stack, the
   check command it already uses (from its docs, a runner or CI, with the
   source shown), its tool rules, and other agent CLIs on your PATH;
2. shows the detected setup and a dry run in one "ok?" line, and asks only
   for a value it could not detect, one question at a time with a
   recommended answer;
3. writes three files, `.tientien/profile.yaml` (`done`, `authority`, and
   only what differs from a default), `.tientien/.gitignore` and a marked
   block in `AGENTS.md`; then it runs `scripts/tt_check.sh`, which names a
   misspelt key or value, and the check command once.

The block, at most 15 lines, gives every agent the daily rules even when
nobody types the command: the check command, the project's tool rules, and
to ask before a push, pull request, merge, tag or deploy. Your own rules
outside the block win over it.

You do not need to choose an engine. When a fallback is used often, add a
skill pack to `bricks` in the profile and map it in `catalog/bricks.yaml`.

## What changes where

| You want to change | Edit |
|---|---|
| Any setting, its meaning and default | `.tientien/profile.yaml`; every key is in `skills/tientien-mode/references/profile.md` |
| Who plays each role (e.g. Test-author on Codex) | `.tientien/profile.yaml` → `roles` |
| Turn an engine on or off | `.tientien/profile.yaml` → `bricks` |
| Allow a second model to receive your diffs | `.tientien/profile.yaml` → `data_consent` (empty by default) |
| Turn one tientien-mode hook off | `.tientien/profile.yaml` → `hooks`; the push guard only in your personal file |
| Your own chat language, context limits, friction log | `.tientien/profile.local.yaml` (yours, gitignored; see `references/profile.md` in the skill) |
| Which skill serves a capability | `skills/tientien-mode/catalog/bricks.yaml` |
| Host specifics (Claude Code, Codex) | `skills/tientien-mode/adapters/` (`hosts/`, `second-model/`) |
| Review, evidence and risk rules (all projects) | `skills/tientien-mode/references/agents.md` |

The portable core (`SKILL.md`, `worker.md`, `core/`, `roles/`,
`references/`, `playbooks/`, `fallbacks/`) names no engine, host or
project; this repo's dev check `scripts/doctor.py` fails if one leaks in.

Per project, tientien-mode keeps `.tientien/profile.yaml` (committed),
`.tientien/state/mode` (personal solo/team choice, gitignored) and, if you
ask for it, `.tientien/profile.local.yaml` (personal, gitignored). A log of
failed checks and corrections, `.tientien/state/friction.md`, is written only
if that personal file says `hooks: {friction: on}`; it stays out of git.
Plans and decisions appear when first used. Setup never
edits your root `.gitignore` in a repo that has files; it says when `.env` is
not ignored. No `CLAUDE.md` is created: Claude Code reads `AGENTS.md` itself
from 2.1.277. On an older version, add a `CLAUDE.md` holding `@AGENTS.md`.

## Develop

```
uv sync
sh scripts/check_quick.sh   # while editing: lint, types, the tests that go with the change
bash scripts/check.sh   # before a commit: ruff, mypy, pytest, tt-doctor, tt-check, plugin validation
```

Specification (product authority): [`SPEC.md`](SPEC.md), with its
requirements by area in [`docs/spec/`](docs/spec/routing.md); its terms, one
line each: [`GLOSSARY.md`](GLOSSARY.md). Milestones: `SPEC.md` section 7; active
plans in `docs/plans/active/` (open defects:
[`known-defects.md`](docs/plans/active/known-defects.md)), finished ones
(e.g. [`v0.3-spec-flow.md`](docs/plans/completed/v0.3-spec-flow.md)) in
`docs/plans/completed/`; plans nobody works on yet in
`docs/plans/backlog/`. Decisions:
[`docs/decisions/log.md`](docs/decisions/log.md); research notes on prior
art: [`docs/research/prior-art.md`](docs/research/prior-art.md).

## License

[MIT](LICENSE)
