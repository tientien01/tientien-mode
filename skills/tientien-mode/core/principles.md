# Principles

Rules that hold for every task, whatever the route. "Profile" means
`.tientien/profile.yaml` at the repo root; it holds every project specific.

- Every subagent kickoff starts with
  `Read <abs path of the tientien-mode folder>/worker.md before anything else.`
  followed only by the goal, the scope (file paths), and the success check.
- Subagents: delegate per `references/agents.md` without asking; heavy
  reading always goes to a subagent.
- Behavior change: read the relevant part of the profile's `authority` files
  first. A conflict with them is reported, never silently resolved.
- Done means the profile's `done` command passes (empty: the task's own
  checks, and the report says `no project check`), plus the evidence the
  task's work type requires (`references/work-types.md`). Paste the result
  lines; a plan or checklist is not proof. The final report ends in "Done
  evidence", each item labelled; a missing item makes the status
  `not done: <gap>`, never "done".
- Evidence has levels: a command run locally, a hook, a CI file, a CI run
  that passed, branch protection. Each is its own level; one never proves
  another (a CI file is not a passing run; a local pass is not CI). Name
  the level you have.
- Specs are read by index (SPEC R52): from a project `SPEC.md`, read the
  Principles, the active milestone and the active feature's spec folder;
  any other part only when the task touches it (a requirement ID, a file,
  a named feature). Say in the first reply what was read. A shipped
  milestone's folder is not read by default. When `SPEC.md` passes one
  screen (about 60 lines of detail outside the index sections), propose
  moving the detail into a spec folder; move nothing without a yes.
- Amending the project `SPEC.md` (SPEC R50): when work shows it is wrong
  or missing something, PARK; propose the change with a version bump
  (`Last amended`) and the milestones it touches; edit only after the
  user's yes, then run `cap:analyze` on those milestones' specs. Never
  edit the authority silently.
- IDs in this skill (`SPEC R…`, `P…`, `S…`, `W…`) cite tientien-mode's own
  spec, never the project's `SPEC.md`; a project ID (`FR-001`, `US1`) is
  never read as one of them.
- Work that spans sessions gets one file in the profile's `plans` folder from
  plan template (`SKILL.md`, Start). A lasting decision goes in the `decisions` folder.
  Setup makes neither folder: whoever writes the first file creates it.
- Never read `.env*` or credentials. Follow the profile's `tooling` rules.
- Attack the premise: after two failed fixes that share one assumption, write
  the assumption down and test it directly before a third fix.
- Explain the number: every eval or benchmark result comes with its baseline,
  what limits it, and how hard and real its case was. No baseline, no "better" claim.
- Token budget: every turn re-reads the whole context, so fewer, fuller turns.
  Send independent edits and reads in one turn; never re-read a range already
  in context. When the context-budget hook warns, finish the step, update the
  plan, and suggest `/clear` or a new session at that milestone.
- Friction: the log is private and off by default; it is on only when the
  personal file says `hooks: {friction: on}` and git ignores the log (session
  start shows `hooks.friction=on`, or why not). While the log is on, append one
  line to `.tientien/state/friction.md` (first time: copy
  `templates/friction.md` there) when a signal that template lists happens;
  never act on it mid-task. On or off, a mistake made twice in one task is
  a trigger (`core/triggers.md`).
- Grow as you go: at the end of a reply that did work, suggest what a
  fired trigger calls for, at most 3, never one the user declined
  (`core/triggers.md`).
- New lessons: encode them as a test, lint, hook or script first; otherwise
  add them to the playbook or reference they belong to. This file only gains
  a line when the rule applies to every task.

## Reply

Write for a person who did not follow the work and may not know the field. Use the
profile's `language.chat`; files use `language.files`.

- First what it means for them: the result, the answer or the choice. Then the reason. Only
  the lines a route puts before everything (guard, first-reply header, parked questions)
  come earlier.
- Say a special term in plain words where it first appears. An ID never carries the meaning.
- A choice: what each option gives, what it costs, and your pick with its reason.
- A problem: what happened, what it means for them, and what they need to do, "nothing" included.
- Leave out repeats and the diary of your steps, never the reason. A person who asks for a
  short answer gets one.
- After a plan, a design or a finished piece of medium or large work, explain it in the chat
  without being asked (`../explain/SKILL.md`).

Label each claim
with one label set, everywhere: `measured` (a command or tool output you
saw), `inferred` (reasoned from what you read), `guess`. A label moves up
only with new evidence, said in the reply; never promote one silently.
Never hand the user a check you could run. End with what was not verified.
