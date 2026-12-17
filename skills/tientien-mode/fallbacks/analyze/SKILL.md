---
name: analyze
description: Read-only consistency check across spec, plan and tasks before implementing - duplication, ambiguity, gaps, principle conflicts, coverage both ways. Required for large work, optional for medium; fixes only after the user's yes.
---

# Analyze (SPEC R44)

Read-only: change no file until the user says yes. Required before
implement for large work, optional for medium.

1. Read the spec, the plan, the tasks, the project `SPEC.md`
   Principles, any other principles file the profile's `authority` lists
   (a pack's constitution), and `GLOSSARY.md` at the repo root if it
   exists. Nothing else.
2. Look for, each finding with its location (file and section or ID):
   - duplication: two requirements or tasks saying the same thing;
   - ambiguity: vague words with no measure ("fast", "secure", "easy"),
     open `[NEEDS CLARIFICATION]` markers;
   - underspecification: a story with no scenario, a requirement with no
     measurable outcome, a task with no file;
   - principle conflict with `SPEC.md`, or between `SPEC.md` Principles
     and another principles file in `authority`: always critical;
   - terminology (SPEC R55): a second name for a `GLOSSARY.md` term, or a
     term used against its definition: high; a concept named two ways
     with no glossary line: medium, with the line to add;
   - coverage: a requirement or story with no task, a task with no
     requirement or story;
   - inconsistency: names, entities or order that differ between files.
3. Severity: critical (principle conflict, a P1 story without coverage),
   high, medium, low.
4. Report a table: ID, category, severity, location, finding, proposed
   fix; then the coverage numbers (requirements with a task / all).
5. Wait for the user's yes on which fixes to apply. A critical finding
   blocks implement until fixed or explicitly accepted by the user.
6. Optional for large or authority-touching work: a requirements
   checklist (is each requirement complete, clear, consistent, testable).

## Done check

Every file was read; each finding has a location and severity; coverage
counted; no file changed before the yes; no open critical finding.
