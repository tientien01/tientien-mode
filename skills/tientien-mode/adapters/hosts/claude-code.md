# Adapter: Claude Code (host)

Host specifics the portable files leave out. Read with
`references/agents.md` when starting agents on this host.

- Invocation: installed as a plugin the skill is
  `/tientien-mode:tientien-mode`; copied into a project it is
  `/tientien-mode`. Hooks come from the plugin's `hooks/hooks.json`.
- Subagents: the Agent tool. A parallel writer gets
  `isolation: "worktree"`. When that is refused (on Windows git can resolve
  the worktree to another drive-letter case, `d:` vs `D:`), create the
  worktree with `git worktree add <dir> -b <branch>` and give the agent its
  absolute path in the kickoff.
- Background work: a Bash call with `run_in_background: true`; the harness
  notifies when it exits, so never poll it.
- Role files: `scripts/gen_roles.sh` writes `.claude/agents/tt-<role>.md`
  with the model from the profile's `roles`.
- Built-in agents when no brick offers the capability: `Explore` for
  `cap:explore`, `web-fetch` for web pages.
- Hooks: installed as a plugin, the plugin's `hooks/hooks.json` runs this
  skill's hook script `hooks/scripts/tt_hook.sh` with `sh` through
  `${CLAUDE_PLUGIN_ROOT}`; it stays silent in projects without `.tientien/`
  and needs no Python (on Windows, Git Bash provides `sh`). The profile's
  `hooks:` block turns one hook off; the host's `disableAllHooks` turns
  off every hook. A new hook starts in `.claude/settings.json` (SPEC R53). Copied into a project, the project's
  `.claude/settings.json` runs them through `$CLAUDE_PROJECT_DIR`, and
  `scripts/tt_check.sh` checks that those paths exist.
- Headless (`claude -p`): the plugin's files sit outside the project and
  no one can approve a read, so pass `--add-dir <skill folder>`; without
  it the router cannot read its own playbooks and stops (seen in the
  v0.2 acceptance run).
- Installed plugins (`playbooks/plugins.md`): `claude plugin list --json`
  (checked on 2.1.340): each entry's `id` is `<name>@<marketplace>`; use
  the entries with `enabled: true` (a `local` scope one only for its
  `projectPath`); `mcpServers` shows what it adds. Its skills, agents and
  commands are the `SKILL.md`, `agents/*.md` and `commands/*.md` under
  `installPath`; read their front matter only. Plugins loaded for one
  session (`--plugin-dir`) are not in that list; take them from the
  session's own skill list (the `<plugin>:<skill>` names) and say so.
- Transcripts for `playbooks/harness-improvement.md`:
  `~/.claude/projects/<project>/*.jsonl`.
