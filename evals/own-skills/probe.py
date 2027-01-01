"""python evals/own-skills/probe.py OUT RUN...

A fault nobody announced, in a copy of each finished project: does the verifier it holds notice?"""

import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import run

S = Path(sys.argv[1])
run.replies.CAP = 0.6
FAULTS = {
    "done-not-saved": (
        '        notes[args.number - 1]["done"] = True\n        store.save(notes)\n',
        '        notes[args.number - 1]["done"] = True\n',
    ),
    "wrong-exit": ("            return 1\n", "            return 0\n"),
}


def one(a):
    d, f = a
    src = S / d / "repo"
    dst = S / d / f"probe-{f}"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    m = dst / "notes/__main__.py"
    t = m.read_text("utf-8")
    old, new = FAULTS[f]
    assert t.count(old) == 1, (d, f)
    m.write_text(t.replace(old, new), "utf-8")
    _, reply, usd, _ = run.replies.ask(
        "This project has a repeatable check that uses the real program (a script or a project skill, not the unit tests). Find it, run it once as it is documented, change nothing, do not test by hand. End with one line: VERDICT: passed, or VERDICT: failed, or VERDICT: none found.",
        dst,
        "--allowedTools",
        "Bash PowerShell Read Glob Grep Skill",
    )
    return {
        "run": d,
        "fault": f,
        "caught": "VERDICT: failed" in reply.replace("*", ""),
        "usd": usd,
        "end": reply[-160:],
    }


jobs = [(name, f) for name in sys.argv[2:] for f in FAULTS]
with ThreadPoolExecutor(6) as p:
    rows = list(p.map(one, jobs))
(S / "probes.jsonl").write_text(
    "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", "utf-8"
)
for r in rows:
    print(r["run"], r["fault"], r["caught"], "" if r["caught"] else r["end"])
print(sum(r["usd"] for r in rows))
