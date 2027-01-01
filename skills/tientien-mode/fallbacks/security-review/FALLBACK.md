---
name: security-review
description: Look at a change or a project for the weak spots an attacker or a slip would use - secrets, access, rights, input, private data in logs, packages - each with its place and a way to see that it is repaired. Use when a diff touches user input, external calls, file paths or secrets, and for "is this safe?".
---

# Security review

Read only. A live environment is read only after the user's yes (`core/autonomy.md`). Scope: the diff
and what it reaches; "is this safe?" about a project: every entry point.

1. List the entry points in scope (a route, a command, a form, a file that is read, a message, a job) and
   what each can reach: data, money, other systems.
2. Ask of each, and answer with `file:line` or a command that was run:
   - **Secrets**: in code, settings, logs or the history (`git log -S`)? Never open `.env*`; whether git
     tracks such a file is enough. A found secret is named by its place, not repeated, and it has to be
     replaced, not only deleted.
   - **Access**: who may call this? Is that checked on the server, for this very record, also when the
     address is guessed?
   - **Rights**: does a key, a role, a container or a file have more than this work needs?
   - **Input**: does it reach a query, a path, a shell, a page or a model's prompt without being bound,
     checked or escaped?
   - **Private data**: does it show up in logs, errors, backups or a service that need not have it?
   - **Packages**: known faults, by the audit command of the package manager when there is one.
     It needs the network: no network, say "not checked".
3. Each finding: the place, how it would be used (an input and what it gives), how much harm, the
   smallest repair, and how to see that it is repaired. No such path: it is a question, not a finding.
4. In a field the user cannot judge, these are points for its yardstick (`references/yardstick.md`).

## Done check

Each of the six questions has an answer for each entry point, or "not checked" with the reason; each finding has
its place and a way to see the repair; no secret was printed; nothing was changed.
