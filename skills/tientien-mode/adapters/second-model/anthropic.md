# Adapter: Anthropic as a second model (Claude)

Read before any call that sends work to Anthropic from another host. The policy
for any second model is in `references/agents.md` (Second model); this file holds
the Anthropic specifics. Claude Code as the host the user works in is
`adapters/hosts/claude-code.md`.

- Data: the diff and the files Claude opens go to Anthropic (provider `anthropic`).
  `scripts/tt_run.sh` starts only when the profile's `data_consent` lists it.
- Start: `sh scripts/tt_run.sh reviewer <card> --on claude --base <commit>`, never a
  bare `claude -p`. Without `--base` only uncommitted work is in the prompt. The profile maps the role, for example
  `reviewer: [codex, claude-opus-5-6]`.
- Reviewer only. Claude gets `Read`, `Grep` and `Glob` in a throwaway copy: no shell,
  no edit, no plugins, no connected tools; the launcher puts the diff in the prompt.
  So it runs no test, and its findings are `inferred` until the Lead proves them.
  A Skeptic must run commands and stays on the host.
- From Codex: its sandbox has no network, so the launcher reports "unchecked" with a
  refused connection. Ask to run this one command outside the sandbox; the user
  approves it each time. Never full access, and no standing permission by yourself
  (seen 2026-12-31, Codex 0.180.0).
- Cost: `--budget` stops a run at that many USD as the CLI counts it (default 2).
- Not installed, not logged in or out of quota: exit 4 with the line to go on. Codex
  alone is enough.
