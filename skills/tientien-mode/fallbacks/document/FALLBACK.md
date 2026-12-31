---
name: document
description: Write or update docs, guides and diagrams that match the code - every command run, every name and path checked, diagram edges traced to real calls. Use for "document this module", onboarding guides, architecture diagrams.
---

# Document (W6, SPEC R47)

1. Reader and purpose: who reads it (a newcomer, a user, an operator)
   and what they must be able to do after; that sets length and terms. A README
   and the text of a pull request have a reader too: name them.
2. Read the code first (`cap:explore` or a Scout for many files); every
   claim comes from a location, a command run or a commit.
3. Write in the profile's `language.files`; one doc per purpose; link,
   do not copy, what another doc already holds.
4. Check against the code:
   - every command in the doc is run here, and its output matches;
   - every file, function, flag and config name exists (search for it);
   - every diagram edge is a real call or data flow (`file:line`), not a
     guess.
5. Authority files (the profile's `authority`, `AGENTS.md`, `SPEC.md`):
   changes to them are Gate 1 and shown before writing.
6. A read-only reviewer reads it as the target reader would, when the doc
   is long or for newcomers.

## Done check

Every command in the doc ran; every name and path exists; every diagram
edge traced; the reader and purpose are stated.
