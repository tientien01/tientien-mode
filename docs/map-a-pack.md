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
   a stack, a flag, an action or a mode. A skill that pushes, merges or
   commits on its own terms serves no phase where that would bypass a
   HALT; leave it out and say why in the entry's `notes`.
4. **Two packs on one phase** need no rule in the catalog: the profile's
   `overrides`, else the first brick in the profile's `bricks`, wins.
5. **Check:** `bash scripts/check.sh` (doctor names any missing field),
   then one headless run with the pack installed in a throwaway repo; the
   first reply must name the pack's skill for the phases it serves.
