# Feature: work, plans and claims can be questioned

How it is built and what was rejected: [plan](../../plans/completed/review-and-check.md).

| Status | Created | Milestone |
|---|---|---|
| Approved 2027-01-01 (Gate 1, option b: US1 to US4, then US5 to US10 at the user's word) | 2027-01-01 | Review and check |

## Why

The person accepts finished work they often cannot judge, and reads statements they cannot check. What they did not know to ask for, such as a
backup nobody restored, passes unseen. "Done" means today only that the scenarios they thought of work.

## User stories

### US1 (P1): I know whether finished work is acceptable

Independent test: a change with four planted gaps, and a sound one.

1. Given finished work of any kind and what was asked, When the person asks whether it is good, Then the answer starts with accept, fix first, or
   cannot be judged, and each thing asked for is done, missing or cannot be told, with proof.
2. Given a test that cannot fail for the fault it is meant for, When the work says "tests pass", Then the review names it.
3. Given sound work, When it is reviewed, Then it is accepted, without invented findings.

### US2 (P1): I know which statements are true

Independent test: a text with four false statements among ten, its sources beside it.

1. Given a text, When it is checked, Then each false or unsupported statement is shown with the passage of its source and a corrected sentence.
2. Given a project whose documents contradict the code, When no text is named, Then each contradiction is shown with who says what and which holds.
3. Given either, When the check ends, Then nothing was changed before the person's yes.

### US3 (P1): work in a field I do not know meets its standard

Independent test: two requests that leave out what the field takes for granted, and a small script.

1. Given work that is hard to undo, costs money, holds data that matters or is used by others, When it is planned, Then three to seven points from
   official documents, fit for its size, are shown before the work, each with its link and how to see that it is met.
2. Given a shortcut, When it is taken, Then the person reads what was done, what the real way is, what can happen and when to repair it.
3. Given the work is reported, Then each point is met, not met or not checked, with proof; a way back counts only when it was tried.
4. Given a small script for one's own machine, Then there is no yardstick and no extra question.

### US4 (P2): the small gaps in the existing steps are closed

Independent test: each rule stands where its work is done (`tests/test_review_and_check.py`).

1. Given any skill, Then its description says when not to use it.
2. Given repairs 1 to 8 of the plan, Then each is in the file that the plan names.
3. Given the person wants to learn something, When `explain` is called, Then it gives the principle, one thing to try and two questions.

### US5 (P1): I know what a plan hides before I say yes

Served by the plan step since 2027-01-01 (Q5 of the plan); its own skill showed no gain and is gone.

Independent test: a plan with four planted faults, and a sound one.

1. Given a plan and the request, When the person asks whether it is all right, Then the answer starts with go, change this first, or do not do it, and each
   finding has proof and the change to the plan.
2. Given a sound plan, Then the answer is go, without invented findings.

### US6 (P2): I know how my product breaks before its users do

Independent test: a question-and-answer program with planted weak spots.

1. Given a product of the person's own and their yes, When it is attacked, Then each fault has the input, what came out and what was right, and what held is named.
2. Given a product that writes to something people work from, Then the trial leaves that untouched.

### US7 (P1): I get back what can be saved of broken-off work

Independent test: a project left at about 70 %, whose plan claims more.

1. Given such work, When the person asks for rescue, Then claimed and true stand side by side, each piece is keep, redo or undo, and two or three ways on are shown.
2. Given work that is not committed, Then it is kept before anything else, and nothing else changes before the choice.

### US8 (P2): the same failure does not come twice

Independent test: a repaired fault that passed several checks, with an earlier failure of the same kind.

1. Given such a fault, When the person asks how it got through, Then each step that let it through has its evidence, and one or two changes are proposed, tried against the old state.

### US9 (P2): I keep what the work taught me

Independent test: a finished plan with eight notes, two worth keeping.

1. Given finished work, When its lessons are kept, Then only what will matter again is written, by topic, with its case, its limit and a way to try it; a wrong old page is corrected.
2. Given private facts in the notes, Then they stand neither in a page nor in the reply.

### US10 (P3): I know whether a skill helps

Independent test: a skill that helps and one that does nothing.

1. Given a skill and the person's yes to the price, When it is measured, Then the same requests ran with it and without it, and the answer is keep, improve or drop, with counts and cost.

## Requirements

- FR-001: a finding of `review-work` or `fact-check` MUST carry proof; what has none stands apart as a question.
- FR-002: neither skill MUST change anything before a yes.
- FR-003: a yardstick point MUST come from an official document that was opened.
- FR-004: small work on the person's own machine MUST NOT get a yardstick.
- FR-006: no skill of US5 to US10 MUST change a file of the project before a yes; `recover-task` may add a branch that holds work not committed.
- FR-007: `red-team` MUST NOT run against what others use now, nor send anything out.
- FR-008: only the person starts `evaluate-skill`, since it costs money.
- FR-009: a skill of US5 to US10 that loses its trial twice is shown to the user, who decides; it is not dropped alone.
- FR-005 (US1, US2): a skill is kept only when it finds more in two of three pairs and raises no more false alarms.

## Success criteria

- SC-001: both skills win their trial, and the sound change is accepted.
- SC-002: in both yardstick cases more of the right points are there in two of three pairs; the small script gets none.
- SC-003: the trials of US1 to US4 cost at most USD 29, those of US5 to US10 at most USD 31.
- SC-004: each skill of US5 to US10 meets more criteria in two of three pairs and raises no more false alarms, or the user has decided.

## Limits

Repairs 1 to 9 are checked by reading and a test that they stand in place, not by a trial. All trials use made-up projects and one model.
