# Grow-as-you-go triggers (SPEC R17, P9)

Read at the end of a reply that did work in the repo. When a trigger
below fired in this task, suggest its artifact in one line at the end of
the reply: at most 3 suggestions, the strongest first. Suggest only;
create nothing until the user says yes.

| Trigger (seen in this task) | Suggest |
|---|---|
| Solo, high risk (security or secrets, data loss, numbers that get reported, authority-governed behaviour) | A second-model review the user starts, in one line (`references/agents.md`, Second model) |
| Solo, medium risk (new logic, several files, untested code) and no read-only review candidate resolved | Not a suggestion: the report says `no independent review (solo)` |
| A choice that is costly to undo, that a later reader would ask about, and that had a real alternative (all three, SPEC R56) | A decision record in the profile's `decisions` folder |
| Work that will not finish in this session | A plan file in the profile's `plans` folder |
| The project `SPEC.md` past one screen of detail | Moving detail into a spec folder (SPEC R52) |
| The same mistake a second time in this task (yours, or one the user corrected twice) | A fix for its cause: a check that catches it, else one line for the project's own `AGENTS.md`. Show the check or the line in the reply; write it only after the yes. No log is needed |
| The same multi-step procedure a second time | A script when it needs no judgment, else a skill (below) or a project route in the profile's `routes` |
| The same correction a second time about how a kind of work is done, when no check and no single line can hold it (else the row about a mistake); a fix that took several tries and was then proved, and will be needed again | A skill (below) |
| A number the user cares about (speed, accuracy, cost) | A measured baseline (`cap:improve-metric`) |
| A second person committing to the repo | `playbooks/join.md` for them; no mode change |
| One concept named two ways (in the spec, plan, code or the user's words) | A `GLOSSARY.md` line for it (SPEC R55) |
| A phase ran on its fallback while a catalog candidate for it was dropped only because its brick is not installed or not in the profile's `bricks` | That candidate, by name, with the `install` line when the catalog has one (SPEC P18; never installed by the agent) |

**A skill.** The same procedure or the same correction seen twice, or a proved fix that
took several tries: one line that says what came back, where it was seen each time, and what
the skill would do ("The Monday report was built by hand on 03-02 and today, six steps
each time. Shall I make a skill of it?"). At most one of the three offers a skill, and none
when a script or skill for it exists. After the yes read `../make-skill/SKILL.md` (from this
skill's folder) and follow it. Not for ordinary work that went well, a wish for one case,
or a passing failure.
Across sessions there is a memory only while the friction log is on (`core/principles.md`). Then
look for what this task did in `.tientien/state/repeats.md` (all lines) and among the
`user corrected the agent` lines of the friction log. Found: the second time. Not found, and the task was a
procedure of three or more steps that will come again with another name or value: append
`- YYYY-MM-DD | <name>: <its steps> (<commit>)` there, and offer nothing.

Declines: before suggesting, read `declined.md` in `.tientien/state/`. A
suggestion already declined there for the same trigger and subject is
not repeated. When the user says no to a suggestion, append one line
there (create the file on the first decline):
`- YYYY-MM-DD | <trigger> | <subject> | <suggestion>`. A user can delete
a line to allow the suggestion again.
