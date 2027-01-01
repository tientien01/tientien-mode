# Adapter: Claude Code (host)

Host specifics the portable files leave out. Read with
`references/agents.md` when starting agents on this host.

- Invocation: installed as a plugin the skill is
  `/tientien-mode:tientien-mode`; copied into a project it is
  `/tientien-mode`. Hooks come from the plugin's `hooks/hooks.json`.
- A skill made here goes to `.claude/skills/<name>/SKILL.md`; for all projects of the user
  to `~/.claude/skills/`.
- Resolver key: `sh scripts/tt_resolve.sh --host claude-code --root <repo root>`.
- Permission prompts: the router's `allowed-tools` lets `tt_resolve.sh`
  and `tt_check.sh`, by full path, run without one; no other script. The
  host matches the command text: copy the script path as the router shows
  it, with forward slashes, quoted or plain. The "Base directory" line the
  host prints has backslashes on Windows, which no rule matches. The grant ends with the
  user's next message, so a later check may prompt again
  (code.claude.com/docs/en/skills, read 2026-12-28; measured on 2.1.355).
- Subagents: the Agent tool. A parallel writer gets
  `isolation: "worktree"`. When that is refused (on Windows git can resolve
  the worktree to another drive-letter case, `d:` vs `D:`), create the
  worktree with `git worktree add <dir> -b <branch>` and give the agent its
  absolute path in the kickoff.
- Background work: a Bash call with `run_in_background: true`; the harness
  notifies when it exits, so never poll it.
- Role files: `scripts/gen_roles.sh` writes `.claude/agents/tt-<role>.md`
  with the model from the profile's `roles`, and the `Skill` tool, without which
  a subagent cannot start the skill its card names.
- Built-ins: the catalog's `claude-code` host brick (`source: host`)
  holds the built-in `code-review`, `security-review` and `Explore` as
  candidates; they serve only when the profile lists it in `bricks`.
  `web-fetch` reads web pages (not a phase).
- Hooks: installed as a plugin, the plugin's `hooks/hooks.json` runs this
  skill's hook script `hooks/scripts/tt_hook.sh` with `sh` through
  `${CLAUDE_PLUGIN_ROOT}`; all but the HALT guard (below) stay silent in
  projects without `.tientien/`
  and needs no Python (on Windows, Git Bash provides `sh`). The profile's
  `hooks:` block turns one of the others off; the host's `disableAllHooks` turns
  off every hook. A new hook starts in `.claude/settings.json` (SPEC R53). Copied into a project, the project's
  `.claude/settings.json` runs them through `$CLAUDE_PROJECT_DIR`, and
  `scripts/tt_check.sh` checks that those paths exist.
- Lead mark: `--host claude-code`; the session-state line `- lead:` gives this session's
  id and says when another session leads.
- HALT guard: `tt_hook.sh halt-guard` as a `PreToolUse` hook with
  matcher `Bash|PowerShell` in the plugin's `hooks/hooks.json` (since
  2026-12-22, the user's yes under R53), so it runs in every folder; this plugin's own repo also keeps the entry in its
  `.claude/settings.json`, for a host running an older plugin. It
  answers `ask` before push, a tag, a merge or another move of the default
  branch, what `gh`, `glab` and `tea` change for others, and package or image
  publishing, so the host prompts the
  user; under `claude -p` (no one to prompt) the call is blocked and the
  agent gets the reason (seen 2026-12-19, 2.1.351). Without hooks, the
  nearest fallback is `permissions.ask` rules such as
  `"Bash(git push *)"`, `"Bash(gh pr create *)"`, `"Bash(gh pr merge *)"`,
  `"Bash(git tag *)"`; they miss `git -C <dir> push` and the default-branch
  merge rule. The question is meant to reach the user in auto mode too (host docs,
  read 2026-12-28; not tried here). A session without the plugin, such as a cloud one,
  has no guard, only the text of the `AGENTS.md` block. The guard reads shell
  commands: a connected tool (MCP) that merges or comments is not seen.
  Only the person's own, untracked
  `.tientien/profile.local.yaml` switches it off (SPEC R26). Two things it
  cannot see: a personal file that came in an archive, not through git, and
  a repo whose `.claude/settings.json` switches hooks off, which is the
  host's trust question to the user.
- Headless (`claude -p`): the plugin's files sit outside the project and
  no one can approve a read, so pass `--add-dir <skill folder>`; without
  it the router cannot read its own playbooks and stops (seen in the
  v0.2 acceptance run).
- A session for a trial (`../evaluate-skill/SKILL.md` beside the router): `claude -p --strict-mcp-config --setting-sources project --no-session-persistence
  --max-budget-usd <n>`, started in the copy. Without the first option it loads the person's claude.ai connectors, mail included (seen 2027-01-01; that one
  session cost USD 1.38 in place of 0.05). `claude plugin eval` runs a whole plugin with and without, when it has cases of its own.
- Installed plugins (`playbooks/plugins.md`): `claude plugin list --json`
  (checked on 2.1.340): each entry's `id` is `<name>@<marketplace>`; use
  the entries with `enabled: true` (a `local` scope one only for its
  `projectPath`); `mcpServers` shows what it adds. Its skills, agents and
  commands are the `SKILL.md`, `agents/*.md` and `commands/*.md` under
  `installPath`; read their front matter only. Plugins loaded for one
  session (`--plugin-dir`) are not in that list; take them from the
  session's own skill list (the `<plugin>:<skill>` names) and say so.
- Past sessions (transcripts), for `playbooks/harness-improvement.md` and the skills that read them:
  `~/.claude/projects/<project>/*.jsonl`, this project's folder only. The
  host deletes them after 30 days unless the user set `cleanupPeriodDays`
  (its hooks page, read 2026-12-28).
  Counting rules for step 1's metrics: one `tool_use` block can appear on
  several lines, so count calls by their `id`; usage once per message id
  and `requestId`; a failure is a `tool_result` with `is_error: true`, a
  hook denial one whose text says `hook error` or `denied by`; a call a
  hook denies and then passes on the retry is that hook's design, not a
  loop, so count it apart from a repeated failure.
- Optional input for that step: the user may run `/insights`, where their
  Claude Code version has it (not verified by this adapter), and paste
  its friction part. Its suggestions are drafts that go through triage
  like any other evidence, never rules: generated rules can encode a bad
  habit.
