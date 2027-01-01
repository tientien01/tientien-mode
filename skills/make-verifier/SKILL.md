---
name: make-verifier
description: Gives a project a repeatable way to use its product as a person would, kept as a skill any later agent can run, and proves on a planted fault that it catches what unit tests miss. Not for judging one finished piece of work (review-work).
disable-model-invocation: true
---

# Make a verifier

Green tests show that the parts work. This shows that a person can use the whole. A verifier nobody has
seen fail proves nothing, so the last step breaks the product on purpose, in a copy.

## 1. Ask the repository

- What does a person touch: a command, a page, an API, a library, an answer of a model?
- How does it start, and what says that it is ready? Take the project's own command.
- What can be driven with what is there already (its test tools, plain commands, HTTP)? A new
  dependency is the person's choice.
- What does it write, and where: files in the home folder, a database, mail, payments? **Find out how to
  point each of these at a temporary place before the first run.** One that cannot be moved: do not
  run that path; say so.

Ask only what the repository cannot answer. A project that does not start: that is the finding; stop.

## 2. Choose what to prove

Up to three paths a person cares about most, each from start to end; one wrong use with what the
person should see; what must still be there after a restart; text with accents where text is taken.
For each: what is done, and the exact result a person sees.

Then list what these paths cannot judge, with the judge that can, as `references/judging.md` of
tientien-mode (beside this folder) says: looks by a picture and a person; the quality of an answer
by written criteria and several votes; stability by several runs.

## 3. Write it

First show the paths, the files you will write and how long a run takes, and wait for the yes; a request that already
allows files to be written is that yes. `AGENTS.md` is always asked about by itself, with the line.

A script in the project's own language or `sh`, and a skill `verify` around it, in the folder for
skills made on this host (`adapters/hosts/` of tientien-mode). A skill `verify` that exists is extended, not
replaced, and only after the person saw the change. Its `SKILL.md` has:

- `description`: the product, and "Use after a change to it, before saying that it works";
- the one command; how long it takes; exit code 0 only when every path passed;
- where the evidence is kept (what was typed, what came back); it is outside git and stays after the cleanup;
- what it does not judge, and who does;
- how to add a path.

Start the product in a process of its own, with its own data folder. Stop only what was started here,
by its process id. Do not call the product's inner functions.

## 4. Prove it, twice

1. Run it as its `SKILL.md` says; the person's own data is untouched. **It fails because the product has
   a real fault: that is its first success. It stays red** (exit code not 0) until the product is repaired. A
   known fault is never let through, and what is expected is never bent to what comes out.
2. **Plant a fault in a copy**: `git clone` the project into a temporary folder, remove its remote
   (`git remote remove origin`), add the files you wrote in this run and no other, never `.env*`, and break one
   thing a person would notice and the unit tests do not. Run it there: it must fail and name the
   path (red already: with the real fault repaired in the copy first). It passes: the verifier is too
   weak; repair it and plant again. Remove the copy.

Product code stays as it was; a real fault is reported, not repaired here.

## 5. Hand it over

A later agent has to find it without being told: the skill `verify`, or where this host refuses to write there,
one line for `AGENTS.md` ("after a change run ..."), written once they say yes to it.

Tell the person, in plain words and one screen: does the product work, and what is broken for them; the one
command; what it tries; which planted fault it caught and what it said then (one sentence, no
block of raw output); what it
cannot judge and who should; one question at most. Commit as the project's rules say, when the yes covered it.

## Done check

A fresh agent finds it and can run it from its `SKILL.md` alone; it failed on a planted fault; it is
green only when nothing known is broken; nothing of the person's was touched; what it cannot judge is named with
its judge.
