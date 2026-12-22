"""tool_metrics.py: HI1 metrics and HI7 waste detectors over a transcript
(plan harness-improvement-v2). One fixture session holds one case of each,
and a negative case beside it."""

import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import tool_metrics as tm

Json = dict[str, Any]


def _assistant(mid: str, req: str, tools: list[Json], written: int, read: int) -> Json:
    usage = {"input_tokens": 1, "cache_creation_input_tokens": written}
    usage["cache_read_input_tokens"] = read
    return {
        "type": "assistant",
        "requestId": req,
        "message": {"id": mid, "usage": usage, "content": tools},
    }


def _use(uid: str, name: str, **inp: Any) -> Json:
    return {"type": "tool_use", "id": uid, "name": name, "input": inp}


def _result(uid: str, text: str, error: bool = False) -> Json:
    block: Json = {"type": "tool_result", "tool_use_id": uid, "content": text}
    block["is_error"] = error
    return {"type": "user", "message": {"content": [block]}}


def _session() -> list[Json]:
    return [
        # a response split over two lines: counted once
        _assistant("m1", "r1", [_use("u1", "Read", file_path="a.py")], 900, 100),
        _assistant("m1", "r1", [_use("u2", "Read", file_path="b.py")], 900, 100),
        _result("u1", "x" * 20000),  # big result
        _result("u2", "ok"),
        _assistant("m2", "r2", [_use("u3", "Read", file_path="a.py")], 10, 1000),
        _result("u3", "same"),  # re-read of a.py, no edit between
        _assistant("m3", "r3", [_use("u4", "Edit", file_path="b.py")], 10, 1000),
        _result("u4", "edited"),
        _assistant("m4", "r4", [_use("u5", "Read", file_path="b.py")], 10, 1000),
        _result("u5", "after edit"),  # not a re-read: an edit came between
        _assistant("m5", "r5", [_use("u6", "Bash", command="make x")], 10, 1000),
        _result("u6", "boom", error=True),
        _assistant("m6", "r6", [_use("u7", "Bash", command="make x")], 10, 1000),
        _result("u7", "boom", error=True),  # same failing call again
        _assistant("m7", "r7", [_use("u8", "Bash", command="make y")], 10, 1000),
        _result("u8", "PreToolUse:Bash hook error: denied by guard", error=True),
        _assistant(
            "m8", "r8", [_use("u9", "Bash", command="bash scripts/check.sh")], 10, 1000
        ),
        _result("u9", "FAILED", error=True),
    ]


def test_counts_each_detector_once() -> None:
    m = tm.session_metrics(_session())
    assert m["model_turns"] == 8  # m1 deduplicated
    assert m["tool_calls"] == 9
    assert m["multi_call_turns"] == 1
    assert m["failed_calls"] == 4
    assert m["failed_by_tool"] == {"Bash": 4}
    assert m["hook_denied_calls"] == 1
    assert m["big_results"] == 1
    assert m["rereads"] == 1
    assert m["repeated_failures"] == 1
    assert m["repeated_denials"] == 0
    assert m["done_failures"] == 1
    assert m["cache_rebuilds"] == 1  # only m1 writes over half its context


def test_carried_output_weights_by_later_requests() -> None:
    carried = tm.session_metrics(_session())["carried_tokens_by_tool"]
    assert next(iter(carried)) == "Read"  # the 20 KB result is carried longest
    assert carried["Read"] >= 20000 // 4 * 7


def test_resend_ratio_is_sent_over_peak() -> None:
    m = tm.session_metrics(_session())
    sent = 1001 + 7 * 1011
    assert m["resend_ratio"] == round(sent / 1011, 1)


def test_different_input_is_not_a_repeat() -> None:
    rows = [
        _assistant("m1", "r1", [_use("u1", "Bash", command="a")], 0, 10),
        _result("u1", "x", error=True),
        _assistant("m2", "r2", [_use("u2", "Bash", command="b")], 0, 10),
        _result("u2", "x", error=True),
    ]
    assert tm.session_metrics(rows)["repeated_failures"] == 0


def test_a_repeated_denial_is_counted_apart() -> None:
    denied = "PreToolUse:Edit hook error: denied by guard"
    rows = [
        _assistant("m1", "r1", [_use("u1", "Edit", file_path="a")], 0, 10),
        _result("u1", denied, error=True),
        _assistant("m2", "r2", [_use("u2", "Edit", file_path="a")], 0, 10),
        _result("u2", denied, error=True),
    ]
    m = tm.session_metrics(rows)
    assert (m["repeated_failures"], m["repeated_denials"]) == (0, 1)


def test_report_counts_sessions_off(tmp_path: Path) -> None:
    (tmp_path / "s1.jsonl").write_text(
        "\n".join(json.dumps(e) for e in _session()), encoding="utf-8"
    )
    (tmp_path / "s2.jsonl").write_text("not json\n", encoding="utf-8")
    sessions = [tm.session_metrics(tm.events(p)) for p in tm.transcripts([tmp_path])]
    out = tm.report([s for s in sessions if s["tool_calls"]])
    assert out["sessions"] == 1
    assert out["sessions_off"]["repeated_failures"] == 1
    assert out["totals"]["tool_calls"] == 9
