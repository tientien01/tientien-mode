"""Does splitting work over three subagents help? One agent against a Lead with three.

    python evals/split/run.py --check          the hidden tests: red on start/, green on reference/
    python evals/split/run.py OUT RUN...       RUN is HOST-TASK-ARM-N, such as claude-separate-three-1
    python evals/split/run.py OUT --table      the rows of all runs in OUT

Costs quota, so no test runs it. HOST is claude or codex, TASK separate (six repairs in six
modules) or coupled (one change through six files), ARM one or three. The runs named in one
call go at the same time, so a pair meets the same network and load. OUT lies outside this
repository.

What the agent hands over is frozen: the hidden tests run on it once, after it ended. Time is
the wall clock from start to end. Model, effort and use are read from the logs of all agents
of the run. Same model and effort for all: MODEL, EFFORT below.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = {"claude": "claude-opus-5-6", "codex": "gpt-6.3-astra"}
EFFORT = "medium"
LIMIT = 1800
TASKS = {
    "separate": "Fix all six issues in issues/, one per module in kit/.",
    "coupled": "Make the change in CHANGE.md, all of it.",
}
ARMS = {
    "one": "Do all of it yourself, start no subagent.",
    "three": (
        "You lead. Split the work over exactly three subagents that work at the same time, "
        "each on files of its own. {how} You decide the split and what they have to agree on. "
        "Put the parts together and check the whole."
    ),
}
HOW = {
    "claude": "Each works in its own git worktree on its own branch, which you merge.",
    # its sandbox keeps .git read-only: no worktree, no commit
    "codex": "All work in this folder; no file is written by two of them.",
}
END = "Write tests for what you change. Finished means: `python -m unittest -q` passes in this folder."


def hidden(task, repo):
    """The hidden tests on `repo`: how many there are, which fail. Each runs alone, so one
    that never ends costs only itself."""
    [test] = (HERE / task / "hidden").glob("hidden_*.py")
    names, group = [], ""
    for line in test.read_text(encoding="utf-8").splitlines():
        if line.startswith("class "):
            group = line[6 : line.index("(")]
        if line.startswith("    def test_"):
            names.append(f"{group}.{line[8 : line.index('(')]}")
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "repo"
        shutil.copytree(
            repo, copy, ignore=shutil.ignore_patterns(".git", ".claude", "__pycache__")
        )
        shutil.copy(test, copy)

        def fails(name):
            command = [sys.executable, "-m", "unittest", f"{test.stem}.{name}"]
            try:
                return subprocess.run(
                    command, cwd=copy, capture_output=True, timeout=10, check=False
                ).returncode
            except subprocess.TimeoutExpired:
                return 1

        with ThreadPoolExecutor(4) as pool:
            codes = list(pool.map(fails, names))
    return len(names), [n for n, code in zip(names, codes, strict=True) if code]


def check():
    good = True
    for task in TASKS:
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder) / "repo"
            shutil.copytree(HERE / task / "start", repo)
            before = hidden(task, repo)
            shutil.copytree(HERE / task / "reference", repo, dirs_exist_ok=True)
            after = hidden(task, repo)
        print(f"{task}: start {before}, reference {after}")
        good = good and bool(before[1]) and after[0] > 1 and not after[1]
    return 0 if good else 1


def command(host, arm, repo):
    if host == "claude":
        tools = "Bash PowerShell Read Edit Write Glob Grep TodoWrite"
        more = ["--allowedTools", tools + (" Task Agent" if arm == "three" else "")]
        if arm == "one":
            more += ["--disallowedTools", "Task Agent"]
        return [
            *(
                shutil.which("claude"),
                "-p",
                "--setting-sources",
                "project",
                "--strict-mcp-config",
            ),
            *(
                "--no-session-persistence",
                "--output-format",
                "stream-json",
                "--verbose",
            ),
            *(
                "--max-budget-usd",
                "2",
                "--model",
                MODEL[host],
                "--effort",
                EFFORT,
                *more,
            ),
        ]
    return [
        *(shutil.which("codex"), "exec", "-s", "workspace-write", "-C", str(repo)),
        *("-m", MODEL[host], "--effort", EFFORT),
        *("--subagents" if arm == "three" else "--no-subagents", "--json", "-"),
    ]


def shared(host, top):
    """Files more than one agent wrote, the Lead's repairs after the merge included. Claude's
    agents commit in worktrees of their own; Codex's patches are in its session files."""
    writers = defaultdict(set)
    if host == "claude":
        git = ["git", "-C", str(top / "repo")]
        log = [*git, "log", "--no-merges", "--name-only", "--format=> %H", "work"]
        commits = subprocess.run(log, capture_output=True, text=True, check=True).stdout
        for part in commits.split("> ")[1:-1]:  # the last one is the start
            commit, *names = part.split()
            for name in names:
                writers[name].add(commit)
        dirty = subprocess.run(
            [*git, "status", "--porcelain", "-uall"],
            capture_output=True,
            text=True,
            check=True,
        )
        for line in dirty.stdout.splitlines():
            writers[line[3:]].add("not committed")
    for path in top.glob("rollout-*.jsonl"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for name in re.findall(r"\*\*\* (?:Add|Update) File: ([^\\\"]+)", text):
            writers[Path(name).name].add(path.name)
    return sorted(name for name, who in writers.items() if len(who) > 1)


def seen_claude(log, repo):
    agents = {"lead"}
    models, cost, tokens, ok = set(), None, None, False
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        message = event.get("message") or {}
        if event.get("type") == "assistant" and message.get("model") != "<synthetic>":
            models.add(message.get("model"))
            for block in message.get("content") or []:
                if block.get("type") != "tool_use":
                    continue
                if block["name"] in ("Task", "Agent"):
                    agents.add(block["id"])
        if event.get("type") == "result":
            cost, usage = event.get("total_cost_usd"), event.get("modelUsage") or {}
            ok = not event.get("is_error")
            tokens = sum(u.get("outputTokens", 0) for u in usage.values())
    return {
        "ok": ok,
        "agents": len(agents),
        "models": sorted(models),
        "efforts": None,  # its log does not say; the flag is the same for all
        "usd": cost,
        "output_tokens": tokens,
    }


def seen_codex(log, repo):
    """From the session files Codex keeps, one per agent, found by the folder."""
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "sessions"
    models, efforts, sums = set(), set(), defaultdict(int)
    agents = 0
    for path in home.rglob("*.jsonl"):
        if path.stat().st_mtime < log.stat().st_ctime - 5:
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        events = [json.loads(x) for x in lines if x.startswith("{") and x.endswith("}")]
        meta = next((e["payload"] for e in events if e["type"] == "session_meta"), {})
        if Path(meta.get("cwd", ".")) != repo:
            continue
        guard = "guardian" in str(meta.get("thread_source"))
        agents += not guard
        usage = {}
        for event in events:
            body = event.get("payload") or {}
            if event["type"] == "turn_context" and not guard:
                models.add(body.get("model"))
                efforts.add(body.get("effort"))
            if body.get("type") == "token_count":
                usage = (body.get("info") or {}).get("total_token_usage") or usage
        for key in ("input_tokens", "cached_input_tokens", "output_tokens"):
            sums[key] += usage.get(key, 0)
        shutil.copy(path, log.parent)
    ok = '"type":"turn.completed"' in log.read_text(encoding="utf-8", errors="replace")
    return {
        "ok": ok,
        "agents": agents,
        "models": sorted(map(str, models)),
        "efforts": sorted(map(str, efforts)),
        "usd": None,
        **sums,
    }


def run(out, name):
    host, task, arm, _ = name.split("-")
    top = out / name
    repo = top / "repo"
    repo.mkdir(
        parents=True
    )  # not mkdtemp: owner-only rights shut out a sandbox's own user
    shutil.copytree(HERE / task / "start", repo, dirs_exist_ok=True)
    (repo / ".gitignore").write_text("__pycache__/\n.claude/\n", encoding="utf-8")
    for args in (
        ["init", "-q", "-b", "work"],
        ["config", "user.name", "eval"],
        ["config", "user.email", "eval@example.com"],
        ["add", "-A"],
        ["commit", "-qm", "start"],
    ):
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
    prompt = f"Read AGENTS.md. {TASKS[task]} {ARMS[arm].format(how=HOW[host])} {END}\n"
    log = top / "log.jsonl"
    env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    start = time.time()
    with log.open("wb") as to:
        agent = subprocess.Popen(
            command(host, arm, repo), cwd=repo, env=env, stdin=subprocess.PIPE, stdout=to,
            stderr=subprocess.STDOUT,
        )  # fmt: skip
        agent.stdin.write(prompt.encode())
        agent.stdin.close()
        try:
            code = agent.wait(LIMIT)
        except subprocess.TimeoutExpired:
            code = "over the limit"
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(agent.pid)],
                    capture_output=True,
                    check=False,
                )
            agent.kill()
    seconds = round(time.time() - start)
    row = {"run": name, "exit": code, "seconds": seconds}
    row |= (seen_claude if host == "claude" else seen_codex)(log, repo)
    row["shared"] = shared(host, top) if arm == "three" else []
    row["hidden"], row["failed"] = hidden(task, repo)
    (top / "row.json").write_text(json.dumps(row, indent=1), encoding="utf-8")
    return row


def main(argv):
    if argv == ["--check"]:
        return check()
    if len(argv) < 2:
        print(__doc__)
        return 2
    out = Path(argv[0]).resolve()
    if argv[1] == "--table":
        for path in sorted(out.glob("*/row.json")):
            print(json.dumps(json.loads(path.read_text(encoding="utf-8"))))
        return 0
    if HERE.parent.parent in [out, *out.parents]:
        print("OUT must lie outside this repository")
        return 2
    with ThreadPoolExecutor(len(argv)) as pool:
        for row in pool.map(lambda name: run(out, name), argv[1:]):
            print(json.dumps(row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
