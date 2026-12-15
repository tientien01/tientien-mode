# Init (first run in a project)

Read when the project has no `.tientien/profile.yaml`. Copy the steps into
the todo list; a skipped step keeps `skip: <reason>`. Never overwrite an
existing profile. No engine is needed: an empty `bricks` list routes every
task to its fallback.

1. Detect, read-only, by looking (no script needs a runtime, SPEC R54):
   - repo state: empty (only `.git`), `.tientien/profile.yaml`, a spec
     (`SPEC.md`, `docs/SPEC.md`, `PRD.md`), `AGENTS.md`;
   - stack: `pyproject.toml` (with `uv.lock`: python-uv), `package.json`,
     `Cargo.toml`, `go.mod`;
   - done candidates, best first: `./scripts/check.sh` → `bash
     scripts/check.sh`; a Makefile `check:` target → `make check`; then
     `uv run pytest`, `python -m pytest`, `npm test` (only with a `test`
     script), `cargo test`, `go test ./...` per stack;
   - `tests`: `["tests/*"]` when a `tests/` folder exists;
   - `runtimes`: which of `claude`, `codex`, `cursor-agent`, `gemini` are
     on PATH;
   - `sh`: whether `sh -c 'echo ok'` runs (hooks and the role scripts need
     it; on Windows it comes with Git for Windows);
   - default branch: `git symbolic-ref --short refs/remotes/origin/HEAD`
     without `origin/`, else `git branch --show-current`.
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
   No `sh`: tell the user in one line that the hooks will not run and to
   install Git for Windows (https://git-scm.com/downloads/win); nothing
   else depends on it.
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
5. Run `sh <skill folder>/scripts/tt_check.sh --root .`; fix every problem
   it reports. With `team` roles, run `sh <skill folder>/scripts/gen_roles.sh
   --root .` too. No `sh`: do the checks by reading the profile, and say so.
6. Report the profile in five lines, what was created, and one suggested
   first task (from the authority files, or "describe your idea"). Commit
   per Gate 2 (`core/autonomy.md`): on the default branch, branch first.
