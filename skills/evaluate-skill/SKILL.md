---
name: evaluate-skill
description: Measures whether a skill helps - the same requests with it and without it, judged the same way - and answers keep, improve or drop, with what it costs. Not for finding faults in a skill by reading (improve-skill), and not for writing one (make-skill).
disable-model-invocation: true
---

# Evaluate a skill

Skills are believed because they read well. Many change nothing, and some make a good model worse by holding it to their own pattern. This
measures; it changes no skill. It is also the trial of `../make-skill/SKILL.md` and `../improve-skill/SKILL.md`.

## 1. What should it change

One sentence: what does someone get with it that they would not get otherwise? A skill that holds only what a model does anyway is suspected here, and measured
all the same. Then the requests, in the words a person would type, without naming the skill:

- three to five real ones where it should show, best from past work; one of them hard;
- one where it should **not** act: nearby, but not its job.

## 2. What is right, before any run

For each request the criteria, by `references/judging.md` of the tientien-mode skill beside this folder: yes or no, one thing each, those a script can tell first. Count apart what was *found or made*
and how the reply is *laid out*: the second kind favours the skill. Write them into a file outside the project, **before** the first run, and do not change them afterwards; one that turned out wrong is named. Show them in the answer.

## 3. Say the price, wait for the yes

How many sessions (requests × sides × repeats, and the judging) and about what that costs. One pair shows a tendency; three a side when wording is judged or results vary. The
price holds one harder round (step 4) too. The yes came with a limit: plan inside it, fewer requests before fewer repeats, and say what was cut.

## 4. Run

- Each run is a fresh agent in **its own copy** of the project, outside it, remote removed, without `.env*` files. A step that reaches outside is written down, not done.
- **The side without must not be able to find the skill.** An agent started from here may see it in its list, and can read it in the folder. So: take the skill's folder out of
  that copy, tell neither side about the trial, and look afterwards in what it did whether it opened the skill; then that run does not count. What you cannot shut out is named as a limit.
- The side with the skill gets the same request and is told to read the skill by its path. That shows what its text does; whether it *starts* by itself is another question:
  try it once by leaving the skill in place and not naming it, and report it apart.
- **A session you start brings nobody's accounts along:** no mail, calendar, notes or other connected services, none of the person's own settings, and a limit on its cost. How: the host's file in
  `adapters/hosts/` of tientien-mode. No way to shut them out: no run.
- A change to a skill: the old text against the new, in place of without and with.
- **Without first.** Everything right without it: the requests are too easy. Make them harder once, with criteria of their own written before they run, and show both sets; still all right: the answer is "no gain shown".

## 5. Judge

Every result by the same criteria, without knowing its side where that can be arranged: a script for what a script can tell; else a fresh agent that gets the request, the criteria and the result alone.
Then put the two results for one request side by side without names, in both orders, and ask which helps the person more: it is shown beside the counts, not added to them.
Read yourself every result where the two sides differ. Was a run worse **with** it? That counts double: say what the skill made it do.

## 6. Show it

One screen, in the person's language.

1. First line, for each skill: helps, no gain shown, or harms; and your advice: **keep**, **improve** (`../improve-skill/SKILL.md`) or **drop**.
2. A small table, one row for each request, the same number of runs on both sides: without, with, as counts of what was right ("1 of 3", "3 of 3"). Never an invented mark out of 100.
3. One real example where the two sides differ, or the sentence that there was none.
4. The price of both sides (sessions, tokens or time), and what the skill adds to read.
5. The criteria, as they stood before the runs, and where the results lie.
6. What this does not show: how few runs, which model, requests made up by you, whether it starts by itself, how the sides were kept apart.

"No gain shown" on three requests is not "useless": say which kind of work was not tried. The person decides; deleting a skill is a question of its own.

## Done check

The criteria were written before the first run; both sides had the same requests and the side without did not see the skill, or the limit is named; one request
was not its job; the numbers in the table are those of the runs; no skill and no file of the project changed.
