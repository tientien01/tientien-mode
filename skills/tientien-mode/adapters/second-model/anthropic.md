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
- Reviewer and Builder only. As Reviewer Claude gets `Read`, `Grep` and `Glob` in a throwaway copy: no shell,
  no edit, no plugins, no connected tools; the launcher puts the diff in the prompt.
  So it runs no test, and its findings are `inferred` until the Lead proves them.
  A Skeptic must run commands and stays on the host.
- As Builder (`tt_run.sh builder <card> --on claude --cwd <linked worktree>
  --base <commit> --allow <file> --protect <test>`) it also gets `Edit` and `Write`, still no shell: Claude Code
  has no wall around a shell on native Windows. `--restricted` keeps the file tools inside
  the worktree and refuses git and tool settings (probed 2026-12-31, 2.1.358, native
  Windows only; `evals/probe-claude-writer.sh` repeats it). Without that flag: exit 4.
  Read the diff, then run the check yourself.
- Before Codex starts Claude as a Builder, ask the user in the conversation and wait for
  the yes. Codex's automatic reviewer may approve the command instead of a person, and the
  launcher cannot tell the two apart.
- From Codex: its sandbox has no network, so the launcher reports "unchecked" with a
  refused connection. Ask to run this one command outside the sandbox; the user
  approves it each time. Never full access, and no standing permission by yourself
  (seen 2026-12-31, Codex 0.180.0).
- Lost connection: Claude says it once, about 3 minutes after the cut, and would wait 10 more;
  the launcher stops it after 2 without a word (exit 4, "connection lost").
- Cost: `--budget` stops a run at that many USD as the CLI counts it (default 2).
- Not installed, not logged in or out of quota: exit 4 with the line to go on. Codex
  alone is enough.
