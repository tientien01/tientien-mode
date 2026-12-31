---
name: rephrase
description: Turns a vague request into a clear one before any work starts - separate goals, the right terms explained in plain words, what was assumed, and the one question that matters most. Use when the person says they lack the words, asks to have a request or prompt made clearer, or gives a request that could mean two different things. Not for polishing a text, and not for explaining something that exists (explain does that).
---

# Rephrase a request

The person knows what bothers them and may not know the words of the field. Afterwards they have a
request an agent can work from, and they have seen what was added to it. Write no file and start no
work: this skill ends with their answer.

## 1. Read before you word it

Look for what the request touches in the code, the plans and the decisions. Facts are yours to find;
only wishes and choices are asked. What the code shows often names the real trouble better than the
request does: say it with its `file:line`.

## 2. Take it apart

- Two wishes in one sentence are two goals. Give each its own line.
- A word that could mean two things ("queue", "sync", "secure"): name both meanings, the sign that
  tells them apart, which one you take, and why.
- Already clear, with one meaning and a visible end: say so in one line, change nothing, and ask
  whether to start.

## 3. Show it, in this order

One screen. The person reads the first part and could stop there.

1. **Your request, clearer**: a short text they could send as it is, in everyday words and their language, one
   paragraph for each goal. It also covers the unclear case (what happens when nobody knows whether it worked?). Each ends with how to
   see that it is met: a number, a case or a check. A number you made up is marked as a proposal.
2. **Words worth knowing.** At most three terms an expert would use for this: the term, what it means here in
   plain words. They can use it the next time.
3. **What the code shows**, two or three lines, and **what I assumed**: each assumption that matters, and what
   would change if it is wrong. Their own words are not repeated to them.
4. **One question**, the missing fact that would change the result most, with your recommended answer
   and its reason, so that "ok" is enough. More open questions: say how many, and ask the next one after
   the answer. None: say so.

End by asking whether the wording is right. After the yes, offer to start with this wording; in a
project with `.tientien/` that is tientien-mode with the request as its task.

## Limits

- Keep their wish. A better idea of yours goes under the request as one offer, never into it.
- A term nobody needs for this request is left out, however right it is.

## Done check

Each goal stands alone and has a way to see that it is met; every term is explained; every assumption is
marked as one; at most one question waits, with a recommended answer; no file changed.
