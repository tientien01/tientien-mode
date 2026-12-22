"""Tool-call metrics and waste detectors over Claude Code transcripts, for the
harness-improvement playbook step 1 (plan harness-improvement-v2, HI1, HI7).

Dev tooling for this repo, like doctor.py; users' agents read and count by
hand (SPEC R54). Reads only the transcript folder it is given.

    uv run python scripts/tool_metrics.py <folder-or-file.jsonl> ... [--json]

Counting rules: one API response spans several JSONL lines, so usage is
counted once per (message id, request id); a re-read is a Read of a path
already read with no Edit, Write or MultiEdit of it between (shell edits are
missed: a heuristic, P14); a repeated failure is the same tool with the same
input failing again in the same session; a repeated hook denial is counted
apart, since a hook may deny a first touch by design.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from evals import BIG_RESULT, DENIED, EDIT_TOOLS, result_text

Json = dict[str, Any]
CACHE_REBUILD = 0.5  # a request writing over half its context to cache again
DONE_COMMAND = "scripts/check.sh"


def events(path: Path) -> list[Json]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            out.append(event)
    return out


def blocks(event: Json) -> list[Json]:
    message = event.get("message")
    if not isinstance(message, dict) or not isinstance(message.get("content"), list):
        return []
    return [b for b in message["content"] if isinstance(b, dict)]


def session_metrics(rows: list[Json]) -> Json:
    """HI1 metrics and HI7 detectors for one session, in transcript order."""
    uses: dict[str, Json] = {}
    use_msg: dict[str, str] = {}
    requests: dict[tuple[str, str], int] = {}  # response -> input-side tokens
    rebuilds = 0
    results: list[tuple[int, Json]] = []  # (request index when seen, result)
    for event in rows:
        message = event.get("message")
        if event.get("type") == "assistant" and isinstance(message, dict):
            key = (str(message.get("id")), str(event.get("requestId")))
            usage = message.get("usage") or {}
            if key not in requests:
                written = int(usage.get("cache_creation_input_tokens") or 0)
                total = written + sum(
                    int(usage.get(k) or 0)
                    for k in ("input_tokens", "cache_read_input_tokens")
                )
                requests[key] = total
                if total and written / total > CACHE_REBUILD:
                    rebuilds += 1
        for block in blocks(event):
            if block.get("type") == "tool_use":
                uses[str(block.get("id"))] = block
                use_msg[str(block.get("id"))] = str((message or {}).get("id"))
            elif block.get("type") == "tool_result":
                results.append((len(requests), block))

    total_requests = len(requests)
    per_turn = Counter(use_msg.values())
    failed = [r for _, r in results if r.get("is_error")]
    denied = [r for r in failed if DENIED.search(result_text(r))]
    by_tool: Counter[str] = Counter()
    repeats: Counter[tuple[str, str]] = Counter()
    denied_repeats: Counter[tuple[str, str]] = Counter()
    for r in failed:
        use = uses.get(str(r.get("tool_use_id")), {})
        name = str(use.get("name", "?"))
        by_tool[name] += 1
        key = (name, json.dumps(use.get("input"), sort_keys=True))
        # a hook that denies a first touch and passes the retry is by design
        (denied_repeats if DENIED.search(result_text(r)) else repeats)[key] += 1
    done_failures = sum(
        1
        for r in failed
        if DONE_COMMAND in json.dumps(uses.get(str(r.get("tool_use_id")), {}))
    )

    carried: Counter[str] = Counter()
    for seen_at, r in results:
        name = str(uses.get(str(r.get("tool_use_id")), {}).get("name", "?"))
        carried[name] += len(result_text(r)) // 4 * max(0, total_requests - seen_at)

    rereads = 0
    state: dict[str, str] = {}
    for use in uses.values():
        path = str((use.get("input") or {}).get("file_path", ""))
        if not path:
            continue
        if use.get("name") == "Read":
            rereads += state.get(path) == "read"
            state[path] = "read"
        elif use.get("name") in EDIT_TOOLS:
            state[path] = "edit"

    sent = sum(requests.values())
    peak = max(requests.values(), default=0)
    return {
        "model_turns": total_requests,
        "tool_calls": len(uses),
        "turns_with_tools": len(per_turn),
        "multi_call_turns": sum(1 for n in per_turn.values() if n > 1),
        "failed_calls": len(failed),
        "failed_by_tool": dict(by_tool.most_common()),
        "hook_denied_calls": len(denied),
        "big_results": sum(1 for _, r in results if len(result_text(r)) > BIG_RESULT),
        "rereads": rereads,
        "done_failures": done_failures,
        "repeated_failures": sum(1 for n in repeats.values() if n >= 2),
        "repeated_denials": sum(1 for n in denied_repeats.values() if n >= 2),
        "carried_tokens_by_tool": dict(carried.most_common(5)),
        "resend_ratio": round(sent / peak, 1) if peak else 0.0,
        "cache_rebuilds": rebuilds,
    }


def transcripts(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for p in paths:
        found += sorted(p.glob("*.jsonl")) if p.is_dir() else [p]
    return found


def report(per_session: list[Json]) -> Json:
    """Totals, and per metric the sessions where it is off (HI1: a metric is
    a lesson only when it is off in two or more sessions)."""
    keys = ["model_turns", "tool_calls", "turns_with_tools", "multi_call_turns"]
    keys += ["failed_calls", "hook_denied_calls", "big_results", "rereads"]
    keys += ["done_failures", "repeated_failures", "repeated_denials"]
    keys += ["cache_rebuilds"]
    totals = {k: sum(int(s[k]) for s in per_session) for k in keys}
    off = {
        k: sum(1 for s in per_session if int(s[k]) > 0)
        for k in (
            "repeated_failures",
            "repeated_denials",
            "rereads",
            "big_results",
            "hook_denied_calls",
        )
    }
    return {"sessions": len(per_session), "totals": totals, "sessions_off": off}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="one JSON object")
    args = parser.parse_args(argv)
    sessions = [session_metrics(events(p)) for p in transcripts(args.paths)]
    sessions = [s for s in sessions if s["tool_calls"]]
    out = report(sessions)
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"sessions with tool calls: {out['sessions']}")
        for k, v in out["totals"].items():
            print(f"{k}: {v}")
        for k, v in out["sessions_off"].items():
            print(f"sessions with {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
