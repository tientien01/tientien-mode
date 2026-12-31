---
name: help
description: Shows a person where the project stands, what is not set up or broken, the three most useful next steps, and which skill or command serves a need they describe in their own words. Use when they come back to a project, are new to it, are lost, or ask what they can do here or which skill fits. Not for explaining one plan or change (explain does that).
---

# Help

The person does not remember, or never knew. Afterwards they know where things are and what to type
next. Read only: change no file.
One screen: what does not help them start goes out, or into one last line.

## 1. Look, do not remember

Read these as they are now; say which one is missing and go on:

- `.tientien/profile.yaml`: the check command (`done`). See that each file it names exists, and run
  `sh <skill>/scripts/tt_check.sh --root .` (`<skill>` is the tientien-mode folder beside this one). No
  profile: that is the first thing not set up.
- the active plans: Outcome, Progress, `Needs your input`, `Discoveries`;
- git: the branch, changes not committed, commits not pushed, the last commits. Compare the changes with the
  steps of the plan: a change that belongs to no step is worth a line;
- reports not accepted yet; a goal in `README.md` when there is no plan.

## 2. Tell it, in this order

0. **Start here**: the one thing to do first, in a sentence that they can answer or type at once.
1. **Where it stands**: what this project is for, what works, how far the open plan is (`2 of 5 steps`), in
   plain words, at most five lines.
2. **Not in order**: a check that cannot run, setup that is missing, work that is not committed. Each with
   what it means for them; for work not committed the file and the branch. Settings of the kit that block
   nothing: one line together, last. Nothing: say so.
3. **What waits for you**: each open question with its recommended answer, worded so that "ok" answers it.
4. **Next, three at most**, the most useful first: what, why now (the plan step, question or file it
   comes from), and **the exact text to type**, short. Plan steps by what they do, not by their number. The ranking rules are in `playbooks/next.md` of
   tientien-mode.

## 3. A need in their own words

Look through three places, by what a skill does and not by name: the skills this session lists; the front matter of
each `SKILL.md` beside this folder (some are started by the person alone, so the session does not list them); the
routing table in the `SKILL.md` of tientien-mode. Answer in one line: the need, what serves it, the text to type.

- Something done by hand again and again: `make-skill`.
- Resuming or starting work: tientien-mode with the task as text.
- Name only what you saw in one of the three. From another installed pack: name the pack.
- **Nothing serves it: say "nothing here does that"**, then what they could do instead, such as plainly
  asking for it.

Write the command as this host takes it (`adapters/hosts/` of tientien-mode, Invocation).

## Done check

Each statement about the project comes from a file or command read just now; each next step has text to
type; every need got an answer, "nothing here does that" included; no file changed.
