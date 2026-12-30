# Adapter: Codex (host)

Host specifics when the user works in Codex itself. Codex reached from
another host as a second model is `adapters/second-model/openai.md`.
Sources: OpenAI's Codex skills docs (read 2026-12-16); items marked
"unverified" have not been tried in a Codex session.

- Invocation: the skill is copied to the repo's `.agents/skills/` by
  `sh install.sh codex` (from the
  tientien-mode repository) and started as `$tientien-mode <task>` (or
  picked from `/skills`). Whether the text after `$tientien-mode` reaches
  the skill like `$ARGUMENTS`: unverified; when it does not, take the task
  from the user's message.
- Resolver key: `sh scripts/tt_resolve.sh --host codex --root <repo root>`; no catalog
  candidate lists this host yet, so every phase resolves to its fallback.
- Implicit invocation: the skill and every fallback ship
  `agents/openai.yaml` with `policy: allow_implicit_invocation: false`.
  Codex then leaves them out of the list it gives the model (seen with
  `codex debug prompt-input`, 0.171.0) and starts the skill only when named
  (from the docs; unverified in a session). The router reads the fallback
  files itself.
- Skill folders Codex reads (for plugin discovery, SPEC R31): every
  `.agents/skills/` from the working folder up to the repository root,
  the user's `$HOME/.agents/skills/`, the admin `/etc/codex/skills/`, and
  skills bundled with Codex. Plugins add skills too; the docs give no
  command that lists them, so list the folders above and say so
  (`playbooks/plugins.md`).
- Subagents: role files come from `scripts/gen_roles.sh` as
  `.codex/agents/tt-<role>.toml`. A Codex agent file cannot set a sandbox;
  a writer role works in its own worktree (`git worktree add <dir> -b
  <branch>`) and ends with `scripts/tt_guard.sh` like on every host.
- Hooks: the Codex install adds none on this host; read the
  session state the hooks would inject (mode, active plans and the
  first missing Spec, Plan or Tasks section of each; the friction count
  when that log is on)
  from the profile's `plans` folder and `.tientien/state/` at start.
- Disable without deleting: `[[skills.config]]` with `enabled = false` in
  the user's `.codex/config.toml` (the user's file; never edited by the
  agent).
