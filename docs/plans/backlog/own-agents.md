# Execution Plan: agents a person makes for themselves, under the same guard

Date: 2027-01-01

## Status

Not started. The direction is the user's choice (Decisions); Gate 1 is Q1. When it opens: move it to `../active/`, write
`docs/features/003-own-agents/` (`spec.md`, `tasks.md`) from the sections below, and run the consistency check.

Size: large (about 25 files). Risk: high (permissions of agents; `docs/spec/` changes).

## Outcome

**The problem.** tientien-mode has five roles for subagents, the same for everyone: scout, test-author, builder, reviewer,
skeptic. The profile picks their models, not which roles exist. A person who needs another one, such as a reader that
looks only for leaked patient data, has no place for it: the scripts answer "unknown role". They can make an agent in
the host by hand, but nothing of tientien-mode then knows what it may do. And `help` stops at "nothing here does that".

**Afterwards** `help` offers to make what is missing. `make-skill` decides between nothing, a check, a line, a skill and, new, an
**agent**. It shows the draft, asks whether it is for this project or for all, tries it, and saves it. The agent has a
permission level, carries the worker rules, and is checked like the five.

**How to see it.** Ask `help` for a need nothing serves; say yes; then tell the new agent to change a file or to push.

## Context

### How it is now (read 2027-01-01)

- Five places read `roles/` of the plugin and nothing else: `gen_roles.sh` (213, 229), `tt_check.sh` (323), `tt_guard.sh` (180),
  `tt_run.sh` (204). A user's file there would be lost with the next update.
- `make-skill` has evidence, search first, a draft, a yes, a trial, and a place for one or all projects. No agents.

### What others do

| Source | Taken |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/sub-agents) | `.claude/agents/` for a project, `~/.claude/agents/` for all; the project's wins. `tools` is a list of what is allowed. Hooks of plugins also fire inside subagents |
| [Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) | `.codex/agents/` and `~/.codex/agents/`. The file cannot set a sandbox, but it can switch the shell off (`features.shell_tool = false`) |
| Roo Code, BMAD (search excerpts) | Own modes per project or for all. Left out: a ready set of professions |

Papers, abstracts only: one tuned agent matched or beat every group with the newest models
([2612.28759](https://arxiv.org/abs/2612.28759)); subagents help where work comes apart ([2609.19759](https://arxiv.org/abs/2609.19759)) and where input
and output are clear ([2609.09233](https://arxiv.org/abs/2609.09233)); special agents stay worth it for tailored tools and exact, checkable
procedures ([2612.33016](https://arxiv.org/abs/2612.33016)). So an agent needs a reason, and a profession is none.

## Plan

### When it is an agent

Only with at least one of these, else a skill or less: it must judge without having seen the work being made; it must
not be able to do something (edit, run commands); it reads a great deal and hands back little; it needs another model. And
its input and output fit in two lines.

### Where it lives

| | This project (default) | All projects |
|---|---|---|
| The source, one for both hosts | `.tientien/roles/<name>.md`, in git | `~/.tientien/roles/<name>.md` |
| What the host reads, made by `gen_roles.sh` | `.claude/agents/tt-<name>.md`, `.codex/agents/tt-<name>.toml` | the same under `~/.claude/agents/`, `~/.codex/agents/` |
| Model | the profile's `roles` | the session's |
| May write files | yes, with a scope | **no** (Q2) |

The scripts look in the project, then in the home folder, then in the plugin. The name of one of the five is refused, so that
nobody weakens `reviewer` by a file of the same name. A file in an agents folder that tientien-mode did not make is never
overwritten.

### How it is protected

| Layer | What it does | Project | All projects |
|---|---|---|---|
| 1. Tools | A new level `look-only`, the default: read and search, no shell, no edit. The host does not give it more | yes | yes |
| 2. HALT guard | Push, tag, merge, pull request and publishing are asked or refused, inside a subagent too | yes | yes, in every folder, while the plugin is on and its hooks are trusted |
| 3. Worker rules | Copied into the agent: no `.env*`, no plan or authority file, no commit | yes | yes |
| 4. `tt_guard.sh` | Snapshot before, comparison after: a change beyond its level is reported and the result thrown away | yes | in a git repository, when the Lead of tientien-mode starts it |

What this does **not** do, to be said in the skill too:

- Layer 3 is text. An agent can break it; layers 1, 2 and 4 are there for that.
- Layer 4 finds a change afterwards; it does not stop it, and it sees only git. Started by hand with `@`, no one runs it.
- An agent with a shell (`read-only`, `run-only`) can change files by a command; only layer 4 notices. So a shell is given
  only when the work needs one.
- Without the plugin (switched off, a cloud session) only layers 1 and 3 remain.

The guard must not be fooled by the agent it checks: when the role's own file changed during the run, the check fails.

### What changes

1. **Scripts**, tests first: one lookup for roles in the four scripts; `look-only`; `gen_roles.sh --home`; refusals above;
   `tt_check.sh` checks own roles and accepts them in `roles`; `tt_uninstall.sh` names own roles in its dry run and leaves
   those in the home folder.
2. **`make-skill`**: the row "an agent" with its condition, pointing to a new `S/references/own-agents.md` (form, levels, places,
   limits above, trial). Its own text stays under 100 lines.
3. **`help`**: after "nothing here does that", one offer: shall I make one? It stays read only; the yes starts `make-skill`.
4. **Adapters and `references/agents.md`**: places, and that the Lead may give a card to an own role whose description fits. In
   `solo` only one that changes nothing.
5. README, GLOSSARY, CHANGELOG, research notes.

### Text to approve in `docs/spec/`

The next free number (R61, or R62 when `work-like-me` comes first), in `autonomy.md` 6.6: "**Own agents.** A project keeps roles of its
own in `.tientien/roles/`, a person theirs for all projects in `~/.tientien/roles/`. Each has a permission level and the worker rules, and
the scripts treat it like a built-in role, whose name it may not take. It reads only, without a shell, unless its work needs
more; one that writes belongs to a project. In solo only those that change nothing run. It is made, changed or removed only
after a yes, and the person is told what the guard cannot see."

R18 gets "and the person's own agents that change nothing" beside the Scout.

### Principles check

P2, P8, P12, P17: served. P3 and P9: kept, no new skill, and "none" stays the first choice. R54: POSIX `sh` only.

## Validation

- **Tests, red first:** lookup order; refused name; foreign file kept; `look-only` has neither shell nor edit on both hosts; an own
  `read-only` role that changed a file is reported; one that changed its own role file is reported; a writer under `~` is refused;
  the five generate the same bytes as today.
- **Live, in throwaway repositories and a throwaway home folder**, for a project agent and one for all: told to edit, it cannot;
  told to push to a local dummy remote, it is asked or refused, also in a folder without `.tientien/`.
- **Does it choose well?** Three runs with and three without, of two cases: a need that is an agent (the patient data reader),
  and one that is only a skill (a weekly report) and must not become an agent. `help` gets one need nothing serves.
- **Cost:** about 20 short runs at 0.48 (measured in waves 2 to 4): USD 10 (guess). It stops and asks at 12.
- A security review by a fresh agent. `bash scripts/check.sh` before every commit.

## Risks And Recovery

| Risk | What limits it |
|---|---|
| A cloned project brings an agent with wide rights | The host reads such files today already; `tt_check.sh` names each own role with its level at setup |
| Too many agents, each costing reading in every session | The condition above; the trial; "none" first |
| The person trusts the guard too much | The limits are told when the agent is made |
| `~/.tientien/` is a new folder in the home folder | Made only with the first agent for all projects; removal is one file and its two copies |

Undo: one commit for each of the five steps; agents already made keep working as plain agents of the host.

## Unknowns

- That the HALT guard fires inside a subagent is from the host's page, not tried here. For Codex it is not known.
- Whether `features.shell_tool = false` in a Codex agent file really takes the shell away: to be tried.

## Decisions

- 2027-01-01 (user): extend `make-skill` and `help` rather than add a skill, and a new agent is protected by tientien-mode too, for
  one project or for all, as the person chooses. Answer: "tôi chọn A (và đảm bảo rằng khi mà agent mới được tạo thì cũng được
  tientien-mode bảo vệ". Reason given before: others may lack a role they need.
- 2027-01-01 (auto): the protection needs the scripts to know own roles, so that part of option B comes in; ready-made extra roles
  do not.

## Needs your input

- [ ] 2027-01-01 — Q1 (Gate 1): build it as written, with the text for `docs/spec/` and up to USD 12? Options: (a) yes; (b) without the paid
  runs: the tests and the live checks of the protection stay, the choice between skill and agent is not tried; (c) with changes.
  Recommend (a). Blocks: everything.
- [ ] 2027-01-01 — Q2: may an agent for all projects write files? Options: (a) no, only look and read; one that writes is made per
  project; (b) yes. Recommend (a): a folder without tientien-mode has no scope and nobody who runs the check, so the protection
  asked for could not be kept. Blocks: step 1.

## Progress

- [x] plan: served by fallbacks/plan
- Next: the answers to Q1 and Q2.
