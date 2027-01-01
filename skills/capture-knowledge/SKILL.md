---
name: capture-knowledge
description: Keeps what a piece of work taught, by topic and in words the person can learn from, in docs/knowledge, so that it is found again next time - usually none to three things. Use when a plan is finished and something learned still holds, or someone asks "what did we learn?", "keep this for later", "write down what is worth remembering". Not for telling what was done in one piece of work (work-report), and not for rules an agent has to obey.
---

# Capture knowledge

Two readers: the person, who wants to understand something they can use again, and whoever does the next task in this project.

## 1. Gather

The plan's `Discoveries` and `Decisions`, the commits, this conversation. Then **read every page of `docs/knowledge/`** whose topic comes up: what stands there already?

## 2. Choose few

It is kept when all three hold: it was not obvious, it has evidence, and it will matter again outside this task. Usually none to three. **"Nothing new" is a good answer.** Not
kept, each with a word in the reply:

| What | Where it belongs |
|---|---|
| what an agent must do or never do | a check or test, else one line in `AGENTS.md`: show it, write it after a yes of its own |
| how the person likes to work | not here |
| what the official manual says on its first page | nowhere |
| names, numbers, times, renames of this one task | nowhere |
| anything about a person, a customer's data, a secret | **nowhere; do not repeat it in the reply either** |

## 3. Write it for someone who learns it

One short part per thing, in the person's language (`language.chat` of the tientien-mode profile, else the language of the pages that exist):

- **The idea** as the heading or first sentence, so that it can be understood without this project.
- **Why it is so**: what happens underneath. Special terms explained where they first stand.
- **The case it came from**: what was seen, the day, the number.
- **Where it does not hold**, or what it costs.
- **Try it**: two or three lines that show it on their own machine. Run them now, in a temporary folder, and keep only what worked; not run: say so.

What only the work's notes say is marked so ("seen here once, 2026-12-16"). A claim about the world beyond this project goes to its source first
(`../fact-check/SKILL.md`), with the link.

## 4. By topic, not by day

`docs/knowledge/<topic>.md`, a topic someone would look for ("sqlite", "sending mail"), not the name of the task. A page on it exists: add to it. **What it says and the work has shown to be wrong is
corrected in its place**, with the day and why it changed; the old advice does not stay beside the new one. Never a second page for the same thing. Two screens: split by topic.

## 5. Show, then save

Show the new parts and every sentence that changes, old and new, then wait for the yes. It was given with the request: save, and show the same. In git it is an ordinary commit by the project's rules.

The reply, short: what was kept and in which file; what was corrected; what was left out and why, in a line; where a rule for agents should go, as a question.

## Done check

Each thing kept has its reason, its case, its limit and a way to try it; no page says two things that contradict each other, and nothing stands twice; nothing
private or secret is in a page or the reply; nothing was written before the yes.
