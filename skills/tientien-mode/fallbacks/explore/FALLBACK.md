---
name: explore
description: Answer how code works, where something is used, what a change would affect, or why it was decided - read-only, every claim cited to a file line, command or commit. Use for "how does X work?", impact analysis, "why is it like this?".
---

# Explore (W2, SPEC R47)

Read-only (P13): a question is not permission to edit.

1. Restate the question and what the answer must cover (a flow, the
   callers, the impact of a change, the reason for a decision).
2. Heavy reading goes to a read-only subagent (the Scout role,
   `roles/scout.md`), kicked off per `worker.md`, asked for a summary with
   `file:line`, never whole files.
3. Trace, do not guess: follow the real calls from entry point to the
   result; for impact, search every caller and test of what would change;
   for "why", the decision records, the plan's Decisions, `git log -S` or
   `git blame` on the lines.
4. Answer: every claim cites `file:line`, a command run, or a commit, and
   is labelled `measured`, `inferred` or `guess`. Say what was not traced.
5. For a human walkthrough of a large diff: `fallbacks/explain/FALLBACK.md`.

## Done check

Every claim has a location, command or commit and a label; the traced
path was walked, not assumed; nothing in the repo changed.
