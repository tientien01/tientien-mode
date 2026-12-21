# Friction log

Raw evidence for tientien-mode self-improvement (`playbooks/harness-improvement.md`).
Append one line per signal; never edit past lines. Signals: the user corrects
or reverts the agent, an auto decision is overridden, a check or gate fails,
a bounded loop hits its limit, a question should have passed the ask gate,
no route fit, a token or time overrun. (A declined suggestion goes to
`declined.md` beside this file: `core/triggers.md`.) An inbox review appends
`- YYYY-MM-DD | reviewed | lines above | inbox`; lines after the last one are
unreviewed. A failing done command is appended by the project's friction
hook when it is on.

Format: `- YYYY-MM-DD | signal | evidence (file, commit, quote) | suspected rule`
— the rule as a SPEC ID (`R8`, `P14`) or a file path (`core/autonomy.md`),
`-` when unknown: the session start lists each one named twice.
