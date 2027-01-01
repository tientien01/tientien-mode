---
name: debug
description: Investigate to a proven cause - reproduce, isolate (logs, bisect, profile), prove the cause by experiment, then hand the fix to implement. Use for bugs, incidents, flaky tests, "which commit broke X", bottlenecks.
---

# Debug (W4, SPEC R47)

1. Reproduce: the smallest command, input or test that shows the problem,
   run here, with its output. A flaky failure: run it N times and give the
   failure rate. Cannot reproduce → say so with what was tried; do not fix
   a guess.
2. Production or a shared environment: reading what the user pastes is
   fine; any access or command there is HALT (`core/autonomy.md`).
3. Isolate, cheapest first: read the error and the code path
   (`file:line`); add logging or assertions; narrow the input; for "which
   commit broke X", `git bisect` with the reproduction as the check; for
   slowness, profile before guessing.
4. Prove the cause with an experiment: change only the suspected cause
   and show the symptom appear and disappear (before / after), or the
   bisect result naming the commit.
5. After two failed fixes that share an assumption:
   `fallbacks/root-cause/FALLBACK.md`.
6. Hand off to W1: the reproduction becomes a failing regression test,
   then `cap:implement` (change) fixes it.
   A fault found after the work was called done: also name the check that
   should have caught it (a scenario, a test, the review) and why it did not.
   It did harm, or several steps let it through: offer `../postmortem/SKILL.md`.

## Done check

A reproduction that ran here, and an experiment that shows the cause
(before / after, or the bisect commit). A likely cause, or a fix that
hides the symptom, is not done. A fault that got through names the check it got through.
