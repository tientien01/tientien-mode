# Adapter: Codex (host)

Host specifics when the user works in Codex itself. Codex reached from
another host as a second model is `adapters/second-model/openai.md`.
Sources: OpenAI's Codex skills docs (read 2026-12-16); items marked
"unverified" have not been tried in a Codex session.

- Install, one of two, never both (Codex would list every skill twice): the
  plugin (`codex plugin marketplace add tientien01/tientien-mode`, then `codex
  plugin add tientien-mode@tientien-mode`), which brings the hooks; or
  `sh install.sh codex` from the tientien-mode repository, which copies the
  skill to the repo's `.agents/skills/` and brings none.
- Invocation: `$tientien-mode <task>`, or picked from `/skills`. The text after
  the name reaches the skill (seen 2026-12-30, 0.171.0).
- Resolver key: `sh scripts/tt_resolve.sh --host codex --root <repo root>`; two catalog
  candidates list this host so far (`clarify`, `improve-metric`); the other phases
  resolve to their fallback.
- Implicit invocation: the skill ships `agents/openai.yaml` with `policy:
  allow_implicit_invocation: false`. Codex then leaves it out of the list it gives the
  model (seen with `codex debug prompt-input`, 0.171.0) and starts it only when named
  (seen in two sessions). That setting does not hide a skill from the user's `$` menu,
  and Codex takes every file named `SKILL.md` for a skill, so the fallbacks are named
  `FALLBACK.md` and stay out of the menu (seen with `skills/list` of `codex
  app-server`). The router reads them itself. Beside it the plugin offers
  `work-report`, `make-skill`, `explain`, `rephrase`, `research-decision`, `review-work`, `fact-check` and `help`, which the model
  may start: they pass no gate. The other five carry the same `agents/openai.yaml` as the router.
- The list Codex gives the model has a size limit. With a pack of some 300 skills it
  left 43 out, and a skill left out was not started although the resolver named it
  (one run). Named by the user as `$<plugin>:<skill>` it is loaded all the same.
- Skill folders Codex reads (for plugin discovery, SPEC R31): every
  `.agents/skills/` from the working folder up to the repository root,
  the user's `$HOME/.agents/skills/`, the admin `/etc/codex/skills/`, and
  skills bundled with Codex. Plugins add skills too; the docs give no
  command that lists them, so list the folders above and say so
  (`playbooks/plugins.md`).
- A skill made here goes to `.agents/skills/<name>/SKILL.md`; for all projects of the user
  to `$HOME/.agents/skills/`.
- A session for a trial (`evaluate-skill`): `codex exec` in the copy; whether it leaves the person's connected services
  out has not been tried here, so look at `~/.codex/config.toml` first and ask.
- Past sessions: `~/.codex/sessions/<year>/<month>/<day>/*.jsonl`, all projects together. The first line of a
  file is its header; its `cwd` names the project (seen 2027-01-01). Read that one field of each, and open only
  the files whose `cwd` is this project.
- Subagents: role files come from `scripts/gen_roles.sh` as
  `.codex/agents/tt-<role>.toml`. A Codex agent file cannot set a sandbox;
  a writer role works in its own worktree (`git worktree add <dir> -b
  <branch>`) and ends with `scripts/tt_guard.sh` like on every host.
- Hooks: the plugin's `.codex-plugin/hooks.json` runs `tt_hook.sh` for the
  session state and the HALT guard; no context budget, since Codex says its
  transcript format may change. Codex skips them until the user opens `/hooks`
  and trusts them, and again after each update. "Hook failed: plugin contents
  changed; hook approval required" means such a hook did not run: a push is not
  stopped until `/hooks` is approved again. On Windows Codex starts hooks from
  PowerShell, so that line goes through the `sh` of Git.
- No line that starts with `tientien-mode state at session start`: take it that no
  hook runs and say in the first reply "no guard here", with `/hooks` as the way to
  turn it on. Two cases show no line while the guard may run: a folder without
  `.tientien/`, and `hooks.session_state: off`; say "guard not confirmed" there. In a
  project read the state
  yourself: mode, active plans and the first missing Spec, Plan or Tasks
  section of each, from the profile's `plans` folder and `.tientien/state/`.
- Lead mark: `--host codex`; the id is in the session-state line `- lead:`. Without the
  hook make one up (`codex-<date and time>`): `tt_lead.sh take` refuses by itself when
  another session leads. In a linked worktree the mark lies outside the sandbox: ask to
  run that command.
- HALT guard: Codex cannot ask from a hook (`ask` is reported as an error and the
  command runs), so the guard refuses with the reason and the command (seen in one
  live session, with the hook passed on the command line). Give the
  user that command for their own terminal. It is a guardrail, not a wall: it
  reads shell commands, not connected tools, and Codex goes on when a hook
  fails (its hooks page, read 2026-12-30).
- Claude as a second opinion: `sh scripts/tt_run.sh reviewer <card> --on claude
  --base <commit>`, run
  outside the sandbox with the user's approval (`adapters/second-model/anthropic.md`).
  On Windows its PowerShell wrapper turns every exit code but 0 into 1: go by the line
  `tt_run.sh` prints. Codex alone is enough: without Claude the reviewer is a fresh Codex subagent.
- Skills on a task card: name it as `$<plugin>:<skill>` with its path (not tried
  yet). An override in the profile alone was not enough: one run resolved `verify` to a skill and never
  opened it (2026-12-30).
- Disable without deleting: `[[skills.config]]` with `enabled = false` in
  the user's `.codex/config.toml` (the user's file; never edited by the
  agent).
