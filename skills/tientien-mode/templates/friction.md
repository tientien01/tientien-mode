# Friction log

Raw evidence for tientien-mode self-improvement (`playbooks/harness-improvement.md`).
Append one line per signal; never edit past lines. The signal field is one
kind from this list (session start counts unreviewed lines per kind):
`user corrected the agent` (a correction, a revert, an auto decision
overridden), `check failed` (a check or gate), `wrong approach`,
`tool failed`, `hook denied`, `output too large`, `over budget` (turns,
tokens, time, or a bounded loop at its limit), `no route fit`,
`ask gate missed` (a question that should have passed the ask gate).
Anything else counts as `other`. (A declined suggestion goes to
`declined.md` beside this file: `core/triggers.md`.) An inbox review appends
`- YYYY-MM-DD | reviewed | lines above | inbox`; lines after the last one are
unreviewed. A failing done command is appended by the project's friction
hook. This file is private: git ignores it, and it is written only while
`.tientien/profile.local.yaml` says `hooks: {friction: on}`.

Format: `- YYYY-MM-DD | signal | evidence (file, commit, quote) | suspected rule`
— the rule as a SPEC ID (`R8`, `P14`) or a file path (`core/autonomy.md`),
`-` when unknown: the session start lists each one named twice.
