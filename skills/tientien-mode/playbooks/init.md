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
     stays empty and the setup line says `no project check`; in an empty
     repo a stack's scaffold sets it. Never invent one;
   - `tests`: only when tests live outside `tests/`;
   - authority: the spec found plus `AGENTS.md`;
   - `decisions`: only when records already live in another folder
     (`docs/adr`, `doc/adr`, `adr`); `plans` the same way;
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
   - the dry run (SPEC R15): the files to create, `.tientien/profile.yaml`,
     `.tientien/.gitignore` and `AGENTS.md`, or its block added between
     `<!-- TIENTIEN:BEGIN -->` and `<!-- TIENTIEN:END -->` when the file
     exists (at most 15 lines, shown in full); the `@AGENTS.md` import for
     a `CLAUDE.md` that lacks it; your personal `mode` file in
     `.tientien/state/`, which git ignores. Nothing else: plans, decisions
     and the friction log are created when first used;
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
   `decisions` and `plans` when found elsewhere, `default_branch` when git
   has no `origin/HEAD` yet), and the chosen mode (`solo` or `team`) as the
   one word in the `mode` file in `.tientien/state/` (without it this person
   is greeted as a new teammate next time). Then
   `sh <skill folder>/scripts/tt_scaffold.sh --root . --apply` writes the
   rest. It never changes text outside the markers, creates no `CLAUDE.md`,
   and leaves one alone that is a link to `AGENTS.md` or already imports it.
   Pass on each `note:` it prints (`.env` not ignored or committed; state
   files not ignored; an instruction file that hides `AGENTS.md`) and change none of them without a yes. No `sh`: write
   the same rows of `scaffold/manifest.txt` by hand.
4. Run `sh <skill folder>/scripts/tt_check.sh --root .`; fix every problem
   it reports. With `team` roles, run `sh <skill folder>/scripts/gen_roles.sh
   --root .` too. No `sh`: do the checks by reading the profile, and say so.
   Fix a `warning:` too: it is a misspelt key or value. A done command
   that does not pass yet: say so; the task's route decides whether to add
   the smallest smoke test.
5. Report in two lines what was created, then continue with the user's
   task on its route (or, when the task ran first, commit it now). Commit per Gate 2 (`core/autonomy.md`): on the
   default branch, branch first.
