# The yardstick: what good work in this field has to meet

The user can say whether a result is what they meant. In a field they do not know they cannot say whether it was done
the right way, nor what they forgot to ask for. The yardstick says it for them, from the field's own documents and never
from the agent's memory (SPEC R62).

## When

One of these is enough, in any field (cloud, infrastructure, data, a model, payments, an interface): the work is hard to
undo; it costs money; it holds data that matters; other people use it. **None of them, such as a script on the user's own
machine: No yardstick**, no extra question, no links; only "Shortcuts" below.

## Before the work

1. Ask what someone who does this for a living takes for granted here. Look at: who can get in, what it can cost, what happens
   when it breaks off half way or runs twice, what happens to one bad input, who hears of a failure, how the data comes back,
   how to go back a version, whose private data it holds.
2. Open the official document of what is used for each point (sources: `../../research-decision/SKILL.md`, section 4). No
   network: mark the point `from memory`.
3. Choose **three to seven** points that a project of this size has to meet; small work that meets a sign above: at most three.
   Say what is left out on purpose, and why the size allows it ("one server is enough for 50 testers").
4. Show them as a list of their own, beside the acceptance scenarios in the one message of Gate 1; small work: in the
   reply, with no new gate. The plan keeps the list. Nobody answers, or the yes came ahead of the plan: show it all the same, in the plan
   and in the last reply.

   | What it has to meet, in plain words | Why: what happens otherwise | Official document | How to see that it is met |
   |---|---|---|---|

## Shortcuts

Said when one is taken, and again in the last reply, whatever the size of the work: what was done, what the real way is,
what can happen, and by when it has to be repaired. None: "no shortcuts".

## While it is built

- A machine checks what it can: the scanner, the linter or the dry run of that field when it is there. Installing one is
  offered, not done.
- A way back counts only when it **was tried**, in a copy or a test environment: delete the data and restore the backup, go back a
  version and use it. Not tried: say so. Breaking off half way, a second run and a bad input are tried the same way.
- A live environment stays HALT. The first run on real data is told to the user as a run on a **copy** of it, with the command.

## At the end

Someone who did not build it holds the work against the list (`../../review-work/SKILL.md`). The last reply answers three
questions, in this order:

1. Is it what you meant? The scenarios, shown.
2. Is it done the right way? Each point of the list: met, not met or not checked, with its proof.
3. Is it safe when something breaks? What was broken on purpose, and what happened.

Then the shortcuts, and **what I am not sure of, and who should look**: with money, other people's data or many users, a
person who knows the field. They read this list and the shortcuts, not the whole project.

It makes the work checkable, not certain: a point nobody thought of is missing here too. Say so once.
