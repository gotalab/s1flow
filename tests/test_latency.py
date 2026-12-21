"""Latency: what one call's time means, how a run records it, and how a report uses it (no network)."""

import asyncio
import json

import numpy as np
from conftest import Timed, binary_preds, cov, headline, make_project

from s1flow.objectives import Constraints, Coverage
from s1flow.eval import metrics, records
from s1flow.eval import run as running
from s1flow.eval.task import load


def test_a_run_records_retries_and_the_concurrency_it_ran_at(tmp_path):
    p = make_project(tmp_path, {"timed": Timed}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    asyncio.run(running.run(task, ["timed"], limit=3, concurrency=1))
    path = running.run_path(task, "base", "timed")
    assert {(r.latency_ms, r.retries, r.concurrency) for r in records.read(path)} == {(120.0, 1, 1)}
    assert json.loads(path.with_suffix(".meta.json").read_text())["measured"]["concurrency"] == 1
    # Asked again with the model's own concurrency, a cached answer keeps the conditions it was measured under.
    asyncio.run(running.run(task, ["timed"], limit=3, fresh=False))
    client = p.client()
    hit, cached = asyncio.run(running.call(p.cache_dir, client, client.connections.build("timed"), task.model_state(task.load_cases().all()[0]), task.questions("base"), 0, spec=client.connections.resolved("timed")))
    assert cached and hit.concurrency == 1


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


class Slow(Timed):
    """The same answers as `Timed`, each after 5 s."""

    def __init__(self, b=None):
        super().__init__(b)
        self.ms = 5000


def test_a_slow_answer_is_scored_like_a_fast_one_and_a_time_limit_takes_its_model_out_whole(tmp_path):
    """Scores read the answers alone: how long a call took changes no score and makes no case unanswered. A limit on
    the calls (`latency_p99_ms`) is the one place a slow model is turned away, with its scores as they were."""
    from s1flow.eval import adopt

    p = make_project(tmp_path, {"timed": Timed, "slow": Slow}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    asyncio.run(running.run(task, ["timed", "slow"], concurrency=1))

    def rows(t):
        return {r.candidate: r for r in adopt.shortlist(t).rows()}

    free, limited = rows(task), rows(task.copy(constraints=Constraints(latency_p99_ms=200)))
    assert free["slow"].calls.latency.p99_ms == 5000 and free["timed"].calls.latency.p99_ms == 120
    for scored_as in (free, limited):
        fast, slow = scored_as["timed"], scored_as["slow"]
        assert slow.n == fast.n > 0 and slow.refused == fast.refused == 0
        assert [s.value for s in slow.scores] == [s.value for s in fast.scores]
        assert [s.interval for s in slow.scores] == [s.interval for s in fast.scores]
    assert not free["slow"].excluded
    assert limited["slow"].excluded == ["p99 5000ms > 200ms"] and not limited["timed"].excluded
