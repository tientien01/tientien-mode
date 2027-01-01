---
name: explain
description: Explains a plan, a change, a piece of code, an idea or an earlier reply to a person who did not follow the work and may not know the field, with one real example and the reason behind it. Use when the user asks what something means, how it works or why it is so, says that a reply or plan is unclear, or gets a plan or a finished piece of work and wants to understand it. Not for whether to accept it (challenge-plan, review-work), and not for writing documentation or the report of finished work.
---

# Explain

The reader is a person who was not there and may not know this field. Afterwards they can say
what it is, why it is so, and what they have to do. Read only: change no file.

## 1. What is being explained

Name it in one line: a plan, a change, a piece of code, an idea, or an earlier reply. Not clear
which: take the likeliest, say so, and go on.

## 2. Read the source

- How it works: from the code as it is now, not from its documents or from memory.
- Why it is so: from commits, decision records and plans. Code does not tell why. Nothing says it:
  write that the reason is not recorded, and mark your own idea as a guess.
- What state it is in: done, open, waiting for whom. A question answered since is not open.

## 3. Explain, in this order

1. **What it is**, in one plain sentence, and what it means for the reader.
2. **One real example** from start to end: who does what, what happens, what comes out. Take it from
   this project, with its real names and numbers. Things that happen in order may be a small drawing.
3. **Why this way**, and what was rejected.
4. **What can go wrong**, what it does not cover, and how to undo it.
5. **What the reader must do or decide.** Nothing: say so. A choice: what each option gives, what it
   costs, and your pick.

A plan also needs: what they get and what changes for them, the steps and why in this order, the
cost, and each point where they can say no.
A change also needs: the two or three places worth reading, each as `file:line` with the reason.

## 4. Words

- One thought in a sentence. One thing keeps one name.
- A special term is explained where it first stands, by what it does here, or left out. That holds
  for words of daily work with agents and git too. An ID comes after the thing it names.
- Leave out what changes nothing for the reader; keep every reason. One screen is enough for most
  things. More is there when they ask.
- Write in `language.chat` of the project's tientien-mode profile (in `.tientien/`:
  `profile.local.yaml` wins over `profile.yaml`), else in the language the person writes in.

## When they did not understand

Ask which part, or take that part again with another example or a comparison from daily life. A
shorter version of the same words does not help. No quiz, unless they ask for one: then two
questions of the kind "what happens if X changes?".

## When they want to learn it

Only when they ask to. After the explanation: the principle behind it, in a sentence that also holds outside this
project (the formula too, each letter explained); one thing they can try now that shows it, with what they
will see; then two questions, and wait for the answers.

## Done check

Read the answer once as the reader. It says what they must do, or that there is nothing; each claim
about the code has its `file:line`, and each claim about a reason its commit, decision or plan, or the
words "not recorded"; each special term is explained once; what you did not read is named.
