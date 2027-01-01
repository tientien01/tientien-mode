# Hosts, data and lifecycle

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.11 Hosts, data and lifecycle

- R34. **One adapter per host**: `adapters/hosts/{claude-code,codex,
  cursor,gemini}.md`, and second models apart in
  `adapters/second-model/<provider>.md`. The router reads the current
  host's adapter only. "codex" stops meaning three things: the Claude Code
  review plugin, the role runtime and the host get separate names. Skill
  copies for Codex, Cursor and Gemini install to `.agents/skills/` by
  default; the Codex copy turns off implicit invocation for the router and
  for every fallback. Bricks are identified by skill name or
  manifest, never by a folder prefix.
- R35. **Data consent lives in the profile**: `data_consent` lists the
  providers the user allows to receive diffs; default empty. A second
  model runs only for a provider listed there. No portable file states a
  consent. A role sent to a second provider reads a copy that holds no file
  git ignores and no `.env*` file. This keeps such files out of the copy; it
  is no wall against an absolute path.
- R37. **Profile, uninstall and upgrade**: only `done` and `authority` are
  required, and `done` may be empty; every other key has a documented
  default. An unknown key or value is a warning with the closest known
  word, never applied. A personal file, `.tientien/profile.local.yaml`,
  never committed, may set the chat language, context limits,
  the halt guard and the friction log; it wins over the profile for these and for nothing
  else. The profile may carry a schema version (none means
  1); `tt_check.sh` reports an old schema and proposes the migration; an
  uninstall path removes the marker blocks and `.tientien/` after a dry
  run and the user's yes.
- R38. **Teammate joins (S13)**: a profile exists but no personal mode
  file → a short intro (profile summary, active plans, how to run and
  check), no onboarding rerun.
- R39. **Undo an auto decision (S14)**: the agent finds the decision line
  and its commits (R7), shows what reverting would change, and reverts on
  the feature branch after the user's yes; the decision is marked
  overridden, and logged as friction when the log is on (R24).
- R57. **Models are proposed, then followed.** `choose-model` proposes model
  and thinking level per role, with source and date. After one yes the
  profile's `roles` hold them and agents follow without asking for each
  task. An old date gets a note. Nothing changes by itself.
