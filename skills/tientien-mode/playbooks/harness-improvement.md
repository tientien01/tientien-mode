# Harness improvement

Runs only when the user asks to improve the harness. Always Gate 1.

1. Triage: mine this session's and recent transcripts (where the host
   keeps them, for how long, and how to count: its adapter in
   `adapters/hosts/`), plus `.tientien/state/friction.md` when the log is on
   (`core/principles.md`), into Accepted / Rejected / Backlog. Say how far
   back the transcripts go: an older mistake is not seen. Count per session: tool calls, turns with more than one call,
   failed calls by tool, hook denials, results over 16 KB, re-reads of an
   unchanged file, repeated identical failures, done-command failures.
   Group the findings by kind (the list in
   `templates/friction.md`), largest group first. A `check failed` that
   the next run of the same command turns green is the red step of
   test-first work, not a lesson. Keep a lesson only if it recurred in at
   least two sessions and will still hold in six months. No transcript
   evidence → stop and ask for the failing example.
2. For each accepted lesson, follow `cap:harness-lesson`; without it,
   write one proposal (SPEC R27) with every field:
   - Baseline: transcript quotes and any friction lines, dated;
   - Earliest gap, one of Context, Capability, Domain owner, Authority,
     Proof, Environment;
   - `If <change> at <owner>, then <observable effect>, because
     <mechanism>`;
   - Removal condition: when the change should be taken out;
   - Status: `pending fresh rerun` until a rerun in a fresh session, then
     `keep`, `revise` or `remove` with the rerun's evidence.
   One intervention per change.
3. Fix at the highest level that works: structure or types → a test or lint
   rule → a hook (`cap:hook-authoring`, only with the user's OK) → prose in
   `AGENTS.md` or this file, last and only for judgment calls.
   A new hook goes into this project's host config first (the host adapter
   names the file), never into the tientien-mode plugin: it touches only
   this project, survives plugin updates, and one deleted entry removes it.
   Propose moving it into the plugin only when it has caught the mistake
   it targets in real use and the same mistake is seen in two or more
   projects, or when the user asks; that move follows this playbook again.
4. Proof (SPEC R28): a lesson encoded as a check ships with a positive
   proof (a correct case passes) and a negative proof (the past mistake
   fails), and the failure message names the rule and its source (for
   example `SPEC R8: commit on the default branch (seen 2026-12-10)`).
   Then run the done command and the hook tests: red → revert the change's
   commit and report it as `remove`. Green → report `pending fresh
   rerun`, then measure: k ≥ 3 fresh runs on the old harness (the commit
   before the change) and k ≥ 3 on the new, same scenario and model, as
   counts ("3 of 3 vs 0 of 3") with tokens and turns as mean and spread.
   Mark `keep` only from those runs; fewer runs, it stays `pending fresh
   rerun`. Never claim the harness improved without them.
