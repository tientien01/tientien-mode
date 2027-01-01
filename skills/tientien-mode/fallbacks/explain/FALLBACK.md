---
name: explain
description: Help the human own the code. Use when the user asks how or why something works or says a reply is unclear, after a plan, and before a large or authority-touching change ships.
---

# Explain (SPEC R21)

Read `../explain/SKILL.md` (from this skill's folder) and follow it; heavy reading goes to a
subagent. Not there (an old copy): say in plain words what it is, follow one real example,
give the reason and what was rejected, what can go wrong, and what the person must do.

Answer in the chat; write a file only when the user asks. Finished medium or large code work gets
its report too (`fallbacks/finish/FALLBACK.md`, step 3).

## Done check

The reply says what the person must do or decide, "nothing" included; every claim about the code has
its `file:line`; what was not read is named.
