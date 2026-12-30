# Map a pack

A pack (engine, brick: [GLOSSARY.md](../GLOSSARY.md)) is data in
[`catalog/bricks.yaml`](../skills/tientien-mode/catalog/bricks.yaml):
adding one needs no code (SPEC section 5.2). `scripts/doctor.py` checks
the shape; `bash scripts/check.sh` must pass.

1. **Read the source, at a commit.** List its skills or commands, what
   each one does, the gates it keeps itself (approvals, HARD-GATEs), what
   it commits, pushes or merges on its own, and what it adds beyond
   skills (hooks, MCP servers, packages, network hosts, files). Write the
   notes in [`docs/research/prior-art.md`](research/prior-art.md) with the
   date and the commit; mark each name `verified` or `inferred`. Names
   come from the source, never from memory.
2. **Add the entry** under `bricks`:
   - `source`: `plugin` (installed into the host; give `plugin`, its
     manifest name) or `repo` (skills or commands written into the
     project by its own init);
   - `names`: the prefixes its skills, agents or commands carry in a
     session; never a folder (SPEC R34);
   - `gates`: `keeps` (intent and design gates stay, P18) and `replaced`
     (commit and plan approval become Gate 2 and Gate 1);
   - `profile` (optional): values init proposes with it, such as a specs
     folder or an authority file;
   - to let the agent recommend it (R32), all four: `repository`, a
     pinned `commit`, the `install` line the user runs, and `adds` with
     each of `hooks`, `mcp`, `packages`, `network`, `files`.
3. **Add candidates** under each capability it serves, with `kind`,
   `use`, `start`, `hosts` it was checked on, and `when` when it fits only
   a stack, a flag, an action or a mode. `after: <capability>` when it
   needs another phase's output first (a clarify step that reads a
   written spec); `covers: [<capability>]` when its output also serves
   another phase (a brainstorm that writes the spec). A skill that pushes,
   merges or commits on its own terms serves no phase where that would
   bypass a HALT; leave it out and say why in the entry's `notes`. Keep
   each candidate on one line: `tt_resolve.sh` reads one per line.
4. **Two packs on one phase** need no rule in the catalog: the profile's
   `overrides`, else the first brick in the profile's `bricks`, wins.
5. **Check:** `bash scripts/check.sh` (doctor names any missing field),
   `sh skills/tientien-mode/scripts/tt_resolve.sh --host <host> --root <dir>` with the
   brick in a test profile's `bricks` (each phase it serves names it),
   `uv run python scripts/upstream_check.py` (pin and names against
   upstream), then one headless run with the pack installed in a
   throwaway repo; the first reply must name the pack's skill for the
   phases it serves.

## Example

A made-up pack `acme`, a plugin whose skills start with `acme:`:

```yaml
bricks:
  acme:
    source: plugin
    plugin: acme
    names: ["acme:"]
    gates: {keeps: [design approval], replaced: [commit]}
    repository: https://github.com/example/acme
    commit: 0123456789abcdef0123456789abcdef01234567 # v1.2.0
    install: /plugin install acme@example
    adds:
      hooks: [SessionStart (prints its skill list)]
      mcp: []
      packages: []
      network: []
      files: [docs/acme/]
    notes: >-
      Read 2026-12-22 at 0123456 (docs/research/prior-art.md). acme:ship
      pushes and merges on its own, so it serves no phase.

capabilities:
  clarify:
    fallback: fallbacks/clarify/FALLBACK.md
    candidates:
      - {brick: acme, kind: skill, use: "acme:brainstorm", start: model, hosts: [claude-code], covers: [specify]}
  review:
    fallback: fallbacks/review/FALLBACK.md
    runs: all
    candidates:
      - {brick: acme, kind: agent, use: "acme:go-review", start: model, hosts: [claude-code], when: {stack: go}}
```

With `bricks: [acme]` and `stack: [go]`, `tt_resolve.sh --host
claude-code` prints
`clarify: acme:brainstorm [covers: specify], else fallback fallbacks/clarify/FALLBACK.md`
and
`review: all of acme:go-review, else fallback fallbacks/review/FALLBACK.md`.
