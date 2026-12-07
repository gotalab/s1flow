"""Latency: what one call's time means, how a run records it, and how a report uses it (no network)."""

import asyncio
import json
import time

import numpy as np
from conftest import Timed, binary_preds, cov, headline, make_project

from s1flow.client import Capabilities, ChoiceAnswer, Response
from s1flow.objectives import Constraints, Coverage
from s1flow.eval import metrics, records
from s1flow.eval import run as running
from s1flow.eval.task import load


def test_a_run_times_its_latency_sample_alone_and_keeps_the_rest_untimed(tmp_path):
    p = make_project(tmp_path, {"timed": Timed}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    stats = asyncio.run(running.run(task, ["timed"], limit=12))["timed"]
    path = running.run_path(task, "base", "timed")
    sample = running.latency_sample(task, task.load_cases().all()[:12])
    assert 0 < len(sample) < 12 and stats["timed"] == len(sample) and stats["calls"] == 12
    lines = records.read(path)
    assert {(r.latency_ms, r.retries, r.concurrency) for r in lines if r.id in sample} == {(120.0, 1, 1)}
    assert {(r.latency_ms, r.retries, r.concurrency) for r in lines if r.id not in sample} == {(None, 1, 4)}
    meta = json.loads(path.with_suffix(".meta.json").read_text())
    assert meta["requested"]["concurrency"] == 4 and meta["measured"] == {"seconds": 0, "calls": 12 - len(sample), "concurrency": 4}
    # Asked again, nothing is called: the sample's cached answers were timed, and keep the conditions they were made under.
    again = asyncio.run(running.run(task, ["timed"], limit=12))["timed"]
    assert (again["calls"], again["cached"], again["timed"], again["skipped"]) == (0, 0, 0, 12)
    client = p.client()
    first = next(c for c in task.load_cases().all() if c.id in sample)
    hit, cached = asyncio.run(running.call(p.cache_dir, client, client.connections.build("timed"), task.model_state(first), task.questions("base"), spec=client.connections.resolved("timed"), timed=True))
    assert cached and hit.timed and hit.concurrency == 1


class Slow:
    """Answers after a pause that differs by case (so calls end out of order), and says whether it was the only
    call in flight anywhere: 100 ms when alone, 5000 ms when not, so a latency taken beside other calls shows."""

    in_flight = peak = 0
    alone: dict[tuple[str, int], bool] = {}

    def __init__(self, b):
        self.id, self.concurrency, self.capabilities = f"slow:{b.spec.id}", 4, Capabilities()

    async def decide(self, state, questions, *, options=None):
        Slow.in_flight += 1
        Slow.peak = max(Slow.peak, Slow.in_flight)
        alone = Slow.in_flight == 1
        await asyncio.sleep(0.005 + 0.01 * (hash(json.dumps(state, sort_keys=True, default=str)) % 3))
        alone = alone and Slow.in_flight == 1
        Slow.in_flight -= 1
        q = next(iter(questions))
        a = ChoiceAnswer(choice="wake", probabilities={"wake": 0.9, "sleep": 0.1})
        return Response(answers={q: a}, answered_by=self.id, latency_ms=100 if alone else 5000)


def test_answers_are_collected_side_by_side_and_latency_comes_only_from_the_sequential_sample(tmp_path, monkeypatch):
    names = [f"slow{i}" for i in range(4)]
    p = make_project(tmp_path, dict.fromkeys(names, Slow), copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    monkeypatch.setattr(running, "LATENCY_SAMPLE", 4)
    Slow.in_flight = Slow.peak = 0
    t0 = time.perf_counter()
    stats = asyncio.run(running.run(task, names, limit=40))
    took = time.perf_counter() - t0
    assert all(s["calls"] == 40 and s["timed"] == 4 for s in stats.values())
    # Asked one at a time, 160 calls take at least 160 x 5 ms; side by side, 16 in flight at most (4 models x 4).
    assert 4 < Slow.peak <= 16 and took < 160 * 0.005
    cases = task.load_cases().all()[:40]
    sample = running.latency_sample(task, cases)
    for name in names:
        lines = records.read(running.run_path(task, "base", name))
        # Every latency on file is a sampled call's, made alone; the rest record none.
        assert {r.id for r in lines if r.latency_ms is not None} == sample
        assert {r.latency_ms for r in lines if r.latency_ms is not None} == {100.0}
        # The file's order is the sample's then the rest's, each in case order, whatever order the calls ended in.
        order = [c.id for c in cases if c.id in sample] + [c.id for c in cases if c.id not in sample]
        assert [r.id for r in lines] == order


def preds(ms, retries=None, concurrency=8):
    n = len(ms)
    return binary_preds(
        [0.9] * n, [True] * n, latency_ms=np.array(ms, dtype=float), retries=retries if retries is not None else [0] * n, concurrency=[concurrency] * n,
    )


def test_latency_stats_show_the_tail_and_what_is_unknown():
    ms = [100.0] * 98 + [900.0, 1000.0]
    t = metrics.latency(preds(ms, retries=[0] * 97 + [2, 0, 1]))
    assert t and t.p50_ms == 100 and t.max_ms == 1000 and t.p99_ms > 800 and (t.spread or 0) > 8
    assert t.retried == 2 and t.concurrency == [8] and t.n == 100


def test_a_time_budget_takes_slow_models_out_of_the_headline(tmp_path):
    from s1flow.client import Choice
    from s1flow.eval import Task

    t = Task(id="t", cases="x", state=lambda r: r, question=Choice(instructions="?", criteria={"a": None, "b": None}), label=lambda r: r, objective=Coverage())
    fast, slow = (e.model_copy(update={"answered_ids": [str(i) for i in range(e.n)]})
                  for e in (cov("fast", 0.6, p99=150.0), cov("slow", 0.9, p99=900.0)))
    budgeted = t.copy(constraints=Constraints(latency_p99_ms=200))
    text = headline(budgeted, [fast, slow])
    assert "fast has the highest" in text and "slow breaks a constraint and is left out (p99 900ms > 200ms)" in text
    assert "slow has the highest" in headline(t, [fast, slow])


def test_llm_retries_are_ours_and_left_out_of_the_latency(monkeypatch):
    import litellm

    from s1flow.client.providers import llm

    calls = []

    async def fake(**kw):
        calls.append(kw["num_retries"])
        if len(calls) == 1:
            raise litellm.RateLimitError("slow down", llm_provider="openai", model="m")
        return "response"

    monkeypatch.setattr(litellm, "acompletion", fake)
    done = asyncio.run(llm.complete("openai/m", [], api_key_env=None))
    assert done.response == "response" and done.retries == 1 and done.latency_ms < 400
    assert calls == [0, 0]  # litellm does not retry on its own
