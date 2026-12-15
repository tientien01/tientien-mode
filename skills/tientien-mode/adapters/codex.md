# Adapter: Codex (second model and role runtime)

Read before any Codex call. The policy for any second model is in
`references/agents.md` (Second model); this file holds the Codex specifics.

- Data: Codex sends diffs to OpenAI (provider `openai` in the catalog).
  It runs only when the profile's `data_consent` lists `openai`; otherwise
  say "Codex: no data consent in the profile" and continue without it.
  `scripts/tt_run.sh` refuses to start without it. Never `.env*` or
  credentials.
- Plugin commands (catalog brick `codex`): the model cannot invoke slash
  commands, so ask the user to type
  `/codex:review --base <default branch> --background`
  (`cap:branch-review`; the default branch per Gate 2 in
  `core/autonomy.md`) or `/codex:adversarial-review <focus>`
  (`cap:adversarial-review`). `codex:codex-rescue` is an agent; start it
  with `--fresh`, diagnosis only, edit nothing (`cap:rescue`), and only
  after the user's OK, like `cap:arena-build`, which also runs in its own
  worktree.
- Roles: a role mapped to `codex` in the profile starts through
  `sh scripts/tt_run.sh <role> <card>`, never a bare `codex exec`: it sets the
  sandbox from the role's level and the model and effort from the profile.
  `scripts/gen_roles.sh` writes `.codex/agents/tt-<role>.toml`.
- Background: start the companion with `--wait` inside a background shell
  call (`adapters/claude-code.md`) and keep working until its completion
  notice. Never `task --background` (detached worker) on Windows.
  `/codex:review --background` is fine: the companion ignores the flag for
  reviews, and the command itself uses a background shell call.
- Availability: the first time a session needs Codex, check readiness
  (`/codex:setup`). Not installed or not logged in → note "Codex
  unavailable" and continue with the other vendor.
- Hand-over: when Claude is out of quota, the user can open Codex in the
  repo as Lead and resume from the active plan, or run `/codex:transfer`
  while Claude still answers.
