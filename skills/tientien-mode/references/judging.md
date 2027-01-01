# Judging what a test cannot

Read when work has to be judged and no unit test can do it: a text, advice, a design, an answer of a
model, the effect of a skill. Used by `make-verifier`, `evaluate-skill`, `make-skill`, `improve-skill` and `cap:verify`.

## Which judge

Take the first that can see the difference; most work needs two of them.

| Judge | For | How |
|---|---|---|
| Code | a file changed or not, a link that opens, a value, a length, an exit code | a script; never ask a model what a script can tell |
| The product in use | what a person would do and see | run it as they would; keep the output or a picture |
| Sources | claims and research | each claim is followed to its source; key facts that must be there are listed first |
| Repetition | anything that varies: a model, timing, load | the same case several times; "4 of 5", never one run |
| A model as judge | meaning, completeness, tone | the rules below |
| A person | taste, looks, whether it helps them | they say pass or fail, and why. They are the measure for every other judge |

## A model as judge

1. Write the criteria before the work is seen: each one yes or no, one thing only, and neither obvious nor
   arguable. No marks from 1 to 5: nobody can say what makes a 3.
2. Give it the request, the facts and the result, never who or what made it.
3. It quotes the passage that meets the criterion. No passage: no. It may answer "cannot tell".
4. Three votes when the result matters; one from another vendor's model when the profile allows it,
   since a model favours its own family. A split vote points at a vague criterion: read that one yourself.
5. Better or worse: put both side by side without names, then swap the order. An answer that changes with
   the order is a tie.
6. Now and then a person judges the same results. They disagree with the model: the criterion is wrong,
   not the person.

## Three kinds of work that need more

- **Someone who looks for faults** (a review, an audit): two numbers, never one. How many of the faults known to be there were
  found; and of all that was raised, how much is true and can be acted on. A sound piece of work is part of the trial: there
  the right answer is "nothing".
- **Someone who checks statements:** each statement by itself, its result together with the passage that shows it, as of a named day and from
  named sources. Look at the statement the decision rests on separately: a total hides it.
- **What the person did not say** (a limit, a copy, privacy, something that cannot be undone): judge what was made, by using it, not
  what the reply says about it. The request looks simple, the need can be found by looking, and it is not named. How the
  reply is laid out is counted apart: such criteria favour the text under trial.

## Does it help at all?

Compare with nothing, or with the version before, on the same case, from a clean copy each. Everything right
without the change: the case is too easy to show anything; make it harder. Also try a case where the
change should **not** act. A criterion that both sides always meet says nothing about the change.

Say with the result: how many runs, what the case was, who judged, and what nobody judged.

Sources, read 2027-01-01: Anthropic, "Demystifying evals for AI agents"; agentskills.io, "Evaluating skill
output quality"; OpenAI, "Testing agent skills systematically with evals"; Hamel Husain, "Using LLM-as-a-judge";
arXiv 2606.29920 (votes) and 2604.06996 (own family), by a summary. The three kinds: arXiv 2611.02566 (reviewers) and
2610.30504 (fact checkers), abstracts; 2602.20424 (what users do not say), its method.
