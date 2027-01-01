"""Does a new text make a reply easier to follow? The old text against the new one.

    python evals/replies/run.py --check          builds both sides; nothing of the trial is in them
    python evals/replies/run.py OUT RUN...       RUN is CASE-SIDE-N, such as ev25-new-1
    python evals/replies/run.py OUT --judge      a fresh reader and a scorer for each run in OUT
    python evals/replies/run.py OUT --table      the rows

Costs quota (all but --check and --table), so no test runs it. OUT lies outside this repository.

Both sides start from BASE, which holds neither the new text nor the questions: its history
alone is fetched, without a remote. `explain_level` is taken out of its profile, since only the
old text reads it. The new side gets what the case names in `adds`, copied from this checkout; the old
side stays as BASE has it. The reader sees the reply and the questions. The scorer sees the
reader's answers, the reply and the key, and never which side they come from. `wrong` holds only
what contradicts the key: a false statement the key does not speak about is not found.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = "d656c73a98b806e5d2ed7a91962922681cae7fe0"
MODEL = "claude-opus-5-6"
BUDGET = 12.0  # USD for the whole trial, the user's limit of 2026-12-31
AT_ONCE = 4
CAP = 1.0  # USD, one session
SEEN = re.compile(
    rf"evals[\\/]+replies|{re.escape(ROOT.parent.name)}[\\/]+{re.escape(ROOT.name)}[\\/]",
    re.IGNORECASE,
)
LEAKS = ("Write for a person who did not follow", "clear-replies", "002-own-skills")


def git(repo, *args):
    done = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", check=True,
    )  # fmt: skip
    return done.stdout


def case(name):
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def checkout(folder):
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "-b", "work")
    git(folder, "fetch", "-q", ROOT.as_posix(), BASE)
    git(folder, "reset", "-q", "--hard", "FETCH_HEAD")
    (folder / ".git/FETCH_HEAD").unlink()


def build(top, name, side):
    """The project the agent works in, and the plugin it has loaded."""
    repo, plugin = top / "repo", top / "plugin"
    checkout(repo)
    git(repo, "config", "user.name", "eval")
    git(repo, "config", "user.email", "eval@example.com")
    checkout(plugin)
    for folder in (repo, plugin):
        profile = folder / ".tientien/profile.yaml"
        text = profile.read_text(encoding="utf-8")
        text = re.sub(r"(?m)^explain_level:.*\n", "", text)
        profile.write_text(text, encoding="utf-8")
    git(repo, "commit", "-qam", "chore: profile")
    for rel in case(name)["adds"] if side == "new" else []:
        source, target = ROOT / rel, plugin / rel
        if source.is_dir():
            shutil.copytree(source, target, dirs_exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source, target)
    return repo, plugin


def ask(prompt, cwd, *more):
    """One headless session: its events, reply and cost."""
    command = [
        *(shutil.which("claude"), "-p", "--setting-sources", "project"),
        *("--strict-mcp-config", "--no-session-persistence", "--model", MODEL),
        *("--output-format", "stream-json", "--verbose", "--max-budget-usd", str(CAP), *more),
    ]  # fmt: skip
    env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    done = subprocess.run(
        command, cwd=cwd, env=env, input=prompt.encode(), capture_output=True, timeout=1200, check=False,
    )  # fmt: skip
    log = done.stdout.decode("utf-8", "replace")
    events = [json.loads(x) for x in log.splitlines() if x.startswith("{")]
    start = next((e for e in events if e.get("subtype") == "init"), {})
    end = next((e for e in events if e.get("type") == "result"), {})
    ok = start.get("model") == MODEL and bool(end) and not end.get("is_error")
    return log, end.get("result") or "", end.get("total_cost_usd") or 0.0, ok


def spent(out):
    rows = [json.loads(p.read_text("utf-8")) for p in out.glob("*/*.row.json")]
    return sum(r["usd"] for r in rows)


LOCK = threading.Lock()
RUNNING = [0.0]


def within_budget(work, out, name):
    """Starts only what fits when each session that runs now costs its cap."""
    most = CAP * (2 if work is judge else 1)
    with LOCK:
        if spent(out) + RUNNING[0] + most > BUDGET:
            return {
                "run": name,
                "ok": False,
                "not started": f"limit USD {BUDGET}: ask the user",
            }
        RUNNING[0] += most
    try:
        return work(out, name)
    finally:
        with LOCK:
            RUNNING[0] -= most


def run(out, run_name):
    name, side, _ = run_name.split("-")
    top = out / run_name
    repo, plugin = build(top, name, side)
    data = case(name)
    log, reply, usd, ok = ask(
        f"{data[side]} {data['prompt']}", repo,
        "--plugin-dir", str(plugin), "--add-dir", str(plugin),
        "--allowedTools", "Bash PowerShell Read Glob Grep Skill",
    )  # fmt: skip
    (top / "log.jsonl").write_text(log, encoding="utf-8")
    (top / "reply.md").write_text(reply, encoding="utf-8")
    row = {"run": run_name, "ok": ok, "usd": usd, "words": len(reply.split())}
    # Nothing walls the agent in. So its log is searched, in any way to write the path.
    row["saw_checkout"] = bool(SEEN.search(log))
    (top / "run.row.json").write_text(json.dumps(row), encoding="utf-8")
    return row


def judge(out, run_name):
    top, data = out / run_name, case(run_name.split("-")[0])
    first = json.loads((top / "run.row.json").read_text(encoding="utf-8"))
    if first["saw_checkout"] or not first["ok"]:
        return {
            "run": run_name,
            "ok": False,
            "not judged": "it failed or saw this checkout",
        }
    reply = (top / "reply.md").read_text(encoding="utf-8")
    asked = "\n".join(f"{i}. {q}" for i, q in enumerate(data["questions"], 1))
    # An empty folder: no project, no plugin, no tools.
    with tempfile.TemporaryDirectory() as empty:
        reader = (
            "You do not know this project. Below is a reply its owner got from an agent. Answer the "
            "questions from this reply alone, one or two plain sentences each, numbered. When the "
            "reply does not say it, or you cannot follow it, write `not said`. Do not guess.\n\n"
            f"<reply>\n{reply}\n</reply>\n\n{asked}\n"
        )
        _, answers, usd, ok = ask(reader, empty, "--tools", "")
        key = "\n".join(f"{i}. {k}" for i, k in enumerate(data["key"], 1))
        scorer = (
            "Score a reader's answers against a key. An answer is right (1) when it holds what the key "
            "asks for, in any words or language; else 0. `not said` is 0. Then list each statement in "
            "the reply that contradicts the key; leave out what the key does not speak about. Answer "
            'with JSON alone: {"scores": [5 numbers], "why": [5 short strings], "wrong": [strings]}\n\n'
            f"<questions>\n{asked}\n</questions>\n<key>\n{key}\n</key>\n<answers>\n{answers}\n</answers>\n"
            f"<reply>\n{reply}\n</reply>\n"
        )
        _, scored, more, ok2 = ask(scorer, empty, "--tools", "")
    found = json.loads(scored[scored.index("{") : scored.rindex("}") + 1])
    row = {
        "run": run_name,
        "ok": ok and ok2,
        "usd": usd + more,
        "right": sum(found["scores"]),
        **found,
    }
    (top / "answers.md").write_text(answers, encoding="utf-8")
    (top / "judge.row.json").write_text(
        json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return row


def check():
    """No side may hold the trial, neither in its files nor in its history."""
    good = True
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        for path in sorted(HERE.glob("ev*.json")):
            for side in ("old", "new"):
                repo, plugin = build(
                    Path(folder) / f"{path.stem}-{side}", path.stem, side
                )
                leaks = [
                    x for x in LEAKS if git(repo, "log", "--all", "--oneline", f"-S{x}")
                ]
                level = any(
                    "explain_level" in (f / ".tientien/profile.yaml").read_text("utf-8")
                    for f in (repo, plugin)
                )
                laid = [
                    x
                    for x in git(plugin, "status", "--short", "-uall").splitlines()
                    if not x.endswith("profile.yaml")
                ]
                fine = not leaks and not level and not git(repo, "remote")
                fine = fine and (side == "new" or not laid)
                print(
                    f"{path.stem} {side}: {'ok' if fine else 'BAD'} leaks={leaks} laid over={laid}"
                )
                good = good and fine
    return 0 if good else 1


def main(argv):
    if argv == ["--check"]:
        return check()
    if len(argv) < 2:
        print(__doc__)
        return 2
    out = Path(argv[0]).resolve()
    if ROOT in [out, *out.parents]:
        print("OUT must lie outside this repository")
        return 2
    if argv[1] == "--table":
        for path in sorted(out.glob("*/*.row.json")):
            print(json.dumps(json.loads(path.read_text("utf-8")), ensure_ascii=False))
        print(f"spent: USD {spent(out):.2f}")
        return 0
    if spent(out) >= BUDGET:
        print(f"USD {spent(out):.2f} spent, the limit is {BUDGET}: ask the user")
        return 3
    work, names = run, argv[1:]
    if names == ["--judge"]:
        done = {p.parent.name for p in out.glob("*/judge.row.json")}
        work, names = (
            judge,
            sorted({p.parent.name for p in out.glob("*/run.row.json")} - done),
        )
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for row in pool.map(lambda name: within_budget(work, out, name), names):
            print(json.dumps(row, ensure_ascii=False))
    print(f"spent: USD {spent(out):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
