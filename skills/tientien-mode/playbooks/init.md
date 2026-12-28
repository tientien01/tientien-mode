# Init (first run in a project)

Read when the project has no `.tientien/profile.yaml`, then go back to the
user's task: init is a step, not the answer. A small, low-risk task
(`references/agents.md`) may run first (SPEC R5): then init comes before
any commit, push or PR in this repo, else as one line at the end of the
final report (the setup line; the dry run on the yes). Copy the steps into the todo
list; a skipped step keeps `skip: <reason>`. Never overwrite an existing
profile. No engine is needed: an empty `bricks` list routes every task to
its fallback. Setup costs the user at most one "ok?" (SPEC R5); questions
are for intent, not setup.

1. Detect, read-only, by looking (no script needs a runtime, SPEC R54):
   - repo state: empty (only `.git`), a spec (`SPEC.md`, `docs/SPEC.md`,
     `PRD.md`), `AGENTS.md`, `CLAUDE.md`; no `.git` at all: step 2's
     setup line offers `git init` (run on the yes; gates and hooks need
     git);
   - stack, for the profile's `stack` (the catalog's `when` reads it): `pyproject.toml` or `requirements.txt` → `python` (with
     `uv.lock`: the python-uv scaffold); `package.json` → `typescript` with
     a `tsconfig.json`, else `javascript`; `go.mod` → `go`; `Cargo.toml` →
     `rust`; `pom.xml` or `build.gradle*` → `java`;
   - done command, best first: `./scripts/check.sh` → `bash
     scripts/check.sh`; a Makefile `check:` target → `make check`; then
     `uv run pytest`, `python -m pytest`, `npm test` (only with a `test`
     script), `cargo test`, `go test ./...` per stack. None found: `done`
     stays empty and the setup line says `no project check`; the scaffold
     sets it in an empty repo. Never invent one;
   - `tests`: only when tests live outside `tests/`;
   - authority: the spec found plus `AGENTS.md`;
   - languages: chat in the language the user writes in, files in English;
   - bricks: installed plugins, listed and mapped per
     `playbooks/plugins.md` (steps 1–3; its table rides in step 2's
     dry run); none → `[]`;
   - other agent CLIs on PATH (`claude`, `codex`, `cursor-agent`, `gemini`);
   - `sh`: whether `sh -c 'echo ok'` runs (hooks and the role scripts need
     it; on Windows it comes with Git for Windows);
   - default branch: `git symbolic-ref --short refs/remotes/origin/HEAD`
     without `origin/`, else `git branch --show-current`.
2. One message, one "ok?" (SPEC R5, R16):
   - the setup line: `Setup: done <cmd> · authority <files> · chat <lang>,
     files <lang> · stack <list> · bricks <list> · mode solo — ok?`;
   - the dry run: files to create (`.tientien/profile.yaml`,
     `.tientien/state/friction.md`, the `plans` and `decisions` folders,
     your personal `mode` file in `.tientien/state/` and the `.gitignore`
     line for it), files that exist and are kept, and an `AGENTS.md` block to add between
     `<!-- TIENTIEN:BEGIN -->` and `<!-- TIENTIEN:END -->` (at most 15
     lines: commands, authority, conventions), shown in full;
   - only a value detection could not settle becomes a question, one at a
     time, with a recommended answer. Mode is `solo`; `team` is offered in
     one line only when a second agent CLI is on PATH, and a role on a
     second model also needs its provider in `data_consent` (default
     empty, never assumed);
   - no `sh`: one line that the hooks will not run and how to get it (Git
     for Windows, https://git-scm.com/downloads/win); nothing else depends
     on it.
3. After the yes, write: the profile from `templates/profile.yaml`, plus a
   key from `references/profile.md` only where the detected value differs
   from its default (`bricks` and `stack` when found, `language`,
   `default_branch` when git has no `origin/HEAD` yet), the folders,
   `templates/friction.md` as `.tientien/state/friction.md`, the chosen
   mode (`solo` or `team`) as the one word in the `mode` file in
   `.tientien/state/` (without it this person is greeted as a new teammate
   next time), the `.gitignore` line, and the `AGENTS.md` block. Text outside the markers
   belongs to the user and is never changed; an existing file gets the
   block appended. `CLAUDE.md` holds `@AGENTS.md` inside the same markers;
   one that is a link to `AGENTS.md` or already imports it is left alone,
   and the report says so.
4. Run `sh <skill folder>/scripts/tt_check.sh --root .`; fix every problem
   it reports. With `team` roles, run `sh <skill folder>/scripts/gen_roles.sh
   --root .` too. No `sh`: do the checks by reading the profile, and say so.
   Fix a `warning:` too: it is a misspelt key or value. With an empty
   `done` the `AGENTS.md` block says `Done command: none yet; say "no
   project check" in reports`. A done command that does not pass yet: say so; the task's route decides
   whether to add the smallest smoke test.
5. Report in two lines what was created, then continue with the user's
   task on its route (or, when the task ran first, commit it now). Commit per Gate 2 (`core/autonomy.md`): on the
   default branch, branch first.
