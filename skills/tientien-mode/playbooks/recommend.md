# Recommend plugins (SPEC R32)

Read when the user asks which plugins or packs would help this project.
Read-only: it lists, the user installs. Nothing is installed, no command
is run and no file is written (P12; installing is HALT).

1. Read the profile's `bricks` and `stack`, and the current host. For
   each capability in `catalog/bricks.yaml`, note whether a candidate of
   an installed brick serves it here (R10); the rest are served only by
   their fallback.
2. Candidates to recommend: catalog bricks not in `bricks` that have all
   of `repository`, `commit`, `install` and `adds` (others are never
   recommended), with a candidate for a fallback-only capability that
   runs on the current host and whose `when.stack`, if any, is in the
   profile's `stack`.
3. Rank by how many fallback-only phases each would serve; keep at most
   3. A brick that serves a phase another installed brick already serves
   is ranked last and says so (the profile's `bricks` order would decide
   between them).
4. One block per recommendation:
   - the brick, and the phases it would serve here;
   - the repository and the pinned commit;
   - what it adds, each of hooks, MCP servers, packages, network hosts and
     files, with "none" for an empty list;
   - the gates it keeps and the ones this mode replaces;
   - the install line, for the user to run.
5. End with: "Install any you want yourself; then ask me to rescan
   plugins." No brick goes into the profile until `playbooks/plugins.md`
   finds it installed.

Done check: at most 3 recommendations, each with its pinned commit, what
it adds and its install line; `git status` shows nothing new from this
route.
