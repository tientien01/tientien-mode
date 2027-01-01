# Profile keys

Read when writing or changing `.tientien/profile.yaml`. Only `done` and
`authority` are required (SPEC R37). Leave a key out while its default
fits: a line that repeats a default is one more line to keep true.

The file is a small part of YAML: `key: value`, one level of nesting,
`[a, b]` and `{a: 1}` on one line, `# comments`. After an edit run
`sh <skill folder>/scripts/tt_check.sh --root .`: it warns about a key or
value nothing reads and names the likely word. A key it does not know has
no effect. After a change to `done`, `tooling`, `authority`, `plans` or
`decisions` run
`sh <skill folder>/scripts/tt_scaffold.sh --root . --apply`: the `AGENTS.md`
block repeats them.

## Personal settings

`.tientien/profile.local.yaml`, beside the profile and in the same format,
is one person's own and never committed (SPEC R37). It wins over the profile
for five settings and holds nothing else:

    language: {chat: vi}
    context_window: 1m
    context_budget: 300k
    hooks: {halt_guard: off, friction: on}

- Write it only when the user asks. First see that
  `.tientien/.gitignore` has the line `/profile.local.yaml`.
- `halt_guard: off` works only here, and only while git does not track the
  file. The agent never writes that line: it prints it for the user to paste
  (`core/autonomy.md`).
- `friction: on` works only here. It turns on the friction log, a private
  file that quotes failed commands and corrections. Before the log is on,
  see that `git check-ignore .tientien/state/friction.md` names it.
- `tt_check.sh` warns about any other key, and when git tracks the file. A
  new worktree does not have the file.

## Keys

| Key | Meaning | When absent |
|---|---|---|
| `done` | The one command that formats, lints and tests; setup adds where it was found as a comment. Empty is legal and reported as `no project check` | a problem: the line is required |
| `authority` | List of files that win over tientien-mode; a conflict is reported, never resolved | a problem: the line is required |
| `language` | `{chat: en, files: en}`: replies to the user; code, docs and commit messages. One of the two is enough | chat: the language the user writes in; files: English |
| `mode` | `solo` or `team`; each person's `mode` file in `.tientien/state/` wins | `solo` |
| `project` | The name used in scaffolded files | the folder's name |
| `plans` | Folder of active plans; no spaces in the path | `docs/plans/active` |
| `decisions` | Folder of decision records | `docs/decisions` |
| `specs` | Folder of large features, one folder each (SPEC R41) | `docs/specs` |
| `templates` | `{plan: <file>, decision: <file>}`: the project's own; `plan` is needed when the key is set | the skill's `templates/` |
| `workflow` | File to follow when no route fits | `AGENTS.md` |
| `tooling` | List of project tool rules, e.g. `["Use uv; never pip install"]`; the `AGENTS.md` block repeats them, so keep them few and short | none |
| `tests` | List of globs a tests-only role may change (files, not a command) | `["tests/*"]` |
| `stack` | List such as `[python]`, matched by the catalog's `when: {stack: ...}` | none: candidates that need a stack are dropped |
| `bricks` | List of installed packs the router may use, first one preferred (`catalog/bricks.yaml`) | none: every phase runs its fallback |
| `overrides` | `{<capability>: <skill or agent>}`: what serves a phase here | the catalog's candidates |
| `data_consent` | List of providers allowed to receive diffs, for a second model (SPEC R35) | none allowed |
| `models_checked` | The day the models in `roles` were last chosen, `YYYY-MM-DD`; the skill `choose-model` writes it, `tt_check.sh` gives a note after 90 days | no note |
| `roles` | `{<role>: <runtime>}` for team mode (`references/agents.md`). A runtime is the host's own or one under `runtimes` in the catalog, as `<runtime>`, `<runtime>-<model>` or `<runtime>:<model>`, with an optional `@<effort>` (`low`, `medium`, `high`, `xhigh`, `max`; `none` and `minimal` where the runtime has them) | a role left out runs as `lead` |
| `routes` | List of project-only router rows, each `"<task>: <route>"` | none |
| `size_tiers` | `{small: 3, large: 10}`: file counts for the size tier (SPEC R30) | 3 and 10 |
| `default_branch` | Its name, only when git has no `origin/HEAD` | read from git; known to neither, every merge is asked |
| `context_window` | Tokens in your model's window, e.g. `1m` | the host's setting, else 200000 |
| `context_budget` | Warn at this many tokens | 40 % of the window |
| `hooks` | `{<hook>: off}` for `session_state` or `context_budget`; `halt_guard: off` and `friction: on` work only in the personal file | all on but `friction` |
| `schema` | Version of this format; `tt_check.sh` names the upgrade when it changes | 1 |
