# Init (first run in a project)

Read when the project has no `.tientien/profile.yaml`. Copy the steps into
the todo list; a skipped step keeps `skip: <reason>`. Never overwrite an
existing profile. No engine is needed: an empty `bricks` list routes every
task to its fallback.

1. Detect: `uv run <skill folder>/scripts/detect.py` from the project
   root (plain `python` works too: it is stdlib only). Read its JSON.
2. Ask at most five questions in one message, each with the recommended
   answer from step 1, so the user can reply "ok":
   - done command: the first of `done_candidates`; none → propose one for
     the stack, or a smoke test the agent writes in step 4;
   - authority files: `specs` plus `AGENTS.md`; none → `AGENTS.md` only;
   - chat and file languages: the language the user writes in, English
     for files;
   - bricks: catalog bricks (`catalog/bricks.yaml`) whose skills are listed
     in this session; none → `[]`;
   - mode: `solo`; offer `team` roles only when `runtimes` lists a second
     agent CLI. A role on a second model also needs its provider in
     `data_consent`: ask, default empty.
   `sh` false: tell the user in one line that the hooks will not run and
   how to fix it (`sh_help`); nothing else depends on it.
3. Write `.tientien/profile.yaml` from `templates/profile.yaml` with the
   answers and `tests` from step 1, and `default_branch` from step 1 only
   when git has no `origin/HEAD` yet. Create the `plans` and `decisions`
   folders if missing, copy `templates/friction.md` to
   `.tientien/state/friction.md`, and add the personal mode file (`mode`
   in `.tientien/state/`) to `.gitignore`.
4. No `AGENTS.md`: it is an authority file, so draft one of at most 15
   lines (commands, authority, conventions) and ask before writing it.
   No passing done command: add the smallest smoke test that makes it
   pass, and say so.
5. Run `uv run <skill folder>/scripts/doctor.py`; fix every problem it
   reports. With `team` roles, run `scripts/gen_roles.py` too.
6. Report the profile in five lines, what was created, and one suggested
   first task (from the authority files, or "describe your idea"). Commit
   per Gate 2 (`core/autonomy.md`): on the default branch, branch first.
