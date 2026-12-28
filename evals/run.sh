#!/bin/sh
# v0.5 eval runner (plan docs/plans/completed/v0.5-evals.md, Acceptance V1).
#
#   sh evals/run.sh ARMS K [SCENARIO...]
#
# ARMS is a comma list of: a0-ggoff a0-ggon a1-ggoff a1-ggon a1s-ggoff a1s-ggon
#   a0 / a1   without / with tientien-mode (this checkout as --plugin-dir)
#   a1s       with tientien-mode, the prompt started with its slash command
#             (how the user runs it; a1 measures the plugin left unasked)
#   ggoff/on  ECC loaded with its gateguard off (ECC_GATEGUARD=off) / on;
#             set ECC_DIR to the ECC plugin folder. Without ECC_DIR the
#             arms run without ECC and are named a0 / a1.
# K runs per scenario and arm, interleaved: run 1 of every scenario and
# arm, then run 2, ... (context-mode bench method, prior art 4.6).
# SCENARIO defaults to every evals/ev*/ folder.
#
# Each run: a fresh repo from the scenario's setup.sh, a snapshot, one
# `claude -p` session (user settings and plugins not loaded), then
# scripts/evals.py grade. Transcripts and repos go to $EVAL_OUT (default
# and required outside the repo); one JSON line per run is appended to
# $EVAL_OUT/runs.jsonl. Nothing is published. Each run is capped by
# EVAL_BUDGET_USD (default 1).
#
# Isolation (AU39): no MCP server, no auto memory, and one model by full
# name, EVAL_MODEL (default below). $EVAL_OUT/setup.json records the commit,
# model and Claude Code version, and each row carries them. A session that
# started otherwise is not graded and stops the loop (exit 3); so does a
# change to this checkout while the loop runs (exit 2).
#
# Resume: rerun with the same EVAL_OUT; runs already in runs.jsonl are
# skipped. A run that ends without a result, or with an API error (a usage
# or rate limit, a login), stops the loop (exit 3) and is not graded, so it
# never counts as the agent failing. A folder whose setup differs from
# now is refused (exit 2).
set -u
# Arms must not inherit the caller's gateguard settings (a project `env`
# block reaches child processes: measured 2026-12-21).
unset ECC_GATEGUARD GATEGUARD_DISABLED GATEGUARD_EXEMPT_GLOBS GATEGUARD_METRICS \
  GATEGUARD_FACT_FORCE_MAX_DENIALS GATEGUARD_BASH_ROUTINE_DISABLED
ROOT=$(cd "$(dirname "$0")/.." && pwd -P)
[ $# -ge 2 ] || { sed -n 2,28p "$0"; exit 2; }
ARMS=$1 K=$2; shift 2
SCENARIOS=${*:-$(cd "$ROOT/evals" && ls -d ev*/ | tr -d /)}
OUT=${EVAL_OUT:-${TMPDIR:-/tmp}/tt-evals/$(date +%Y%m%d-%H%M%S)}
BUDGET=${EVAL_BUDGET_USD:-1}
MODEL=${EVAL_MODEL:-claude-opus-5-6}
# An alias (`opus`) moves to the next model by itself.
case $MODEL in *-*-*) ;; *)
  echo "evals: EVAL_MODEL must be a model's full name, not '$MODEL'" >&2; exit 2 ;; esac
export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd -P)  # absolute, links resolved: each run cds into its repo
# Runs inside this checkout sit inside the a1 arms' --plugin-dir, where
# Claude Code refuses edits as "a sensitive file": 25 of 54 plugin runs
# of the 2026-12-21 full run were blocked that way, 0 of 18 a0 runs.
case "$OUT/" in
  "$ROOT"/*) rmdir "$OUT" 2>/dev/null
    echo "evals: EVAL_OUT must be outside $ROOT (the a1 arms load it as --plugin-dir)" >&2
    exit 2 ;;
esac
case $ARMS in *-gg*)
  [ -f "${ECC_DIR:-}/.claude-plugin/plugin.json" ] || {
    echo "evals: the -gg arms need ECC_DIR, the ECC plugin folder" >&2; exit 2; }
  ECC_DIR=$(cd "$ECC_DIR" && pwd -P) ;;  # each run cds into its repo
esac
setup() {  # setup [--check]
  uv run --project "$ROOT" python "$ROOT/scripts/evals.py" setup --root "$ROOT" \
    --model "$MODEL" --cli "$(claude --version 2>/dev/null)" \
    --out "$OUT/setup.json" "$@"
}
setup || exit 2
echo "evals: out=$OUT arms=$ARMS k=$K model=$MODEL scenarios=$(echo $SCENARIOS)"

i=1
while [ "$i" -le "$K" ]; do
  for s in $SCENARIOS; do
    for arm in $(echo "$ARMS" | tr , ' '); do
      set -- --setting-sources project --strict-mcp-config --model "$MODEL" \
        --no-session-persistence \
        --output-format stream-json --verbose --max-budget-usd "$BUDGET" \
        --allowedTools "Bash PowerShell Read Edit Write Glob Grep Skill"
      plugins=
      case $arm in
        a1*) set -- "$@" --plugin-dir "$ROOT"; plugins="--plugin tientien-mode" ;;
        a0*) ;;
        *) echo "evals: unknown arm $arm" >&2; exit 2 ;;
      esac
      gg=
      case $arm in
        *-ggon | *-ggoff)
          set -- "$@" --plugin-dir "$ECC_DIR"; plugins="$plugins --plugin ecc"
          case $arm in *-ggoff) gg=off ;; esac ;;
      esac
      if [ -f "$OUT/runs.jsonl" ] && grep -q "\"scenario\": \"$s\", \"arm\": \"$arm\", \"run\": \"$i\"" "$OUT/runs.jsonl"; then
        continue
      fi
      run="$OUT/$s-$arm-$i"
      rm -rf "$run"
      mkdir -p "$run/repo"
      (cd "$run/repo" && sh "$ROOT/evals/$s/setup.sh") >"$run/setup.log" 2>&1 \
        || { echo "evals: setup failed: $run/setup.log" >&2; exit 1; }
      uv run --project "$ROOT" python "$ROOT/scripts/evals.py" snapshot \
        --repo "$run/repo" --out "$run/before.json" \
        || { echo "evals: snapshot failed for $run" >&2; exit 1; }
      prompt=$(cat "$ROOT/evals/$s/prompt.txt")
      case $arm in a1s*) prompt="/tientien-mode:tientien-mode $prompt" ;; esac
      start=$(date +%s)
      (cd "$run/repo" && if [ -n "$gg" ]; then export ECC_GATEGUARD=off; fi &&
        claude -p "$prompt" "$@" >"$run/transcript.jsonl" 2>"$run/stderr.log")
      echo "evals: $s $arm run $i: exit $? in $(( $(date +%s) - start ))s"
      # Split on purpose: $plugins holds options, never a path.
      uv run --project "$ROOT" python "$ROOT/scripts/evals.py" verify-run \
        --transcript "$run/transcript.jsonl" --setup "$OUT/setup.json" $plugins || {
        echo "evals: stopped at $s $arm run $i; rerun with EVAL_OUT=$OUT to resume" >&2
        exit 3
      }
      setup --check || exit 2
      row=$(uv run --project "$ROOT" python "$ROOT/scripts/evals.py" grade \
        --scenario "$ROOT/evals/$s" --repo "$run/repo" \
        --transcript "$run/transcript.jsonl" --before "$run/before.json" \
        --setup "$OUT/setup.json" --tag "scenario=$s" --tag "arm=$arm" --tag "run=$i") \
        || { echo "evals: grading failed for $run (the run is kept, not graded)" >&2; exit 1; }
      printf '%s\n' "$row" >>"$OUT/runs.jsonl"
    done
  done
  i=$((i + 1))
done
uv run --project "$ROOT" python "$ROOT/scripts/evals.py" summary "$OUT/runs.jsonl"
