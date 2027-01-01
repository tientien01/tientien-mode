# Feature: work and claims can be questioned (part 1)

How it is built, what was rejected and what part 2 holds: [plan](../../plans/active/review-and-check.md).

| Status | Created | Milestone |
|---|---|---|
| Approved 2027-01-01 (Gate 1, option b) | 2027-01-01 | Review and check, part 1 |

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

## Requirements

- FR-001: a finding of `review-work` or `fact-check` MUST carry proof; what has none stands apart as a question.
- FR-002: neither skill MUST change anything before a yes.
- FR-003: a yardstick point MUST come from an official document that was opened.
- FR-004: small work on the person's own machine MUST NOT get a yardstick.
- FR-005: a skill is kept only when it finds more in two of three pairs and raises no more false alarms.

## Success criteria

- SC-001: both skills win their trial, and the sound change is accepted.
- SC-002: in both yardstick cases more of the right points are there in two of three pairs; the small script gets none.
- SC-003: the trials cost at most USD 29.

## Limits

Repairs 1 to 9 are checked by reading and a test that they stand in place, not by a trial.
