# Join a configured repo (S13)

Read when the repo has `.tientien/profile.yaml` but this person has no
`mode` file in `.tientien/state/`, and they ask how the team works here
or give no task. SPEC R38. No onboarding rerun: the profile is the team's
and stays as it is. Read-only until the yes in step 3.

1. Read and summarize, one short block each, every claim labelled:
   - the profile: done command, authority files, bricks, mode, roles,
     explain level (`fallbacks/explain/FALLBACK.md` pitches to it);
   - the active plans in the profile's `plans` folder: title, status,
     open steps, open "Needs your input" items;
   - `GLOSSARY.md` at the repo root, if it exists: its terms, one line
     each (SPEC R55);
   - how to run and check: the done command, and the run command from
     `README.md` or `AGENTS.md` (say "not found" rather than guess).
2. Offer to run the done command once to show the repo is green; run it
   only on the yes, and report the result.
   `done` empty with a command in its comment (`playbooks/init.md` step 4):
   offer that one; if it runs here, propose putting it back in `done`.
3. Ask which mode this person works in (`solo` or `team`, default the
   profile's `mode`). On the answer, write only the `mode` file in
   `.tientien/state/` (personal, never committed). Say in one line that
   their own chat language, explain level, context limits and the switch of
   the private friction log can go in
   `.tientien/profile.local.yaml` (`references/profile.md`); write it only
   when they ask.
4. End with what next would propose (`playbooks/next.md`), as one line.

Done check: the intro covered profile, plans, glossary (or "none"), how
to run and check; nothing was written except the mode file after the yes;
init and the scaffold did not run.
