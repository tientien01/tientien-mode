# Adopt a repo (S2)

Read when the repo has code, no `.tientien/profile.yaml` and no task, or
the user asks what this repo is and where to start. SPEC R13. A first
message that is a task goes to `playbooks/init.md` instead (SPEC R5). Read-only until the
user's yes: no file is written, no dependency installed, nothing
committed (acceptance A2). Copy the steps into the todo list.

1. Map: `cap:explore`, else a read-only Scout subagent (`roles/scout.md`).
   It returns, with `file:line`: stack and entry points; how to install,
   start and test; authority sources (spec, README, `AGENTS.md`,
   contributing guide, CI config); risks it saw.
   Then the rest of `playbooks/init.md` step 1 (bricks: the installed
   plugins per `playbooks/plugins.md` steps 1–3, agent CLIs, `sh`,
   default branch); step 5's setup line and dry run need them.
2. Run what is already runnable: the detected done command or test
   command, only when its dependencies are already installed. Otherwise
   it is not run, and the install command it needs goes under missing
   capabilities.
3. Health report, every claim labelled `measured`, `inferred` or `guess`:
   - stack, authority sources, how to run, test status, risks;
   - one traced path, install → start → ready → use → evidence → clean
     up (the shape of `templates/runbook.md`), each step labelled;
   - missing capabilities: what the agent cannot run, observe or verify,
     with the evidence, never an invented command;
   - rules vs checks: each documented rule and each existing check marked
     Enforced, Partially enforced, Unenforced rule, Check lacking
     authority, or Unknown;
   - each proposed change with the failure it prevents, its evidence, the
     target file, the content, its unknowns, and how a fresh run would
     show it helped.
4. Three next moves, ranked by value over risk, one line of reason each.
5. Proposal: init's setup line and dry run (`playbooks/init.md` step 2:
   profile, folders, `AGENTS.md` block), plus a runbook from
   `templates/runbook.md` if the user wants it. In team mode, the Skeptic
   audits the report and proposal in a fresh context first.
6. Wait for the yes. Then write per `playbooks/init.md` steps 3–5; with a
   scaffold wanted, `sh <skill folder>/scripts/tt_scaffold.sh --root .`
   (dry run shown first). Nothing else changes.

Done check: the report has every part above with labels, three ranked
moves, the plugins table from `playbooks/plugins.md`, and no file changed
before the yes (`git status` shows it).
