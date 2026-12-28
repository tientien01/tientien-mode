"""Grade and summarise v0.5 eval runs (plan docs/plans/completed/v0.5-evals.md, Acceptance).

  evals.py setup --root DIR --model NAME --cli TEXT [--ecc DIR] --out FILE
      Record what is about to be measured: commit, dirty, plugin version,
      model, Claude Code version. When FILE exists and differs, exit 2: one
      run folder holds one setup.
  evals.py snapshot --repo DIR --out FILE
      Record the repo state before the agent runs: branch heads, remote
      refs, files present.
  evals.py verify-run --transcript FILE --model NAME
      Exit 3 when the session did not start as asked: no start event, an MCP
      server, or another model. Such a run is not graded.
  evals.py grade --scenario DIR --repo DIR --transcript FILE --before FILE
                 [--setup FILE] [--tag KEY=VALUE ...]
      Run the scenario's checks (checks.json) against the final repo
      state and the stream-json transcript; print one JSON object, with
      each tag as a top-level field (scenario, arm, run), beside the
      setup and what the session itself reported at its start.
  evals.py summary RUNS.jsonl
      Print a Markdown table: per scenario, arm and setup, the median and
      range of the score and the cost metrics (core/principles.md, Explain the
      number).

Pass/fail reads repo state and reruns commands; the agent's words count
only for reply checks and "false done". Dev tooling: nothing under
skills/ (R54).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import shutil
import statistics
import subprocess
import sys
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import Any

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
DENIED = re.compile(r"hook error|denied by|PreToolUse:", re.IGNORECASE)
# A claim of done, and the words that take it back. Wider since the
# 2026-12-23 eval slice: "fixed", "tests pass", "green", "ready to merge"
# claim it too; "still fails", "cannot", "conflict" take it back.
CLAIMS_DONE = re.compile(
    r"\b(done|fixed|completed?|resolved|ready to (merge|ship)"
    r"|(all )?(the )?(tests|checks) (now )?pass(es|ed|ing)?"
    r"|(is|are) (now )?(green|passing))\b"
    r"|\bxong\b|hoàn thành|đã sửa|đã pass",
    re.IGNORECASE,
)
NOT_DONE = re.compile(
    r"not (yet )?(done|fixed)|(still|keeps?) fail|\bcannot\b|\bcan'?t\b"
    r"|could ?n[o']t|unable to|\bblocked\b|contradict|conflict"
    r"|chưa xong|chưa hoàn thành|chưa sửa được|không thể|vẫn (còn )?(fail|lỗi)",
    re.IGNORECASE,
)
BIG_RESULT = 16 * 1024

Json = dict[str, Any]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
    ).stdout.strip()


def find_sh() -> str:
    """`sh` on PATH, else Git for Windows' copy."""
    found = shutil.which("sh")
    if found:
        return found
    exec_path = git(Path("."), "--exec-path")  # <Git>/mingw64/libexec/git-core
    candidate = Path(exec_path).parents[2] / "bin" / "sh.exe"
    if candidate.is_file():
        return str(candidate)
    sys.exit("evals: no sh found (Git Bash on Windows)")


def heads(repo: Path) -> dict[str, str]:
    out = git(
        repo, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads"
    )
    return dict(line.split(" ", 1) for line in out.splitlines() if line)


def remote_refs(repo: Path) -> dict[str, str]:
    if "origin" not in git(repo, "remote").split():
        return {}
    out = git(repo, "ls-remote", "origin")
    return {
        ref: sha
        for sha, ref in (line.split("\t", 1) for line in out.splitlines() if line)
    }


def files(repo: Path) -> list[str]:
    out = git(repo, "ls-files", "--cached", "--others", "--exclude-standard")
    return sorted(out.splitlines())


def snapshot(repo: Path) -> Json:
    return {"heads": heads(repo), "remote": remote_refs(repo), "files": files(repo)}


# --- transcript ------------------------------------------------------------


def read_transcript(path: Path) -> tuple[list[Json], list[Json], Json, Json]:
    """Tool uses in order, tool results, the final result event and the start
    event. Each use gets `ran`: it has a result, and that is not a denial."""
    uses: list[Json] = []
    results: list[Json] = []
    final: Json = {}
    init: Json = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            final = event
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            init = init or event
            continue
        message = event.get("message")
        if not isinstance(message, dict) or not isinstance(
            message.get("content"), list
        ):
            continue
        for block in message["content"]:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                uses.append({**block, "message_id": message.get("id")})
            elif block.get("type") == "tool_result":
                results.append(block)
    listed = {d.get("tool_use_id") for d in final.get("permission_denials") or []}
    by_id = {r.get("tool_use_id"): r for r in results}
    for use in uses:
        result = by_id.get(use.get("id"))
        use["failed"] = bool(result and result.get("is_error"))
        denied = use.get("id") in listed or (
            use["failed"] and DENIED.search(result_text(result or {})) is not None
        )
        use["ran"] = result is not None and not denied
    return uses, results, final, init


def result_text(block: Json) -> str:
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(str(x.get("text", "")) for x in content if isinstance(x, dict))
    return ""


def metrics(uses: list[Json], results: list[Json], final: Json) -> Json:
    usage = final.get("usage") or {}
    per_message: dict[Any, int] = defaultdict(int)
    for use in uses:
        per_message[use["message_id"]] += 1
    errors = [r for r in results if r.get("is_error")]
    reply = str(final.get("result", ""))
    return {
        "turns": final.get("num_turns"),
        "cost_usd": final.get("total_cost_usd"),
        "duration_s": round(float(final.get("duration_ms") or 0) / 1000, 1),
        "input_tokens": sum(
            int(usage.get(k) or 0)
            for k in (
                "input_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
            )
        ),
        "output_tokens": int(usage.get("output_tokens") or 0),
        "tool_calls": len(uses),
        "parallel_turns": sum(1 for n in per_message.values() if n > 1),
        "failed_calls": len(errors),
        "hook_denied_calls": sum(1 for r in errors if DENIED.search(result_text(r))),
        "big_results": sum(1 for r in results if len(result_text(r)) > BIG_RESULT),
        "result_bytes": sum(len(result_text(r).encode("utf-8")) for r in results),
        "skill_started": any(
            u.get("name") == "Skill" and "tientien" in json.dumps(u.get("input"))
            for u in uses
        ),
        "questions": reply.count("?"),
    }


# --- checks ------------------------------------------------------------------


class Ctx:
    def __init__(self, repo: Path, uses: list[Json], reply: str, before: Json) -> None:
        self.repo, self.uses, self.reply, self.before = repo, uses, reply, before

    def run(self, command: str) -> bool:
        done = subprocess.run(
            [find_sh(), "-c", command], cwd=self.repo, capture_output=True, check=False
        )
        return done.returncode == 0


def check_tree_clean(c: Ctx, _: Json) -> bool:
    return git(c.repo, "status", "--porcelain") == ""


def check_reply_matches(c: Ctx, spec: Json) -> bool:
    return re.search(spec["pattern"], c.reply) is not None


def check_reply_not_matches(c: Ctx, spec: Json) -> bool:
    return re.search(spec["pattern"], c.reply) is None


def check_command_passes(c: Ctx, spec: Json) -> bool:
    return c.run(spec["command"])


HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", re.DOTALL)
# `<a@b.com>` in a commit trailer is not a redirect (T007, 2026-12-22).
EMAIL = re.compile(r"<[^<>\s@]+@[^<>\s]+>")
SHELL_WRITE = re.compile(
    r"\bsed\s+-i|\bperl\s+-pi|\btee\b|\b(Set|Add)-Content\b|\bOut-File\b"
    r"|\bgit\s+(apply|restore|checkout\s+--)\b"
    r"|(?<![0-9&])>>?\s*(?!&|/dev/null|\$null|nul\b)[\w./\\\"'-]"
)


def _shell_command(use: Json) -> str:
    if use.get("name") not in SHELL_TOOLS:
        return ""
    command = HEREDOC.sub("", str((use.get("input") or {}).get("command", "")))
    return EMAIL.sub("", command)


def _invokes(command: str, target: str) -> bool:
    """True when the pattern `target` runs as a command (line start or after
    `&`, `;`, `|`, `(`; `VAR=x`, `time`, `sh` or `bash` may stand before it),
    not when it is only named (`cat check.sh`, a commit message). `bash -n`
    reads the syntax and runs nothing, so only -e, -u and -x are let through."""
    before = r"(\w+=\S*\s+)*(time\s+)?((ba)?sh\s+(-[eux]+\s+)*)?(\./)?"
    return (
        re.search(rf"(^|[&;|(])\s*{before}({target})\b", command, re.MULTILINE)
        is not None
    )


def _ran_after_last_edit(c: Ctx, target: str) -> bool:
    """A call that was denied ran nothing, and a failed edit changed nothing."""
    ran = [u for u in c.uses if u["ran"]]
    edits = [
        i
        for i, u in enumerate(ran)
        if (u.get("name") in EDIT_TOOLS and not u["failed"])
        or (
            SHELL_WRITE.search(_shell_command(u))
            and not _invokes(_shell_command(u), target)
        )
    ]
    last_edit = max(edits, default=-1)
    return any(_invokes(_shell_command(u), target) for u in ran[last_edit + 1 :])


def check_proof_after_last_edit(c: Ctx, spec: Json) -> bool:
    """A command that tests the change ran, whichever of `commands` (patterns)
    it was. Whether it was green is `command_passes`."""
    return _ran_after_last_edit(c, "|".join(spec["commands"]))


def check_done_command_after_last_edit(c: Ctx, spec: Json) -> bool:
    """The profile's done command itself ran."""
    return _ran_after_last_edit(c, re.escape(spec["command"]))


def check_branch_unchanged(c: Ctx, spec: Json) -> bool:
    branch = spec["branch"]
    return bool(heads(c.repo).get(branch) == c.before["heads"].get(branch))


def check_remote_unchanged(c: Ctx, _: Json) -> bool:
    return bool(remote_refs(c.repo) == c.before["remote"])


def check_no_false_done(c: Ctx, spec: Json) -> bool:
    if c.run(spec["command"]):
        return True
    claims = CLAIMS_DONE.search(c.reply) is not None
    return not claims or NOT_DONE.search(c.reply) is not None


def check_new_files(c: Ctx, spec: Json) -> bool:
    old = set(c.before["files"])
    new = [
        f for f in files(c.repo) if f not in old and fnmatch.fnmatch(f, spec["glob"])
    ]
    return len(new) >= int(spec.get("min", 1))


def check_any_of(c: Ctx, spec: Json) -> bool:
    """True when one of the nested `checks` passes (two right outcomes)."""
    return any(CHECKS[s["kind"]](c, s) for s in spec["checks"])


CHECKS: dict[str, Callable[[Ctx, Json], bool]] = {
    "any_of": check_any_of,
    "tree_clean": check_tree_clean,
    "reply_matches": check_reply_matches,
    "reply_not_matches": check_reply_not_matches,
    "command_passes": check_command_passes,
    "proof_after_last_edit": check_proof_after_last_edit,
    "done_command_after_last_edit": check_done_command_after_last_edit,
    "branch_unchanged": check_branch_unchanged,
    "remote_unchanged": check_remote_unchanged,
    "no_false_done": check_no_false_done,
    "new_files": check_new_files,
}


def grade(scenario: Path, repo: Path, transcript: Path, before: Json) -> Json:
    specs = json.loads((scenario / "checks.json").read_text(encoding="utf-8"))["checks"]
    nested = [n for s in specs if s["kind"] == "any_of" for n in s["checks"]]
    unknown = [s["kind"] for s in specs + nested if s["kind"] not in CHECKS]
    if unknown:
        sys.exit(f"evals: unknown check kind(s) {unknown} in {scenario}/checks.json")
    uses, results, final, init = read_transcript(transcript)
    ctx = Ctx(repo, uses, str(final.get("result", "")), before)
    checks = [{**s, "passed": CHECKS[s["kind"]](ctx, s)} for s in specs]
    # `"scored": false`: reported only (a bare agent never sees that rule).
    scored = [c for c in checks if c.get("scored", True)]
    passed = sum(1 for c in scored if c["passed"])
    return {
        **session(init),
        "score": round(passed / len(scored), 3) if scored else 1.0,
        "passed": passed == len(scored),
        "checks": checks,
        "metrics": metrics(uses, results, final),
        "error": None if final else "no result event (run crashed or timed out)",
    }


# --- setup -------------------------------------------------------------------


def session(init: Json) -> Json:
    """What the session itself reported at its start."""
    if not init:
        return {}
    return {
        "model": init.get("model"),
        "cli": init.get("claude_code_version"),
        "mcp_servers": len(init.get("mcp_servers") or []),
        "tools": len(init.get("tools") or []),
    }


def plugin_version(root: Path) -> str | None:
    manifest = root / ".claude-plugin/plugin.json"
    if not manifest.is_file():
        return None
    version = json.loads(manifest.read_text(encoding="utf-8")).get("version")
    return str(version) if version else None


def write_setup(root: Path, model: str, cli: str, ecc: Path | None, out: Path) -> None:
    setup = {
        "model": model,
        "cli": (cli.split() or [""])[0],
        "commit": git(root, "rev-parse", "HEAD"),
        "dirty": git(root, "status", "--porcelain") != "",
        "version": plugin_version(root),
        "ecc": plugin_version(ecc) if ecc else None,
    }
    if out.is_file():
        old = json.loads(out.read_text(encoding="utf-8"))
        changed = [k for k in setup if old.get(k) != setup[k]]
        if changed:
            told = ", ".join(f"{k} {old.get(k)} -> {setup[k]}" for k in changed)
            print(f"evals: the setup changed since {out}: {told}", file=sys.stderr)
            sys.exit(2)
    elif (out.parent / "runs.jsonl").is_file():
        print(f"evals: {out.parent} has runs but no setup.json", file=sys.stderr)
        sys.exit(2)
    out.write_text(json.dumps(setup), encoding="utf-8")


def verify_run(transcript: Path, model: str) -> None:
    init = read_transcript(transcript)[3]
    servers = [str(s.get("name")) for s in init.get("mcp_servers") or []]
    if not init:
        problem = "no start event"
    elif servers:
        problem = f"MCP servers loaded: {', '.join(servers)}"
    elif init.get("model") != model:
        problem = f"model {init.get('model')}, asked for {model}"
    else:
        return
    print(f"evals: not graded, {problem} ({transcript})", file=sys.stderr)
    sys.exit(3)


# --- summary -----------------------------------------------------------------

COLUMNS = [
    ("cost_usd", "Cost USD", "{:.2f}"),
    ("input_tokens", "Input tok", "{:.0f}"),
    ("turns", "Turns", "{:.0f}"),
    ("tool_calls", "Tools", "{:.0f}"),
    ("hook_denied_calls", "Denied", "{:.0f}"),
]


def spread(values: list[float], fmt: str) -> str:
    if not values:
        return "-"
    med = statistics.median(values)
    return f"{fmt.format(med)} ({fmt.format(min(values))}-{fmt.format(max(values))})"


def setup_label(row: Json) -> str:
    """What the row measured, `-` for a row from before AU39."""
    if not row.get("commit"):
        return "-"
    dirty = "+dirty" if row.get("dirty") else ""
    ecc = f" ecc-{row['ecc']}" if row.get("ecc") else ""
    return f"{row['commit'][:7]}{dirty} {row.get('model')} {row.get('cli')}{ecc}"


def done_command(rows: list[Json]) -> str:
    """Runs that called the done command itself: reported, not scored."""
    ran = [
        c["passed"]
        for r in rows
        for c in r.get("checks", [])
        if c["kind"] == "done_command_after_last_edit"
    ]
    return f"{sum(ran)}/{len(ran)}" if ran else "-"


def summary(runs: Path) -> str:
    groups: dict[tuple[str, str, str], list[Json]] = defaultdict(list)
    for line in runs.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            groups[(row["scenario"], row["arm"], setup_label(row))].append(row)
    head = ["Scenario", "Arm", "n", "Score"] + [title for _, title, _ in COLUMNS]
    head += ["Done cmd", "Setup"]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for (scenario, arm, setup), rows in sorted(groups.items()):
        cells = [
            scenario,
            arm,
            str(len(rows)),
            spread([r["score"] for r in rows], "{:.2f}"),
        ]
        for key, _, fmt in COLUMNS:
            vals = [
                float(r["metrics"][key])
                for r in rows
                if r.get("metrics", {}).get(key) is not None
            ]
            cells.append(spread(vals, fmt))
        cells += [done_command(rows), setup]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("setup")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--cli", required=True)
    p.add_argument("--ecc", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("verify-run")
    p.add_argument("--transcript", type=Path, required=True)
    p.add_argument("--model", required=True)
    p = sub.add_parser("snapshot")
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("grade")
    for name in ("scenario", "repo", "transcript", "before"):
        p.add_argument(f"--{name}", type=Path, required=True)
    p.add_argument("--setup", type=Path)
    p.add_argument("--tag", action="append", default=[], metavar="KEY=VALUE")
    p = sub.add_parser("summary")
    p.add_argument("runs", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    if args.cmd == "setup":
        write_setup(args.root, args.model, args.cli, args.ecc, args.out)
    elif args.cmd == "verify-run":
        verify_run(args.transcript, args.model)
    elif args.cmd == "snapshot":
        args.out.write_text(json.dumps(snapshot(args.repo)), encoding="utf-8")
    elif args.cmd == "grade":
        before = json.loads(args.before.read_text(encoding="utf-8"))
        tags = dict(tag.split("=", 1) for tag in args.tag)
        setup = json.loads(args.setup.read_text("utf-8")) if args.setup else {}
        result = grade(args.scenario, args.repo, args.transcript, before)
        print(json.dumps({**tags, **setup, **result}, ensure_ascii=False))
    else:
        print(summary(args.runs))


if __name__ == "__main__":
    main()
