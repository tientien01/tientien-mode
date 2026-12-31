---
name: verify
description: Show each acceptance scenario passing, by an automated test or by running the real app; proxies are not evidence. Use after implement, before review and finish.
---

# Verify (SPEC R46)

Input: the spec's acceptance scenarios (small work: the task's
acceptance) and the implemented change.

1. List every scenario (Given / When / Then) and every SC item that can
   be checked now.
2. For each, show it passing in one of three ways:
   - an automated test that encodes it: name the test, run it, paste the
     result line;
   - running the real app (CLI, server, UI) through the scenario: the
     command or steps and the observed output. The project has a skill `verify`
     (made by `make-verifier`): run that first;
   - what neither can show (looks, a text, an answer of a model): the judge that
     `references/judging.md` names, with what it said.
3. Not evidence: it compiles, a file changed, a test that does not touch
   the scenario's behavior, the agent's own statement. These never count.
4. A scenario that cannot be run here (no device, no credentials, an
   external service): report it as `not verified: <scenario> — <why>`,
   never as passed.
5. A scenario that fails goes back to implement (its fix loop), then is
   verified again.
6. Write the list into the plan's Validation, each item labelled
   `measured` or the gap stated.

## Done check

Every scenario is `passed (measured)` with its test or run, or
`not verified` with the reason; none rests on a proxy. The final report's
"Done evidence" lists them.
