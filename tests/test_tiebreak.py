"""`tiebreak`: objectives, read at the primary objective's rule, and "latency" (only when measured alike) and "cost",
in the order it lists them; with no tiebreak the tied candidates are listed by name."""

import asyncio
import json

import numpy as np
import pytest
from conftest import Timed, binary_preds, ev, headline, labelled, make_project, scored, task

from s1flow.eval import metrics
from s1flow.eval import run as running
from s1flow.core.errors import ConfigError
from s1flow.eval.evaluation import Estimate
from s1flow.eval.evaluation import Latency as LatencyStats
from s1flow.eval.select import rank, unlike, unlike_among_tied
from s1flow.eval.task import load
from s1flow.policies.rule import DecisionRule
from s1flow.objectives import AUROC, AURC, Accuracy, Constraints, Coverage, ExpectedLoss


def noisy(n=300, seed=0):
    rng = np.random.default_rng(seed)
    y = np.array([True, False] * (n // 2))
    return np.clip(np.where(y, 0.7, 0.3) + rng.normal(0, 0.25, n), 0, 1), y


def test_tiebreak_is_read_at_the_rule_the_policy_uses(tmp_path):
    p, y = noisy()
    cost = ExpectedLoss(fn=3, fp=1)
    under_coverage = metrics.evaluate(labelled(task([Coverage(target_accuracy=0.9), cost]), y, tmp_path), binary_preds(p, y)).tiebreak[0]
    under_accuracy = metrics.evaluate(labelled(task([Accuracy(), cost]), y, tmp_path), binary_preds(p, y)).tiebreak[0]
    as_primary = metrics.evaluate(labelled(task([cost]), y, tmp_path), binary_preds(p, y)).objective
    # Coverage sets a min probability and no threshold: the policy reads True at P >= 0.5, as Accuracy's does,
    # so the errors ExpectedLoss counts are the same; as the objective it picks its own cut, and costs less.
    assert under_coverage.value == under_accuracy.value and under_coverage.rule is None
    assert as_primary is not None and as_primary.chosen is not None and as_primary.chosen < 0.5 and as_primary.rule == DecisionRule(threshold=as_primary.chosen)
    assert as_primary.value is not None and under_coverage.value is not None and as_primary.value < under_coverage.value
    assert under_coverage.interval and under_coverage.interval[0] <= under_coverage.value <= under_coverage.interval[1]


def test_latency_is_each_cases_call_at_the_dev_p90(tmp_path):
    rng = np.random.default_rng(1)

    class Uneven(Timed):
        async def decide(self, state, questions, *, options=None):
            self.ms = float(rng.integers(50, 500))
            return await super().decide(state, questions, options=options)

    p = make_project(tmp_path, {"slow": Uneven}, copy_tasks=("nod-wake",))
    t = load(p, "nod-wake")
    asyncio.run(running.run(t, ["slow"], limit=40))
    pr = metrics.load(t, "base", "slow")
    lines = [json.loads(x) for x in running.run_path(t, "base", "slow").read_text().splitlines()]
    slowest = {}
    for r in lines:
        slowest[r["id"]] = max(slowest.get(r["id"], 0.0), r["latency_ms"])
    assert list(pr.case_latency_ms) == [slowest[i] for i in pr.ids]
    e = metrics.evaluate(t, pr)
    lat = e.calls.case_latency_p90_ms
    assert lat is not None and lat.value is not None and lat.interval and lat.interval[0] <= lat.value <= lat.interval[1]
    assert min(slowest.values()) <= lat.value <= max(slowest.values())


def test_an_unrecorded_latency_is_left_out_not_zero(tmp_path):
    assert metrics._percentile(np.array([np.nan, 100.0, 300.0]), 50) == 200.0
    assert metrics._percentile(np.array([np.nan]), 90) is None
    p, y = noisy(40)
    e = metrics.evaluate(labelled(task([Accuracy()]), y, tmp_path), binary_preds(p, y))  # Preds with no latency at all
    assert e.calls.case_latency_p90_ms is None and e.calls.latency is None


def timed(model, cov, p90, half=10.0, cost=1.0, concurrency=4, auroc=None):
    lat = LatencyStats(n=100, p50_ms=p90 / 2, p90_ms=p90, p95_ms=p90, p99_ms=p90, max_ms=p90, spread=2.0, retried=0,
                       concurrency=[concurrency], concurrency_unknown=0)
    e = ev(model, [scored(Coverage(), cov), *([] if auroc is None else [scored(AUROC(), auroc, 0.01)])], cost=cost)
    return e.model_copy(update={"answered_ids": [str(i) for i in range(e.n)], "calls": e.calls.model_copy(update={"latency": lat, "case_latency_p90_ms": Estimate(value=p90, interval=(p90 - half, p90 + half))})})


def order(evs, tiebreak=()):
    return [x.candidate for x in rank(Coverage(), task([Coverage(), *tiebreak]).ties, Constraints(), evs)]


def test_the_faster_of_the_tied_comes_first_when_measured_alike():
    cheap_slow, dear_fast = timed("cheap-slow", 0.80, 300, cost=0.1), timed("dear-fast", 0.79, 100, cost=5.0)
    assert order([cheap_slow, dear_fast], ["latency", "cost"]) == ["dear-fast", "cheap-slow"]  # latency before API cost
    sharp = [timed("cheap-slow", 0.80, 300, cost=0.1, auroc=0.9), timed("dear-fast", 0.79, 100, cost=5.0, auroc=0.7)]
    assert order(sharp, [AUROC(), "latency", "cost"]) == ["cheap-slow", "dear-fast"]  # tiebreak objectives before either
    close = timed("dear-close", 0.79, 290, half=20, cost=5.0)  # its interval reaches the fastest's: latency does not tell them apart
    assert order([cheap_slow, close], ["latency", "cost"]) == ["cheap-slow", "dear-close"]
    assert unlike([cheap_slow, dear_fast]) is None


def test_the_lower_aurc_comes_first():
    """AURC is an error rate: lower is better, in `tiebreak` and as the objective."""
    worse = ev("aa-worse", [scored(Coverage(), 0.80), scored(AURC(), 0.20, 0.01)])
    better = ev("zz-better", [scored(Coverage(), 0.79), scored(AURC(), 0.05, 0.01)])
    assert [x.candidate for x in rank(Coverage(), [AURC()], Constraints(), [worse, better])] == ["zz-better", "aa-worse"]
    as_objective = [ev("aa-worse", [scored(AURC(), 0.20, 0.01)]), ev("zz-better", [scored(AURC(), 0.05, 0.01)])]
    assert [(x.candidate, x.tied_with_best) for x in rank(AURC(), [], Constraints(), as_objective)] == [("zz-better", True), ("aa-worse", False)]


def test_without_a_tiebreak_the_tied_are_listed_by_name():
    first, second = timed("zz-best", 0.80, 100, cost=0.1), timed("aa-close", 0.79, 300, cost=5.0)
    assert order([first, second]) == ["aa-close", "zz-best"]  # nothing orders them: not by value, latency or cost
    said = headline(task([Coverage()]), [first, second])
    assert "task.py names no tiebreak, so they are listed by name, unordered" in said and "comes first" not in said


def test_the_list_says_what_ordered_the_tied_candidates():
    from s1flow.eval.adopt import Shortlist
    from s1flow.eval.run import Conditions

    def order(tiebreak, evs):
        t = task([Coverage(), *tiebreak])
        return Shortlist(t, Conditions((), "", "", "", {}, {}), rank(Coverage(), t.ties, Constraints(), evs), {e.candidate.name: e for e in evs}, {}, []).order()

    alike = [timed("a", 0.80, 300), timed("b", 0.79, 100)]
    assert order([], alike).by == [] and order(["latency", "cost"], alike).by == ["latency", "cost"]
    unalike = [timed("a", 0.80, 300, concurrency=8), timed("b", 0.79, 100)]
    o = order(["latency", "cost"], unalike)
    assert (o.by, o.skipped) == (["cost"], ["latency"]) and o.why and "--concurrency N" in o.why


def test_latency_measured_unalike_is_skipped_and_says_how_to_measure_again():
    a, b = timed("a", 0.80, 300, cost=0.1, concurrency=8), timed("b", 0.79, 100, cost=5.0, concurrency=1)
    ranked = rank(Coverage(), ["latency", "cost"], Constraints(), [a, b])
    assert [x.candidate for x in ranked] == ["a", "b"]  # not by speed: by API cost
    why = unlike_among_tied(ranked, [a, b])
    assert why is not None and why.concurrencies == [1, 8]
    assert "concurrency 1, 8" in why.en("t") and "--concurrency N" in why.en("t") and "same N for all" in why.en("t")


def test_the_report_names_what_ordered_the_tie_and_what_was_skipped():
    t = task([Coverage(), "latency", "cost"])
    a, b = timed("a", 0.80, 300, cost=5.0), timed("b", 0.79, 100, cost=0.1)
    alike = headline(t, [a, b])
    assert "Ordered by task.py's tiebreak (p90 latency, then API cost), b comes first" in alike and "latency not compared" not in alike
    a8 = timed("a", 0.80, 300, cost=5.0, concurrency=8)
    unalike = headline(t, [a8, b])
    assert "Ordered by task.py's tiebreak (API cost), b comes first" in unalike and "Latency not compared (concurrency 4, 8)" in unalike
    assert "chosen" not in alike + unalike and "recommend" not in alike + unalike  # it shows the order; a person picks


def test_tiebreak_says_where_latency_and_cost_go():
    cheap_slow, dear_fast = timed("cheap-slow", 0.80, 300, cost=0.1), timed("dear-fast", 0.79, 100, cost=5.0)
    assert order([cheap_slow, dear_fast], ["cost", "latency"]) == ["cheap-slow", "dear-fast"]
    assert order([cheap_slow, dear_fast], ["cost"]) == ["cheap-slow", "dear-fast"]  # latency not used at all
    assert task([Coverage(), "cost"]).ties == ["cost"]
    sharp = [timed("cheap-slow", 0.80, 300, cost=0.1, auroc=0.7), timed("dear-fast", 0.79, 100, cost=5.0, auroc=0.9)]
    assert order(sharp, ["latency", AUROC()]) == ["dear-fast", "cheap-slow"]  # latency before the objective, as listed
    t = task([Coverage(), AUROC()])
    assert t.ties == [AUROC()] and t.objectives == [Coverage(), AUROC()]  # nothing added after it
    unalike = [timed("a", 0.80, 300, cost=5.0, concurrency=8), timed("b", 0.79, 100, cost=0.1)]
    assert "latency not compared" not in headline(task([Coverage(), "cost"]), unalike)  # not asked for: not warned of
    assert "Ordered by task.py's tiebreak (API cost, then p90 latency)" in headline(task([Coverage(), "cost", "latency"]),
                                                                       [timed("a", 0.80, 300, cost=5.0), timed("b", 0.79, 100, cost=0.1)])


@pytest.mark.parametrize("tiebreak, why", [(["speed"], "takes objectives and 'latency' and 'cost', got 'speed'"),
                                           (["cost", "cost"], "'cost' is listed twice"), ([object()], "tiebreak= lists objectives")])
def test_tiebreak_takes_objectives_latency_and_cost_only(tiebreak, why):
    with pytest.raises(ConfigError, match=why):
        task([Coverage(), *tiebreak])
