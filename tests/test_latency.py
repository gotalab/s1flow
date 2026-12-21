"""Latency: what one call's time means, how a run records it, and how a report uses it (no network)."""

import asyncio
import json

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
    stats = asyncio.run(running.run(task, names, limit=40))
    assert all(s["calls"] == 40 and s["timed"] == 4 for s in stats.values())
    # Side by side: more calls in flight than one model's width (4), and at most every model's (4 x 4).
    assert 4 < Slow.peak <= 16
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


def test_under_a_hundred_timed_calls_there_is_no_p99_to_read():
    # 99 calls: at most one lies above the 99th percentile, so it would read low; the p90 still stands.
    t = metrics.latency(preds([100.0] * 89 + [500.0] * 10))
    assert t and t.n == 99 and t.p90_ms > 100 and t.p99_ms is None and t.spread is None


def test_a_time_budget_takes_slow_models_out_of_the_headline(tmp_path):
    from s1flow.client import Choice
    from s1flow.eval import Task

    t = Task(id="t", cases="x", state=lambda r: r, question=Choice(instructions="?", criteria={"a": None, "b": None}), label=lambda r: r, objective=Coverage())
    fast, slow = (e.model_copy(update={"answered_ids": [str(i) for i in range(e.n)]})
                  for e in (cov("fast", 0.6, p90=150.0), cov("slow", 0.9, p90=900.0)))
    budgeted = t.copy(constraints=Constraints(latency_p90_ms=200))
    text = headline(budgeted, [fast, slow])
    assert "fast has the highest" in text and "slow breaks a constraint and is left out (p90 900ms > 200ms)" in text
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


class Late(Timed):
    """The same answers as `Timed`, each after 5 s."""

    def __init__(self, b=None):
        super().__init__(b)
        self.ms = 5000


def test_a_slow_answer_is_scored_like_a_fast_one_and_a_time_limit_takes_its_model_out_whole(tmp_path):
    """Scores read the answers alone: how long a call took changes no score and makes no case unanswered. A limit on
    the calls (`latency_p90_ms`) is the one place a slow model is turned away, with its scores as they were."""
    from s1flow.eval import adopt

    p = make_project(tmp_path, {"timed": Timed, "late": Late}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    asyncio.run(running.run(task, ["timed", "late"]))

    def rows(t):
        return {r.candidate: r for r in adopt.shortlist(t).rows()}

    free, limited = rows(task), rows(task.copy(constraints=Constraints(latency_p90_ms=200)))
    assert free["late"].calls.latency.p90_ms == 5000 and free["timed"].calls.latency.p90_ms == 120
    for scored_as in (free, limited):
        fast, late = scored_as["timed"], scored_as["late"]
        assert late.n == fast.n > 0 and late.refused == fast.refused == 0
        assert [s.value for s in late.scores] == [s.value for s in fast.scores]
        assert [s.interval for s in late.scores] == [s.interval for s in fast.scores]
    assert not free["late"].excluded
    assert limited["late"].excluded == ["p90 5000ms > 200ms"] and not limited["timed"].excluded


def test_the_time_estimate_spreads_the_sample_latency_over_every_answer_at_the_collection_width():
    # 30 calls timed alone (concurrency 1) and 15 collected 8 at a time, which carry no latency.
    ms = [100.0] * 30 + [np.nan] * 15
    pr = binary_preds([0.9] * 45, [True] * 45, latency_ms=np.array(ms), retries=[0] * 45, concurrency=[1] * 30 + [8] * 15)
    t = metrics._throughput(pr)
    assert t and not t.measured and (t.calls, t.concurrency) == (45, 8) and abs(t.seconds - 0.1 * 45 / 8) < 1e-9
    # The sample took every case: it was asked one call at a time.
    alone = metrics._throughput(preds([100.0] * 10, concurrency=1))
    assert alone and (alone.calls, alone.concurrency) == (10, 1) and abs(alone.seconds - 1.0) < 1e-9


def test_latency_not_timed_alone_is_not_read_and_the_next_run_times_the_sample(tmp_path):
    p = make_project(tmp_path, {"timed": Timed}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    asyncio.run(running.run(task, ["timed"], limit=12))
    sample = running.latency_sample(task, task.load_cases().all()[:12])
    # As a release before the latency sample wrote them: every answer with a latency, made 4 at a time, none timed.
    path = running.run_path(task, "base", "timed")
    path.write_text("".join(r.model_copy(update={"latency_ms": 120.0, "concurrency": 4, "timed": None}).line() + "\n"
                            for r in records.read(path)))
    for entry in p.cache_dir.rglob("*.json"):
        hit = running.Cached.model_validate_json(entry.read_text())
        entry.write_text(hit.model_copy(update={"timed": False, "concurrency": 4}).dump())
    assert metrics.evaluate(task, metrics.load(task, "base", "timed")).calls.latency is None
    again = asyncio.run(running.run(task, ["timed"], limit=12))["timed"]
    assert (again["calls"], again["timed"]) == (len(sample), len(sample))
    t = metrics.evaluate(task, metrics.load(task, "base", "timed")).calls.latency
    assert t and t.concurrency == [1]
    assert t.n == len(sample & set(metrics.load(task, "base", "timed").ids))


class Twice:
    """Counts the calls in flight to it, whichever candidate made them."""

    in_flight = peak = 0

    def __init__(self, b=None):
        self.id, self.concurrency, self.capabilities = "fake:twice", 8, Capabilities()

    async def decide(self, state, questions, *, options=None):
        Twice.in_flight += 1
        Twice.peak = max(Twice.peak, Twice.in_flight)
        await asyncio.sleep(0.005)
        Twice.in_flight -= 1
        q = next(iter(questions))
        return Response(answers={q: ChoiceAnswer(choice="wake", probabilities={"wake": 0.9, "sleep": 0.1})},
                        answered_by=self.id, latency_ms=100)


def test_candidates_of_one_model_share_its_concurrency(tmp_path, monkeypatch):
    p = make_project(tmp_path, {"twice": Twice}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    monkeypatch.setattr(running, "LATENCY_SAMPLE", 2)
    Twice.in_flight = Twice.peak = 0
    asyncio.run(running.run(task, ["twice", "twice/short"], limit=30, concurrency=2))
    assert Twice.peak == 2


class Down:
    def __init__(self, b=None):
        self.id, self.concurrency, self.capabilities = "fake:down", 4, Capabilities()

    async def decide(self, state, questions, *, options=None):
        from s1flow.core.errors import ProviderError

        raise ProviderError("503 server error", 503)


def test_a_run_counts_as_timed_only_the_calls_that_got_a_latency(tmp_path):
    p = make_project(tmp_path, {"down": Down}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    stats = asyncio.run(running.run(task, ["down"], limit=12))["down"]
    assert running.latency_sample(task, task.load_cases().all()[:12]) and stats["timed"] == 0 and stats["errors"] == 12


def test_a_task_with_no_cases_runs_as_a_no_op(tmp_path, monkeypatch):
    p = make_project(tmp_path, {"timed": Timed}, copy_tasks=("nod-wake",))
    task = load(p, "nod-wake")
    monkeypatch.setattr(type(task.load_cases()), "all", lambda self: [])
    stats = asyncio.run(running.run(task, ["timed"]))["timed"]
    assert stats["calls"] == 0 and stats["timed"] == 0
    assert running.run_path(task, "base", "timed").with_suffix(".meta.json").exists()


def test_the_frontier_reads_the_p90():
    from s1flow.eval.report import pareto
    from s1flow.eval.select import rank

    # Same coverage and API cost: only the latency can put one off the frontier, and it is the p90 that does.
    quick, slow = cov("quick", 0.8, p90=100.0), cov("slow", 0.8, p90=300.0)
    quick = quick.model_copy(update={"calls": quick.calls.model_copy(update={"latency": quick.calls.latency.model_copy(update={"p99_ms": 5000.0})})})
    ranked = rank(Coverage(), [], Constraints(), [quick, slow])
    assert pareto(Coverage(), ranked, {"quick": quick, "slow": slow}) == {"quick"}
