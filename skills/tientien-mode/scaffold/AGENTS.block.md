<!-- TIENTIEN:BEGIN -->
## Working with coding agents (tientien-mode)

- Done command: `{{done}}`. It passes before every commit.
- Authority: {{authority}}. These win; report a conflict, never resolve it.
- Plans: `{{plans}}`. Decisions: `{{decisions}}`.
- Commits only on a feature branch, one logical step each.
- Never read `.env*` or credentials.
- The user starts the working mode by typing `/tientien-mode <task>`; agents
  cannot start it: without it, follow the lines above.
<!-- TIENTIEN:END -->
