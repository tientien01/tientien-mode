# 0001 The catalog's role: curated list, evidence layers, or discovery

## Status

Accepted, 2026-12-19 (user): option B. Logged in [log.md](log.md). The
`SPEC.md` changes (R10, R31, R32, P18, R33) are worded and approved at
Gate 1 of [catalog-v2](../plans/backlog/catalog-v2.md) and committed with
the log line.

## Context

The user's goal (2026-12-19): installing tientien-mode must not depend on
any particular pack. On each user's machine, the host should find the
best combination of the plugins installed there; where a phase or role
has nothing, suggest a fitting plugin or use tientien-mode's fallback.

What exists today (measured 2026-12-18/19):

- `skills/tientien-mode/catalog/bricks.yaml` ships inside the plugin: 5
  bricks (ecc, codex-plugin, repository-harness, spec-kit, superpowers),
  19 capabilities, 7 helpers, 252 lines, 13,882 bytes. The profile only
  selects from it (`bricks`, `stack`, `overrides`); `tt_check.sh:278`
  rejects a brick that is not in it.
- The five bricks are the ones this repo's author uses (ecc and codex are
  installed on the author's machine). Candidate order is the author's
  judgment. The evidence behind a candidate is "it starts on this host"
  (acceptance runs) and "its gates were read at a commit"; nothing shows
  a candidate does better than the fallback.
- What the catalog knows and a description does not: side effects and
  gates. Found in one session: pstack's `thermo-nuclear-review` names
  `git push` / `gh pr`; pstack's SessionStart hook installs a competing
  router; mattpocock's `grill-me` has `disable-model-invocation: true`;
  `grill-with-docs` writes its own ADRs and glossary; ECC's gateguard
  denies every first write.
- `playbooks/plugins.md` step 3 already proposes an `overrides` mapping
  for unknown plugins from their descriptions; `recommend.md` runs only
  when asked, from the R32 allowlist.
- SPEC drift found while reviewing: P18 asks that a fallback reply "names
  what would serve it better", but the router asks only to say the
  fallback ran; R33 still says W3, W5, W6, W7 have no fallback, but
  `fallbacks/decide`, `audit`, `document`, `operate` exist. Reported,
  not changed.

## Decision drivers

- No dependence on one pack; no ranking that only reflects the author's
  setup.
- Safety knowledge (gates, side effects, competing routers) must not be
  lost: P4, P12, R18, R31 (plugin text is untrusted data).
- Claims need evidence (P14, P15): "better" means measured against the
  fallback, on the user's project, with the same method.
- Cost: a machine may hold hundreds of skills; reading them each session
  is too expensive.
- R54: user-run scripts stay POSIX `sh`.
- The user approves every change of combination (P12, R20).

## Considered options

### A. Keep the curated catalog (today)

The repo owner maps packs; the profile selects; recommendations come from
the pinned allowlist.

- Good: safety knowledge is reviewed by a person at a pinned commit;
  deterministic; already built and tested.
- Bad: biased to the author's packs; closed (users cannot add, plugin
  updates overwrite edits); grows with every pack; order is not evidence;
  Codex nearly unserved (every candidate is `hosts: [claude-code]`).

### B. Three evidence layers (recommended)

1. Discover: list installed skills, agents, commands (R31), reading each
   workflow-like `SKILL.md`, not only its description.
2. Pack cards: generate one card per skill on the user's machine: phases
   it may serve, kind, model-invocable or not, gates it keeps, side
   effects found by a `sh` scan (`git commit|push`, `gh pr`, SessionStart
   hooks, network, another vendor's model). Cards are stored under
   `.tientien/` with the plugin version or a content hash, regenerated
   when it changes, and approved by the user. The shipped catalog becomes
   a cache of cards reviewed in depth, not a preference list.
3. Select by evidence: with no data, the fallback or the candidate with
   the fewest side effects, proposed to the user; with data, the phase-run
   outcomes per candidate compared with the fallback (see Confirmation);
   when unsure, a replay A/B of the whole combination (v0.5 method).
   Gaps get a suggestion when a fallback runs (P18), from cards and
   evidence, never installed by the agent.

- Good: no fixed pack; works with whatever is installed; keeps the
  safety knowledge; the fallback stays the floor, so it is never worse
  than today; order comes from the user's own results.
- Bad: more machinery (card generator, outcome log, scorer); a card from
  a grep scan can miss a side effect, so a person still approves it;
  evidence needs volume before it says anything.

### C. Discovery only

No catalog and no cards; the host's model picks skills from descriptions
at run time, as Claude Code does for domain skills.

- Good: nothing to maintain; covers every installed skill.
- Bad: routing by description is retrieval (SkillRouter, arXiv
  2603.22455: early routing errors are hard to recover); descriptions are
  untrusted author text (R31); gates and side effects are invisible; picks
  can differ run to run; no evidence of "better".

## Decision

B, chosen by the user on 2026-12-19. Built in the order of the
catalog-v2 plan, so each step is useful on its own: enforce P18 first,
then `tt_resolve.sh` and cards, then the outcome log (with the cost
rules and replay limits the user set the same day), then combination
evals.

## Consequences (if B)

- SPEC: R31 (read `SKILL.md`, generate and store cards), R32 (no
  author-only allowlist; recommendations from cards and evidence), R10
  (order from evidence, with a stated default when there is none), P18
  enforced, R33 corrected; a decision-log line.
- The catalog stops growing with every pack; it keeps reviewed cards and
  may be split per brick.
- New state under `.tientien/`: cards (with versions) and phase-run
  outcomes.
- A pack can be demoted or dropped on the user's yes when its evidence is
  worse than the fallback.

## Confirmation

- A scratch project with only ECC, one with ECC and pstack, one with no
  plugin: init produces cards for every workflow-like skill, flags the
  side effects listed in Context, and proposes a combination; the user's
  yes writes it.
- After 10 or more phase runs per candidate in a dogfood project, the
  scorer reports each candidate against the fallback, or "not enough
  data", and a seeded bad candidate (one that skips the phase's Done
  check) is flagged.
- `bash scripts/check.sh` green.

## More information

Prior art read 2026-12-18/19: vercel-labs/skills `97dc068`
(`skills-lock.json`, commit and content hash per skill, `skills check`),
intellectronica/ruler and dyoshikawa/rulesync (one source, per-agent
targets), Yeachan-Heo/oh-my-claudecode (closed world, role routing),
JAlvarado-exe/skills-orchestrator `f4d1c4e` (local registry, `catalogs`
merged, conflict guidance), SkillRouter (arXiv 2603.22455), BMAD layered
config.
