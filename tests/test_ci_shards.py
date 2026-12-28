"""CI splits the suite over several Windows jobs (`TT_SHARD`, conftest.py). A
split must not lose a test: every test runs in exactly one job per system."""

from pathlib import Path

import pytest
import yaml
from conftest import shard

CI = Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml"


@pytest.mark.parametrize("count", [1, 2, 4, 7])
def test_every_test_is_in_exactly_one_shard(count: int) -> None:
    tests = list(range(1034))
    parts = [shard(tests, f"{i}/{count}") for i in range(1, count + 1)]
    assert sorted(t for part in parts for t in part) == tests
    assert max(map(len, parts)) - min(map(len, parts)) <= 1


@pytest.mark.parametrize("bad", ["", "0/4", "5/4", "1/0", "2", "a/b", "1/4/2"])
def test_a_wrong_shard_stops_the_run(bad: str) -> None:
    with pytest.raises(pytest.UsageError, match="TT_SHARD"):
        shard([1, 2, 3], bad)


def missing_shards(jobs: list[dict[str, str]]) -> dict[str, set[str]]:
    """Per system, the shards that its jobs leave out or name wrongly."""
    gaps = {}
    for system in {j["os"] for j in jobs}:
        named = [j["shard"] for j in jobs if j["os"] == system]
        count = int(named[0].split("/")[1])
        wanted = {f"{i}/{count}" for i in range(1, count + 1)}
        if wanted != set(named):
            gaps[system] = wanted ^ set(named)
    return gaps


def test_ci_runs_every_shard_on_every_system() -> None:
    check = yaml.safe_load(CI.read_text(encoding="utf-8"))["jobs"]["check"]
    jobs = check["strategy"]["matrix"]["include"]
    assert {j["os"].split("-")[0] for j in jobs} == {"ubuntu", "windows", "macos"}
    assert missing_shards(jobs) == {}
    step = next(s for s in check["steps"] if "pytest" in s.get("run", ""))
    assert step["env"]["TT_SHARD"] == "${{ matrix.shard }}"


def test_a_forgotten_shard_is_found() -> None:
    jobs = [{"os": "w", "shard": "1/3"}, {"os": "w", "shard": "3/3"}]
    assert missing_shards(jobs) == {"w": {"2/3"}}
