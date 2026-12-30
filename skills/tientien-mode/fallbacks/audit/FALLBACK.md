---
name: audit
description: Read-only audit of code for security, quality, smells, duplication, conventions or vulnerable dependencies - every matching reviewer, each finding checked, a ranked report. Use for "check for vulnerabilities", "find code smells", "is this API safe?".
---

# Audit (W5, SPEC R47)

Read-only: no file changes. Fixes go through W1 after the user picks them.

1. Scope: which paths, which concerns (security, quality, conventions,
   dependencies), and the authority it is judged against (`AGENTS.md`,
   the project's rules, `SPEC.md` Principles). Say what is out of scope.
2. Run every resolving candidate of `cap:audit`, `cap:review` and, for
   security, `cap:security-review`, in parallel; with none, read-only
   reviewer subagents (`roles/reviewer.md`), one per concern, each kicked
   off per `worker.md`. Dependencies: the stack's own audit command when
   one exists (e.g. a lockfile audit), run read-only.
3. Check each finding before it is reported: open the location, confirm
   the code path, and for security trace untrusted input to the sink. A
   finding that does not survive is dropped as a false positive and
   counted.
4. Rank: severity (critical, high, medium, low) × confidence. Each
   finding: location (`file:line`), evidence, severity, a fix direction.
5. Report: the ranked table, false positives dropped, what was not
   covered. Generic best practices without a location are not findings.

## Done check

Each finding has a location, evidence and a severity; false positives
were checked and counted; nothing changed in the repo.
