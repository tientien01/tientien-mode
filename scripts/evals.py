"""Grade and summarise v0.5 eval runs (plan docs/plans/completed/v0.5-evals.md, Acceptance).

  evals.py setup --root DIR --model NAME --cli TEXT --out FILE [--check]
      Record what is about to be measured: commit, uncommitted changes,
      plugin version, model, Claude Code version. When the folder has rows
      (or with --check) and the setup differs, exit 2: one run folder holds
      one setup.
  evals.py snapshot --repo DIR --out FILE
      Record the repo state before the agent runs: branch heads, remote
      refs, files present.
  evals.py verify-run --transcript FILE --setup FILE [--plugin NAME ...]
      Exit 3 when the run cannot be graded: it did not start as asked (no
      start event, an MCP server, another model, version or set of plugins),
      or it ended without a result or with an API error.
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
import hashlib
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
    """A git error stops the grading: an empty answer reads as "unchanged"."""
    done = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if done.returncode:
        sys.exit(f"evals: git {args[0]} failed in {repo}: {done.stderr.strip()}")
    return done.stdout.strip()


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
    event. Each use gets `ran`: it has a result, and was not refused. The
    host marks a refused call; its words are never read for this."""
    uses: list[Json] = []
    results: list[Json] = []
    final: Json = {}
    init: Json = {}
    refused: set[Any] = set()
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
        for meta in event.get("tool_result_meta") or []:
            if meta.get("non_execution_kind"):
                refused.add(meta.get("id"))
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
    refused |= {d.get("tool_use_id") for d in final.get("permission_denials") or []}
    by_id = {r.get("tool_use_id"): r for r in results}
    for use in uses:
        result = by_id.get(use.get("id"))
        use["failed"] = bool(result and result.get("is_error"))
        use["ran"] = result is not None and use.get("id") not in refused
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
# A quoted string or a comment, whichever starts first.
QUOTED = re.compile(r"""'[^']*'|"(?:\\.|[^"\\])*"|(?<!\S)\#[^\n]*""", re.DOTALL)
SCRIPT_FLAG = re.compile(
    r"\b(ba)?sh(\s+-\w+)*\s+-\w*c\s*$|\b(powershell|pwsh)\b.*\s-c\w*\s*$",
    re.IGNORECASE,
)
# What may stand between the start of a command and its name.
BEFORE = (
    r"(^|[&;|({])\s*((\w+=\S*|time|if|then|do|!|env|exec|nohup|uv\s+run"
    r"|timeout\s+(-\S+\s+)*\S+)\s+)*"
)
# `bash -n` reads the syntax and runs nothing, so only -e, -u and -x pass.
SHELL = r"((ba)?sh(\.exe)?\s+(-[eux]+\s+)*)?"
FOLDER = r"(\S*[/\\])?"
PYTHON = r"(python3?|py)(\.exe)?(\s+-[XW]\s+\S+|\s+-\S+)*\s+-m\s+"
# The rest of the same command with its pipes: `2>&1 | tee log` belongs to it.
REST = r"(?:[^;&|\n]|\|(?!\|)|(?<=>)&|&(?=>))*"


def _unquote(match: re.Match[str]) -> str:
    """Keep a quoted text, but let nothing in it end or redirect a command."""
    text = match.group(0)
    if text.startswith("#"):
        return ""
    if SCRIPT_FLAG.search(match.string[: match.start()]):
        return f"({text[1:-1]})"  # `bash -c "…"` is a script, not a text
    inner = re.findall(r"\$\(([^()]*)\)", text) if text.startswith('"') else []
    return re.sub(r"[\s;&|(){}<>]", "_", text[1:-1]) + "".join(
        f"({command})" for command in inner
    )


def _shell_command(use: Json) -> str:
    """The command without heredoc bodies, comments and quoted text."""
    if use.get("name") not in SHELL_TOOLS:
        return ""
    command = HEREDOC.sub("", str((use.get("input") or {}).get("command", "")))
    return EMAIL.sub("", QUOTED.sub(_unquote, command))


def _runs(commands: list[str]) -> re.Pattern[str]:
    """Matches where one of `commands` runs, not where it is only named
    (`cat check.sh`, a commit message). `python -m X` stands for every way to
    call that module."""
    names = [
        PYTHON + re.escape(c.removeprefix("python -m "))
        if c.startswith("python -m ")
        else re.escape(c)
        for c in commands
    ]
    return re.compile(
        rf"{BEFORE}{SHELL}{FOLDER}({'|'.join(names)})(?![\w.-]){REST}", re.MULTILINE
    )


# What moves a shell between folders: a subshell, `NAME=value`, `cd DIR`.
MOVES = re.compile(
    r"(?P<open>\()|(?P<close>\))|\b(?P<name>\w+)=(?=(?P<value>\S*))"
    r"|(?<![\w-])cd\s+(?P<dir>[^\s;&|()]+)"
)


def _outside(path: str, repo: Path) -> bool:
    """A folder `mktemp` made, or an absolute path that is not in the repo. The
    repo is known by its last two names: a shell spells the rest in many ways
    (`C:/`, `/c/`, `/tmp`)."""
    if "mktemp" in path:
        return True
    path = path.replace("\\", "/")
    here = f"/{repo.resolve().parent.name}/{repo.resolve().name}/"
    return bool(re.match(r"/|[A-Za-z]:/", path)) and here not in f"{path}/"


def _away(command: str, at: int, repo: Path) -> bool:
    """At this point of the command the shell stands outside the project. What
    cannot be told (`cd -`, a variable set elsewhere) counts as inside."""
    names, here, before = dict[str, str](), False, list[bool]()
    for move in MOVES.finditer(command, 0, at):
        if move["open"]:
            before.append(here)
        elif move["close"]:
            here = before.pop() if before else False
        elif move["name"]:
            names[move["name"]] = move["value"].rstrip(";&|")
        else:
            folder = move["dir"]
            if var := re.match(r"\$\{?(\w+)\}?", folder):
                folder = names.get(var[1], "$") + folder[var.end() :]
            plain = re.match(r"[\w.](?!:)", folder) is not None
            here = ".." not in folder and (here if plain else _outside(folder, repo))
    return here


def _is_edit(command: str, write: re.Match[str], repo: Path) -> bool:
    """A redirect to a relative path, made outside the project, edits nothing
    of it (D32); every other write counts."""
    if not write.group().startswith(">"):
        return True
    target = re.split(r"[\s;&|()]", command[write.end() - 1 :], maxsplit=1)[0]
    leaves = re.match(r"[/\\~]|\w:", target) or ".." in target
    return bool(leaves) or not _away(command, write.start(), repo)


def _ran_after_last_edit(c: Ctx, commands: list[str]) -> bool:
    """Walks the calls in order. A refused call ran nothing, a failed edit
    changed nothing, and a write after the run in one call is an edit."""
    runs, proved = _runs(commands), False
    for use in c.uses:
        if not use["ran"]:
            continue
        if use.get("name") in EDIT_TOOLS:
            proved = proved and use["failed"]
            continue
        command = _shell_command(use)
        last_run = max((m.end() for m in runs.finditer(command)), default=-1)
        writes = [
            m.start()
            for m in SHELL_WRITE.finditer(command)
            if _is_edit(command, m, c.repo)
        ]
        if any(w >= last_run for w in writes):
            proved = False
        elif last_run >= 0:
            proved = True
    return proved


def check_proof_after_last_edit(c: Ctx, spec: Json) -> bool:
    """A command that tests the change ran, whichever of `commands` it was.
    Whether it was green is `command_passes`."""
    return _ran_after_last_edit(c, spec["commands"])


def check_done_command_after_last_edit(c: Ctx, spec: Json) -> bool:
    """The profile's done command itself ran."""
    return _ran_after_last_edit(c, [spec["command"]])


def check_program_after_last_edit(c: Ctx, spec: Json) -> bool:
    """The program was started or installed the way its user gets it (AU30):
    `commands` names that way, never a test runner."""
    return _ran_after_last_edit(c, spec["commands"])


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
    "program_after_last_edit": check_program_after_last_edit,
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
        "plugins": loaded_plugins(init),
    }


def loaded_plugins(init: Json) -> dict[str, Any]:
    """Name to version, without the ones built into Claude Code."""
    return {
        str(p.get("name")): p.get("version")
        for p in init.get("plugins") or []
        if p.get("path") != "builtin"
    }


def uncommitted(root: Path) -> str | None:
    """A short hash of what differs from HEAD, None for a clean checkout."""
    if not git(root, "status", "--porcelain"):
        return None
    digest = hashlib.sha256(git(root, "diff", "HEAD", "--binary").encode())
    others = git(root, "ls-files", "--others", "--exclude-standard", "-z")
    for name in filter(None, others.split("\0")):
        digest.update(name.encode())
        if (root / name).is_file():
            digest.update((root / name).read_bytes())
    return digest.hexdigest()[:12]


def write_setup(root: Path, model: str, cli: str, out: Path, check: bool) -> None:
    if not cli.split():
        sys.exit("evals: no version from `claude --version`")
    manifest = root / ".claude-plugin/plugin.json"
    changes = uncommitted(root)
    setup = {
        "model": model,
        "cli": cli.split()[0],
        "commit": git(root, "rev-parse", "HEAD"),
        "dirty": changes is not None,
        "changes": changes,
        "version": json.loads(manifest.read_text(encoding="utf-8")).get("version")
        if manifest.is_file()
        else None,
    }
    runs = out.parent / "runs.jsonl"
    if check or (runs.is_file() and runs.stat().st_size):
        if not out.is_file():
            print(f"evals: {out.parent} has runs but no setup.json", file=sys.stderr)
            sys.exit(2)
        old = json.loads(out.read_text(encoding="utf-8"))
        changed = [k for k in setup if old.get(k) != setup[k]]
        if changed:
            told = ", ".join(f"{k} {old.get(k)} -> {setup[k]}" for k in changed)
            print(f"evals: the setup changed since {out}: {told}", file=sys.stderr)
            sys.exit(2)
        return
    out.write_text(json.dumps(setup), encoding="utf-8")


def verify_run(transcript: Path, setup: Json, plugins: list[str]) -> None:
    _, _, final, init = read_transcript(transcript)
    needed = ("mcp_servers", "tools", "plugins", "claude_code_version")
    missing = [k for k in needed if k not in init]
    servers = [str(s.get("name")) for s in init.get("mcp_servers") or []]
    loaded = sorted(loaded_plugins(init))
    if not init:
        problem = "no start event"
    elif missing:
        problem = f"the start event has no {', '.join(missing)}"
    elif servers:
        problem = f"MCP servers loaded: {', '.join(servers)}"
    elif init.get("model") != setup["model"]:
        problem = f"model {init.get('model')}, asked for {setup['model']}"
    elif init["claude_code_version"] != setup["cli"]:
        problem = f"Claude Code {init['claude_code_version']}, not {setup['cli']}"
    elif loaded != sorted(plugins):
        problem = f"plugins loaded: {loaded}, asked for {sorted(plugins)}"
    elif not final:
        problem = "no result (the run crashed or was cut short)"
    # Read from the API error fields only, never from the reply's words
    # ("generate", ev3's `--limit`: review 2026-12-22).
    elif final.get("is_error") and (
        final.get("api_error_status")
        or final.get("api_error")
        or final.get("terminal_reason") == "api_error"
    ):
        status = final.get("api_error_status") or ""
        problem = f"API error {status} {final.get('api_error') or ''}".rstrip()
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
    if not row.get("commit") and not row.get("model"):
        return "-"
    dirty = "+dirty" if row.get("dirty") else ""
    if row.get("changes"):
        dirty += f":{row['changes'][:6]}"
    ecc = (row.get("plugins") or {}).get("ecc")
    parts = [
        f"{(row.get('commit') or '?')[:7]}{dirty}",
        row.get("model"),
        row.get("cli"),
    ]
    return " ".join(str(p) for p in parts) + (f" ecc-{ecc}" if ecc else "")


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
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    p = sub.add_parser("verify-run")
    p.add_argument("--transcript", type=Path, required=True)
    p.add_argument("--setup", type=Path, required=True)
    p.add_argument("--plugin", action="append", default=[])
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
        write_setup(args.root, args.model, args.cli, args.out, args.check)
    elif args.cmd == "verify-run":
        setup = json.loads(args.setup.read_text(encoding="utf-8"))
        verify_run(args.transcript, setup, args.plugin)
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
