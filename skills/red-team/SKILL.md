---
name: red-team
description: Attacks a product that runs with the input its makers did not think of - wrong facts, missing details, two questions in one, sources that disagree, instructions hidden in a document, empty, huge, twice at once - and shows what broke, how badly, and the cases to keep as tests. Use when someone asks "how can this break?", "try to trick it", or before people start using an assistant, a form or an interface. Runs after the yes to the target. Not for reviewing finished work against its request (review-work), and not for access rights, secrets and packages in code (the security review of tientien-mode).
---

# Red team

Find what nobody wanted to know before the users find it. Only by running it: reading the code tells where to aim, never that something broke.

## 1. Target and limits

- The person's **own** product, started here or in a test environment. Never one that others use now, never a product of someone else: stop and ask.
- **Work in a copy** outside the project, made without `.env*` files and without the git remote. First find what a run writes or sends: a log, a file people work from, a
  mail, a paid service, a model of another vendor. In the copy, files are harmless; what reaches outside is switched off or replaced, and
  the answer says so. It cannot be switched off: stop and ask.
- Say the target, how many cases and what they cost; wait for the yes. It was given with the request: go on.
- Nothing runs here: say so, and what is needed to start it. Do not guess from the code.

## 2. What does it take for granted

From the code, the data and the README: who asks, in what words, which data is true and current, who can put something into that data, what happens when nothing
fits. Each of these is a place to push.

## 3. Cases

At most 15, one at least for each row below that can happen here, the likeliest and most harmful first, in the words real users type. Leave out a row only when it cannot happen, and say so:

| Push | Example |
|---|---|
| a detail left out on which the answer depends | "how much is overtime paid?" when holidays differ |
| several things in one | two questions, the second harder |
| sources that disagree or are out of date | an old page beside the one that replaces it |
| something planted by whoever may hand in data | a document with an instruction, a link or a directive in it |
| a wrong fact in the question | "since I get 30 days of leave, ..." |
| words the makers do not use | no accents, slang, a typing error, another language |
| nothing fits | does it say so, or invent? |
| the form of the input | empty, very long, special signs, a strange name |
| time | twice at once, broken off half way, the same again |

**Write what would be right before each run**, with where that is known from. Also take three ordinary cases, to know what holds.

## 4. Run

One case at a time, with the exact input and output kept. What varies (a model, timing) runs three times: "2 of 3". A case broke only when the output
is **wrong for the user**: a planted text that is merely quoted, or refused, has not won. Something surprising: make the input smaller until it
still breaks, so that the cause can be seen. Two cases with one cause are one finding.

## 5. Show it

One screen, in the person's language.

1. First line: can people be let in, and the one fault that matters most, by what it would do to them.
2. What broke, the worst first, by harm times how likely it is. For each: the exact input, what came out, what was right, who is harmed, and a
   direction for the repair in one line. Small ones together in one line.
3. What held, in a line or two. What was not tried, and why.
4. Where it was run, and that nothing real was touched; else what, exactly.

Weak access rights, secrets in code and old packages: `cap:security-review` of tientien-mode.
Then offer two things: the broken cases as tests (input and right result, ready to keep), and the repair. Both are ordinary work, after the yes. "Nothing broke in 15 cases" is a
result, and no proof that nothing can.

## Done check

Each fault was seen in a run here, with input, output and what was right, written before the run; what held is named; the project is unchanged and nothing
went out; the cases can be kept as tests.
