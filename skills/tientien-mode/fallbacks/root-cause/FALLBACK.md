---
name: root-cause
description: Attack the premise. Use after two failed fixes that share an assumption, or when a bug "cannot happen". Finds the false assumption before a third fix.
---

# Root cause

1. Stop fixing. List the fixes tried and the one assumption they share
   (e.g. "the input is UTF-8", "this function runs once").
2. Write the assumption down as a falsifiable claim.
3. Test the claim directly, smallest probe first: print or assert the value,
   a one-line script, a failing test. Do not touch the fix yet.
4. Claim false → that is the root cause; fix it once in the shared code and
   add a regression test. Claim true → pick the next shared assumption.
5. Still stuck after two assumptions → get a second opinion from a
   read-only subagent in a fresh context, diagnosis only. A second model
   (`cap:rescue`) only when the user starts it or says yes when asked; then
   report both positions. Not available: the subagent's answer is enough.

Report: assumption, probe, result (measured), fix, and what stays unverified.

## Done check

The shared assumption was written down and tested by a probe; the report
names the probe's result (measured) and what stays unverified.
