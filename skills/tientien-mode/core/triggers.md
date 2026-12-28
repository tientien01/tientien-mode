# Grow-as-you-go triggers (SPEC R17, P9)

Read at the end of a reply that did work in the repo. When a trigger
below fired in this task, suggest its artifact in one line at the end of
the reply: at most 3 suggestions, the strongest first. Suggest only;
create nothing until the user says yes.

| Trigger (seen in this task) | Suggest |
|---|---|
| Solo, high risk (security or secrets, data loss, numbers that get reported, authority-governed behaviour) | A second-model review the user starts, in one line (`references/agents.md`, Second model) |
| Solo, medium risk (new logic, several files, untested code) and no read-only review candidate resolved | Not a suggestion: the report says `no independent review (solo)` |
| A choice that will hold for months (stack, data model, API shape) | A decision record in the profile's `decisions` folder |
| Work that will not finish in this session | A plan file in the profile's `plans` folder |
| The project `SPEC.md` past one screen of detail | Moving detail into a spec folder (SPEC R52) |
| The same mistake a second time in this task (yours, or one the user corrected twice) | A fix for its cause: a check that catches it, else one line for the project's own `AGENTS.md`. Show the check or the line in the reply; write it only after the yes. No log is needed |
| The same multi-step procedure a second time | A script, or a project route in the profile's `routes` |
| A number the user cares about (speed, accuracy, cost) | A measured baseline (`cap:improve-metric`) |
| A second person committing to the repo | `playbooks/join.md` for them; no mode change |
| One concept named two ways (in the spec, plan, code or the user's words) | A `GLOSSARY.md` line for it (SPEC R55) |
| A phase ran on its fallback while a catalog candidate for it was dropped only because its brick is not installed or not in the profile's `bricks` | That candidate, by name, with the `install` line when the catalog has one (SPEC P18; never installed by the agent) |

Declines: before suggesting, read `declined.md` in `.tientien/state/`. A
suggestion already declined there for the same trigger and subject is
not repeated. When the user says no to a suggestion, append one line
there (create the file on the first decline):
`- YYYY-MM-DD | <trigger> | <subject> | <suggestion>`. A user can delete
a line to allow the suggestion again.
