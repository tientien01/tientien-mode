# Adapter: OpenAI as a second model (Codex)

Read before any call that sends work to OpenAI from another host. The
policy for any second model is in `references/agents.md` (Second model);
this file holds the OpenAI specifics. Two ways reach it, with separate
names in `catalog/bricks.yaml`: the review plugin inside Claude Code (brick
`codex-plugin`) and the Codex CLI as a role runtime (`runtimes.codex`, the
`codex` entries in the profile's `roles`). Codex as the host the user
works in is `adapters/hosts/codex.md`.

- Data: both send diffs to OpenAI (provider `openai`). They run only when
  the profile's `data_consent` lists `openai`; otherwise say "Codex: no
  data consent in the profile" and continue without it.
  `scripts/tt_run.sh` refuses to start without it. Never `.env*` or
  credentials.
- Plugin commands (brick `codex-plugin`): the model cannot invoke slash
  commands, so ask the user to type
  `/codex:review --base <default branch> --background`
  (`cap:branch-review`; the default branch per Gate 2 in
  `core/autonomy.md`) or `/codex:adversarial-review <focus>`
  (`cap:adversarial-review`). `codex:codex-rescue` is an agent; start it
  with `--fresh`, diagnosis only, edit nothing (`cap:rescue`), and only
  after the user's OK, like `cap:arena-build`, which also runs in its own
  worktree.
- Role runtime: a role mapped to `codex` in the profile starts through
  `sh scripts/tt_run.sh <role> <card>`, never a bare `codex exec`: it sets
  the sandbox from the role's level and the model and effort from the
  profile, stops the run after 30 minutes (`--timeout`) or when Codex's own log says again
  and again that the connection is gone (5 to 6 minutes after the cut; Codex itself would wait
  on), and says whether the
  answer counts (exit codes: head of the script). In solo mode add
  `--user-asked`, only when the user did. `scripts/gen_roles.sh` writes `.codex/agents/tt-<role>.toml`.
- As Builder: `tt_run.sh builder <card> --cwd <linked worktree> --base <commit>
  --allow <file> --protect <test>`. It has a shell inside the `workspace-write` sandbox: no network, and
  no writing outside the worktree and the temporary folder, so a check that needs a tool's
  cache may fail there. The Lead's own run counts.
- Background: start the plugin's companion with `--wait` inside a
  background shell call (the host adapter says how) and keep working
  until its completion notice. Never `task --background` (detached
  worker) on Windows. `/codex:review --background` is fine: the companion
  ignores the flag for reviews, and the command itself uses a background
  shell call.
- Availability: no check beforehand. `tt_run.sh` ends with 4 when Codex is not
  installed, not logged in or out of quota, and with the line to go on; for the
  plugin's commands `/codex:setup` tells. Go on with the host alone.
- Hand-over: when the main model is out of quota, the user can open Codex
  in the repo as Lead and resume from the active plan, or run
  `/codex:transfer` while the main model still answers.
