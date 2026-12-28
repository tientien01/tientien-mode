<!-- TIENTIEN:BEGIN -->
## Working with coding agents (tientien-mode)

- Rules outside this block win over it.
{{rules}}
- Authority: {{authority}}. These win; report a conflict, never resolve it.
- Plans: `{{plans}}`. Decisions: `{{decisions}}`.
- Commit only on a feature branch, one logical step each.
- Ask the user before a push, pull request, merge, tag or deploy.
- Never read `.env*` or credentials.
- The user starts the working mode by typing `/tientien-mode <task>`; agents
  cannot start it: without it, follow the lines above.
<!-- TIENTIEN:END -->
