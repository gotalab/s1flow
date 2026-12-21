"""Reports: <out>/<variant>.md and <variant>.json (`s1flow report --out DIR` writes them to DIR/questions/), from the evaluations alone. What was measured
on the answers (the comparison, the objectives) and what the calls took (latency, API cost) are separate sections."""

import datetime as dt
import json
from pathlib import Path
from collections import Counter
from typing import Any

from ..core import clock
from .kinds import Kind
from .evaluation import Estimate, Evaluation, Floor, ObjectiveScore, cost_note, why_missing
from .objectives import measure
from .objectives.declare import METRICS, Objective
from .objectives.measure import bound
from . import adopt, evalset, metrics
from .comparison import leans_high
from .run import ask_again
from .select import Ranked, rank, unlike_among_tied
from .shown import band, num, pct, usd
from .cases import Case
from .task import Task


def esc(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def show(case: Case, limit: int = 70) -> str:
    text = esc(case.text)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def available_models(task: Task, variant: str) -> list[str]:
    """The models with a run on the variant's question that are still in the line-up, as report and adopt list them."""
    return [model for _, model, _ in adopt.candidates(task, variants=[variant])]


def fmt(kind: Kind, o: Objective, sc: ObjectiveScore, with_ci: bool = True) -> str:
    """An objective's value as the report writes it (by its unit), with its constraint where that has no column of its own."""
    if sc.value is None:
        return "—"
    if o.unit == "share":
        c = None if o.code_sha256 else bound(o, kind).constraint  # a custom one holds no constraint
        beside = f" ({c.beside} {pct(sc.constraint, 1)})" if c and c.beside and sc.constraint is not None else ""
        return pct(sc.value) + (band(sc.interval) if with_ci and sc.interval else "") + beside
    within = f" [{sc.interval[0]:.3f}, {sc.interval[1]:.3f}]" if with_ci and sc.interval else ""
    return f"{sc.value:.3f}{within}"


def _p90(e: Evaluation) -> float | None:
    return e.calls.latency.p90_ms if e.calls.latency else None


SOURCE = {"billed": "billed", "list": "estimated", "mixed": "billed and estimated", None: "unknown"}  # Calls.cost_source


def compared(task: Task, evs: list[Evaluation]) -> tuple[list[Evaluation], list[Ranked]]:
    """The candidates the report ranks, and their ranking (select.rank): those with an answer to every labelled case
    (a refused case counts as no answer). One never asked some cases, or whose every call failed on some, is scored on the rest
    only, so it is not ranked."""
    scored = [e for e in evs if e.n and not e.failures.missing]
    return scored, rank(task.primary, task.ties, task.constraints, scored)


def left_out(task: Task, evs: list[Evaluation]) -> list[str]:
    gaps = [e for e in evs if e.n and e.failures.missing]
    if not gaps:
        return []
    return ["", "Not compared: " + "; ".join(f"{e.candidate.name} ({why_missing(e.failures.never_asked, e.failures.failed_cases)})" for e in gaps)
            + ". With cases it has no answer to, a candidate is measured on the rest only, not on the cases the others answered,"
            + " so it is not ranked. Ask them again: "
            + f"`{ask_again(task, [(e.candidate.model, e.candidate.variant) for e in gaps])}`"]


def headline(task: Task, evs: list[Evaluation], scored: list[Evaluation], ranked: list[Ranked]) -> str:
    """What the task's objectives and constraints show (`compared`: `scored`, `ranked`): the best on the primary,
    those it cannot tell from it, and what orders them. It picks none: a person or an agent does."""
    if not scored:
        return "No candidate has an answer to every case." if any(e.n for e in evs) else "No results."
    objs = task.objectives
    o0 = objs[0]
    by = {e.candidate.name: e for e in scored}
    fits = [x for x in ranked if not x.excluded and x.scores[0].value is not None]
    excluded = [x for x in ranked if x.excluded]
    if not fits:
        return "No model meets the constraints (" + "; ".join(f"{x.candidate}: {', '.join(x.excluded)}" for x in excluded) + ")."
    first = fits[0]
    sign = -1.0 if o0.maximize else 1.0
    leader = min(fits, key=lambda x: sign * (x.scores[0].value or 0.0))  # fits all have a value
    tied = [x for x in fits if x.tied_with_best]

    def tail(x: Ranked) -> str:
        e = by[x.candidate]
        bits = [f"API cost {usd(e.calls.cost_per_10k_usd)} per 10k"] if e.calls.cost_per_10k_usd is not None else []
        bits += [f"p90 {_p90(e):.0f}ms"] if _p90(e) else []
        return f" ({', '.join(bits)})" if bits else ""

    limits = [k for k, v in (("p90", task.constraints.latency_p90_ms), ("API cost", task.constraints.cost_per_10k_usd), ("labels", task.constraints.min_labels)) if v is not None]
    pre = f"Among the models within the constraints ({', '.join(limits)}), " if limits else ""
    parts = [f"{pre}{leader.candidate} has the {'highest' if o0.maximize else 'lowest'} {o0.label}, {fmt(task.kind, o0, leader.scores[0])}{tail(leader)}."]
    others = [x.candidate for x in tied if x is not leader]
    if others:
        parts.append(f"Its interval overlaps with {', '.join(others)}: the objective cannot tell them apart; interval overlap does not establish equivalence.")
        unlike = unlike_among_tied(ranked, scored) if "latency" in task.ties else None
        words = [t.label if not isinstance(t, str) else "API cost" if t == "cost" else "p90 latency"
                 for t in task.ties if not (t == "latency" and unlike)]
        if not task.ties:
            parts.append("task.py names no tiebreak, so they are listed by name, unordered.")
        elif first is not leader:
            parts.append(f"Ordered by task.py's tiebreak ({', then '.join(words)}), {first.candidate} comes first{tail(first)}.")
        if unlike:
            said = unlike.en(task.id)
            parts.append(said[0].upper() + said[1:] + ".")
    for x in excluded:
        parts.append(f"{x.candidate} breaks a constraint and is left out ({', '.join(x.excluded)}).")
    top_acc = max(scored, key=lambda e: (e.accuracy.value or 0.0) if e.accuracy else 0.0)
    if top_acc.accuracy:
        parts.append(f"The highest raw accuracy (dev) is {top_acc.candidate.name}'s, {pct(top_acc.accuracy.value)}{band(top_acc.accuracy.interval)}.")
    sel = next((s for s in by[leader.candidate].selective if s.target_accuracy == o0.params.get("target_accuracy")), None)
    if sel is not None:  # the primary keeps an accuracy on what it answers
        target, need = sel.target_accuracy, sel.labels_needed
        if need and need > 5000:
            parts.append(f"Its sure accuracy is close to the target: showing it is {pct(target)} or more takes over 5,000 labels.")
        elif need:
            parts.append(f"Showing its sure accuracy is {pct(target)} or more takes about {need:,} more labels at the same error rate.")
    return " ".join(parts)


def objectives_table(task: Task, scored: list[Evaluation], ranked: list[Ranked]) -> list[str]:
    """Every objective per candidate, best first, with the constraints."""
    if not scored:
        return []
    objs = task.objectives
    floors = {e.candidate.name: e.floors for e in scored}
    head = "| model | " + " | ".join(o.label for o in objs) + " | rule | constraints |"
    L = ["", "## Objectives and constraints", "", head, "|---|" + "---|" * (len(objs) + 2)]
    for x in ranked:
        thr = x.scores[0].chosen
        L.append(
            f"| {x.candidate}{' =' if x.tied_with_best else ''} | " + " | ".join(fmt(task.kind, o, sc) for o, sc in zip(objs, x.scores))
            + f" | {num(thr) if thr is not None else '—'} | {', '.join(x.excluded) or 'met'}{_floors(floors.get(x.candidate, []))} |"
        )
    L += ["", "= marks the models whose interval on the primary objective (leftmost) overlaps the best one's; task.py's tiebreak "
          "orders them (its objectives read the way the primary sets; latency is p90, compared only when all were measured alike; "
          "API cost per 10k, the Calls section), and without one they are listed by name. Every objective is measured on the answers. The threshold is the min probability (Coverage) or P(positive) cut (on a yes/no question, every objective but Coverage and AUROC) the primary objective sets, among those that keep the task's floors (min_precision, "
          "min_recall) where it sets any; their shares are out of fold, so they can pass a floor a little."]
    return L


def _floors(fs: list[Floor]) -> str:
    """The floors' shares out of fold, beside the constraints."""
    return f" ({', '.join(f'{f.what} {pct(f.rate)}' for f in fs)})" if fs else ""


def weights_table(task: Task, scored: list[Evaluation], ranked: list[Ranked], preds: dict[str, metrics.Preds]) -> list[str]:
    """With ExpectedLoss or a loss table as the objective: the candidates tied at the top with its weights halved and doubled."""
    from .weights import decides, sensitivity, top

    moved = sensitivity(task, {e.candidate.name: preds[e.candidate.name] for e in scored if e.candidate.name in preds})
    if not moved:
        return []
    now = top(ranked)
    L = ["", "## With other weights", "", "| weights | tied at the top |", "|---|---|",
         f"| as set: {task.primary.label} | {', '.join(now) or '—'} |"]
    L += [f"| {'halved' if r.factor < 1 else 'doubled'}: {r.objective.label} | {', '.join(r.tied) or '—'} |" for r in moved]
    L += ["", ("**The candidates tied at the top change: these weights decide the choice.** " if decides(now, moved)
           else "Halving or doubling the weights leaves the candidates tied at the top as they are. ")
          + "The weights are the task owner's to set; s1flow has no default. Re-ranked from the recorded answers, nothing asked again."]
    return L


def pareto(o0: Objective, ranked: list[Ranked], by: dict[str, Evaluation]) -> set[str]:
    """Candidates no other one beats on all of: the primary objective, API cost per 10k, p90."""
    pts: dict[str, tuple[float, float, float]] = {}
    for x in ranked:
        v, e = x.scores[0].value, by[x.candidate]
        if v is None:
            continue
        cost, p90 = e.calls.cost_per_10k_usd, _p90(e)
        pts[x.candidate] = (-v if o0.maximize else v, float("inf") if cost is None else float(cost), float(p90 or float("inf")))
    beats = lambda b, a: all(x <= y for x, y in zip(b, a)) and any(x < y for x, y in zip(b, a))
    return {m for m, a in pts.items() if not any(beats(b, a) for b in pts.values())}


def render(task: Task, variant: str, evs: list[Evaluation], preds: dict[str, metrics.Preds], scope: evalset.Scope = "dev") -> str:
    sf = evalset.current(task)
    cases = {cid: c for cid, c in task.load_cases().by_id().items() if sf.scored(cid, scope)}
    kind = task.kind
    own = kind.report[0]  # the kind's own number, beside its accuracy
    box = kind.type == "box"
    read = kind.type in ("text", "number", "date")
    first = next((e for e in evs if e.n), None)
    labelled = [c for c in task.load_cases().labelled() if sf.scored(c.id, scope)]
    multi = kind.type == "multichoice"
    several = kind.type == "boxes"
    labels = (Counter(k for c in labelled for k in c.label) if multi  # how many cases each option applies to
              else Counter(str(c.label) for c in labelled) if not (box or read or several or kind.type == "estimate") else Counter())
    absent = sum(c.label is False for c in labelled)
    about = (f" (right at IoU {kind.iou:g} or more" + (f"; {absent} with no target" if absent else "") + ")" if box
             else f" ({sum(len(c.label) for c in labelled)} boxes; {sum(not c.label for c in labelled)} cases with none)" if several
             else f" ({len(labelled) - absent} with a value, {absent} with none)" if read
             else f" (right within {getattr(kind, 'tolerance'):g} of the label)" if kind.type == "estimate"
             else f" ({', '.join(f'{k} {v}' for k, v in labels.most_common(8))}" + (", more" if len(labels) > 8 else "") + ")")
    sel0 = first.selective[0] if first and first.selective else None
    # Coverage is shown where the task asks for it: at a target nobody set, it reads as a requirement
    covered = any(o.name == "coverage" for o in task.objectives)
    scored, ranked = compared(task, evs)
    L: list[str] = [
        f"# {task.id}" + (f" · {variant}" if variant != "base" else ""),
        "",
        f"{dt.date.today()} · {len(labelled)} labelled {scope} cases"
        + about
        + f" · split: {first.split if first else '—'} · source: {task.source}",
        "",
        headline(task, evs, scored, ranked),
        *(["", f"Note: {note[0].upper()}{note[1:]}."] if (note := leans_high([variant], scope)) else []),
        "",
        "## Comparison",
        "",
        "| model | scored | " + " | ".join(METRICS[name].label for name in ("accuracy", own, kind.separation, "ece"))
        + (" | coverage | sure accuracy (lower bound)" if covered else "") + " | refused | failed |",
        "|---|---|---|---|---|---|" + ("---|---|" if covered else "") + "---|---|",
    ]
    for e in evs:
        f = e.failures
        if not e.n or not e.selective:
            L.append(f"| {e.candidate.name} | 0 | — | | | |{' | |' if covered else ''} {f.unsupported}/{f.calls} calls | {f.failed}/{f.calls} |")
            continue
        s = e.selective[0]
        flag = "" if e.probabilities else " ※"
        acc = e.accuracy or Estimate(value=None)
        L.append(
            f"| {e.candidate.name}{flag}{' ✕' if f.missing else ''} | {e.n} | {pct(acc.value, 1)}{band(acc.interval)} | {num(e.measures[own].value if own in e.measures else None)} | {num(sep.value if (sep := getattr(e, kind.separation)) else None)} | {num(e.ece)} "
            + (f"| {pct(s.coverage.value)}{band(s.coverage.interval)} | {pct(s.accuracy, 1)} ({pct(s.lower, 1)}) " if covered else "")
            + f"| {pct(f.refusal_rate(e.n), 1)} ({f.refused_cases}/{e.n}) | {f.failed}/{f.calls} |"
        )
    L += left_out(task, evs)
    L += ["", "Answered by: " + "; ".join(
        f"{e.candidate.name} = {e.answered_by}" + (f" (also {', '.join(v for v in e.answered_by_all if v != e.answered_by)})" if len(e.answered_by_all) > 1 else "")
        for e in evs if e.answered_by
    ) + ". To compare versions, run each by name: `s1flow run <task> --models jev:1.14`."]
    L += objectives_table(task, scored, ranked)
    L += weights_table(task, scored, ranked, preds)
    L += calls_table(task, evs, ranked)
    L += time_table(evs)
    L += [
        "",
        (f"Coverage: answering the most probable first, the largest share whose sure accuracy keeps the target {pct(sel0.target_accuracy) if sel0 else ''}. "
         "The cut is chosen on each CV fold's fit side and measured on its eval side. The lower bound is a one-sided 95% Clopper-Pearson; " if covered else "")
        + "[ ] is a 95% bootstrap interval.",
        "Scored: every labelled dev case the model answered or refused; held-out test results come only when a candidate is adopted. "
        "Refused: the share of the scored cases the model refused or does not support, each counted as no answer (wrong, and never sure). Failed counts calls.",
    ]
    if any(not e.probabilities for e in evs):
        L.append("※ a model that returns no distribution (one answer): its probability is 1 for every answer"
                 + (", so the coverage is all or nothing." if covered else "."))
    if box:
        L.append(f"Box: right at IoU {kind.iou:g} or more with the label's box. The probability is what jev returns; for an LLM, the agreement (IoU) of its repeated boxes. AUROC and ECE say how well that probability separates right from wrong."
                 + (" Where the label says the target is not in the picture, right is an answer of no box, as sure as the model says nothing is there." if absent else ""))
    if read:
        L.append("Value read: right when it equals the label, or when nothing was read from a case labelled as holding none. The probability is the "
                 "model's: P(nothing there) for an answer of none, else P(something there) times its confidence in the value; 1 when it gives neither.")
    if several:
        L.append(f"Boxes: right when every box of the label has an answer box of its own at IoU {kind.iou:g} or more and no answer box is left over. "
                 "The probability is that of the whole set: each slot's presence or absence and each box's confidence as the model gives them, multiplied; 0 where it says there "
                 "are more than it gave. Box F1, precision and recall count every box of every case; count error is how far the number of boxes is off.")
    if multi:
        L.append("Multichoice: every option the model gives 0.5 or more, right when that set is exactly the label's. The probability is that of the "
                 "whole set: each option's own yes or no, multiplied. Option F1, precision and recall count every option of every case.")
    if kind.separation == "aurc":
        L.append("AURC: the answers taken most probable first, the error rate of the first k, averaged over every k. Lower is better: "
                 "the probability puts the wrong answers last.")
    if kind.type == "estimate":
        L.append(f"Estimate: right within {getattr(kind, 'tolerance'):g} of the label. What stands in for a probability is how narrow the p10 - p90 "
                 "interval is against the question's range (1: a point, 0: the whole range). AUROC and ECE say how well that separates right from wrong.")
    if any(e.failures.unsupported for e in evs):
        L.append("Refused: inputs the model did not take (question type, image, audio, video, PDF, length limits) and answers it declined to give. "
                 "The model's limit, not a failed call: the candidate is kept, and the case stays in every denominator.")
    if any(e.failures.data_errors for e in evs):
        L.append("Data errors: " + ", ".join(f"{e.candidate.name} {e.failures.data_errors}" for e in evs if e.failures.data_errors)
                 + ". The task's, not the model's (a missing image file, a state written wrong): counted neither as scored nor as failed.")

    if any(e.error_loss_threshold for e in evs):
        L += [
            "",
            "## Threshold",
            "",
            f"The threshold with the lowest total loss, chosen by CV, a miss (a positive read as negative) losing {task.error_losses[0]:g} and a false alarm {task.error_losses[1]:g}.",
            "",
            "| model | accuracy at 0.5 | accuracy tuned | misses | false alarms | threshold chosen (median) | threshold chosen on dev |",
            "|---|---|---|---|---|---|---|",
        ]
        for e in evs:
            if e.error_loss_threshold and e.accuracy:
                t = e.error_loss_threshold
                L.append(f"| {e.candidate.name} | {pct(e.accuracy.value, 1)} | {pct(t.accuracy, 1)} | {t.misses} | {t.false_alarms} | {t.median:.2f} | {t.chosen:.2f} |")

    for e in evs:
        if e.sweep:
            L += ["", f"## Misses and false alarms by threshold ({e.candidate.name})", "", "| threshold | misses | false alarms |", "|---|---|---|"]
            for row in e.sweep:
                L.append(f"| {row.threshold:.2f} | {row.misses} ({pct(row.misses / row.positives if row.positives else None)}) | {row.false_alarms} ({pct(row.false_alarms / row.negatives if row.negatives else None)}) |")

    if any(e.test for e in evs):
        L += ["", "## Test (read once, at the end)", "", "| model | cases | accuracy |" + (" coverage | sure accuracy |" if covered else "") + " primary objective |",
              "|---|---|---|---|" + ("---|---|" if covered else "")]
        for e in evs:
            if e.test:
                held = e.test
                L.append(f"| {e.candidate.name} | {held.n} | {pct(held.accuracy, 1)} |" + (f" {pct(held.coverage)} | {pct(held.sure_accuracy, 1)} |" if covered else "")
                         + f" {num(held.primary.value, 3)} |")

    L += ["", f"## Wrong at a high probability ({metrics.HIGH_CONF} or more)", ""]
    any_err = False
    for e in evs:
        if not e.high_confidence_errors:
            continue
        any_err = True
        L += [f"**{e.candidate.name}** ({len(e.high_confidence_errors)})", "", "| id | label | answer | probability | case |", "|---|---|---|---|---|"]
        for h in e.high_confidence_errors[:8]:
            L.append(f"| {h.id} | {h.label} | {h.predicted} | {h.probability:.2f} | {show(cases[h.id])} |")
        L.append("")
    if not any_err:
        L.append("None.")

    L += unsure_or_wrong_counts(evs, preds, cases)
    if not box:
        L += disagreements(task, preds, cases)
    return "\n".join(L) + "\n"


def unsure_or_wrong(pr: metrics.Preds, cases: dict[str, Case]) -> list[dict[str, Any]]:
    """Every scored case the model got wrong, or answered under metrics.HIGH_CONF: the mistakes a rewrite of the
    question works from, in the cases file's order (which to read first is the reader's call, the Skill's). Each with
    the label, the answer and its probability, and the three likeliest answers of its distribution (choice, score)."""
    p = pr.pairs
    at = {cid: i for i, cid in enumerate(pr.ids)}
    out = []
    for cid in cases:  # the cases file's order
        if (i := at.get(cid)) is None or (p.correct[i] and p.probability[i] >= metrics.HIGH_CONF):
            continue
        label, said = measure.shown(p, i)
        top: list[tuple[str, float]] = []
        if p.ok[i] and p.distribution is not None and p.measured in ("choice", "score"):
            names = p.options if len(p.options) == p.distribution.shape[1] else [str(k) for k in range(p.distribution.shape[1])]
            top = sorted(((n, round(float(x), 3)) for n, x in zip(names, p.distribution[i])), key=lambda t: -t[1])[:3]
        out.append({"id": cid, "label": label, "answer": said if p.ok[i] else "no answer", "right": bool(p.correct[i]),
                    "probability": round(float(p.probability[i]), 3), "top": top})
    return out


def unsure_or_wrong_counts(evs: list[Evaluation], preds: dict[str, metrics.Preds], cases: dict[str, Case]) -> list[str]:
    """How many cases each model got wrong, or right under metrics.HIGH_CONF; the cases themselves are in the JSON."""
    L = ["", f"## Wrong, or right under {metrics.HIGH_CONF}", ""]
    for e in evs:
        rows = unsure_or_wrong(preds[e.candidate.model], cases) if e.n else []
        if rows:
            wrong = sum(not d["right"] for d in rows)
            L.append(f"- {e.candidate.name}: {wrong} wrong, {len(rows) - wrong} right under {metrics.HIGH_CONF}, of {e.n}")
    if len(L) == 3:
        return [*L, "None."]
    return [*L, "", "Each one, with the label, the answer, its probability and the three likeliest answers: `unsure_or_wrong` "
            "in the JSON beside this file; `cases` there holds each case's state and its rationale."]


def disagreements(task: Task, preds: dict[str, metrics.Preds], cases: dict[str, Case]) -> list[str]:
    preds = {m: p for m, p in preds.items() if p.ids}  # a model that answered nothing has no verdicts
    if len(preds) < 2:
        return []
    common = set.intersection(*(set(p.ids) for p in preds.values()))
    decided: dict[str, dict[str, tuple[bool | str, float]]] = {}
    for m, p in preds.items():
        for i, cid in enumerate(p.ids):
            if cid in common and cid in cases and p.pairs.ok[i]:  # a refused case gave no verdict
                decided.setdefault(cid, {})[m] = (measure.written(p.pairs, p.pairs.value[i]), float(p.pairs.probability[i]))
    split = [cid for cid, d in decided.items() if len({v for v, _ in d.values()}) > 1]
    if not split:
        return ["", "## Cases the models disagree on", "", "None."]
    label = {cid: measure.written(p.pairs, p.y[i]) for p in preds.values() for i, cid in enumerate(p.ids)}
    names = list(preds)
    L = ["", f"## Cases the models disagree on (12 of {len(split)})", "", "| id | label | " + " | ".join(names) + " | case |", "|---|---|" + "---|" * len(names) + "---|"]
    for cid in sorted(split, key=lambda c: -max(cf for _, cf in decided[c].values()))[:12]:
        cells = [f"{decided[cid][m][0]} ({decided[cid][m][1]:.2f})" if m in decided[cid] else "—" for m in names]
        L.append(f"| {cid} | {label[cid]} | " + " | ".join(cells) + f" | {show(cases[cid])} |")
    return L


def _dur(seconds: float) -> str:
    return f"{seconds:.0f} s" if seconds < 90 else f"{seconds / 60:.0f} min" if seconds < 5400 else f"{seconds / 3600:.1f} h"


def calls_table(task: Task, evs: list[Evaluation], ranked: list[Ranked]) -> list[str]:
    """What the calls took, per candidate: latency per call and API cost per 10,000 cases, with where that cost
    came from, and the frontier of the primary objective against them (among `ranked`, `compared`'s)."""
    rows = [e for e in evs if e.n]
    if not rows:
        return []
    budget = task.constraints.latency_p90_ms
    frontier = pareto(task.primary, ranked, {e.candidate.name: e for e in rows})
    L = [
        "", "## Calls (latency and API cost)", "",
        "| model | calls | p50 | p90 | p99 | max | spread (p99/p50) | retried | concurrency |" + (f" p90 ≤ {budget:.0f}ms |" if budget is not None else "")
        + " API cost per 10k | source | frontier |",
        "|---|---|---|---|---|---|---|---|---|" + ("---|" if budget is not None else "") + "---|---|---|",
    ]
    caveats: set[str] = set()
    for e in rows:
        c, t = e.calls, e.calls.latency
        spent = f" {usd(c.cost_per_10k_usd)} | {SOURCE[c.cost_source]} | {'○' if e.candidate.name in frontier else ''} |"
        if t is None:
            L.append(f"| {e.candidate.name} | 0 | — | — | — | — | — | — | — |" + (" — |" if budget is not None else "") + spent)
            continue
        conc = ", ".join(map(str, t.concurrency)) or "unknown"
        if t.concurrency_unknown and t.concurrency:
            conc += f" ({t.concurrency_unknown} unknown)"
        if t.p99_ms is None:
            caveats.add("few")
        if len(t.concurrency) > 1 or t.concurrency_unknown:
            caveats.add("mixed")
        fit = "" if budget is None else " ✓ |" if t.p90_ms <= budget else " ✗ |"
        p99 = "—" if t.p99_ms is None else f"{t.p99_ms:.0f} ms"
        L.append(
            f"| {e.candidate.name} | {t.n} | {t.p50_ms:.0f} ms | {t.p90_ms:.0f} ms | {p99} | {t.max_ms:.0f} ms "
            f"| {num(t.spread, 1)} | {t.retried} | {conc} |{fit}{spent}"
        )
    L += ["", "Measured on the calls, not the answers: never an objective, only the constraints and the order of candidates the "
          "objectives tie (the p90 of each case's slowest call, then API cost). Frontier ○: no other model beats it on all three of "
          "the primary objective, API cost per 10k and p90.",
          "Latency is the time from sending to receiving one call that answered (the round trip from here included), without "
          "retries or the wait before them, timed on a sample of the dev cases asked one call at a time, model after model "
          "(`s1flow run`), since many calls at once read slower. The other answers were collected side by side and carry "
          "no latency. A sample case whose answer was not timed alone shows none until `s1flow run <task>` times it again."]
    if "few" in caveats:
        L.append(f"p99 and spread show — under {metrics.TAIL_CALLS} timed calls: with fewer, at most one call lies above the p99, so it "
                 "reads low. The latency limit and the frontier read the p90.")
    if "mixed" in caveats:
        L.append("Some calls were made at another concurrency, or at one not recorded.")
    if note := cost_note([(e.candidate.name, e.calls.cost_source, e.calls.price.as_of if e.calls.price else None, e.calls.cost_unknown) for e in rows]):
        L.append(note)
    return L


def time_table(evs: list[Evaluation]) -> list[str]:
    rows = [e for e in evs if e.n and e.calls.throughput]
    if not rows:
        return []
    L = ["", "## API cost and time for these cases", "", "| model | API cost, total | time | per 10k (estimate) | concurrency |", "|---|---|---|---|---|"]
    for e in rows:
        t = e.calls.throughput
        assert t is not None
        kind = "measured" if t.measured else "estimated"
        L.append(
            f"| {e.candidate.name} | {usd(e.calls.cost_total_usd)} | {_dur(t.seconds)} ({kind}, {t.calls} calls) "
            f"| {_dur(10_000 / t.per_min * 60)} | {t.concurrency} |"
        )
    L += ["", "Measured: the wall time of a run that called every case outside the latency sample itself. Otherwise estimated: the latency sample's mean time per call, times the calls, divided by the concurrency the answers were collected at. The time depends more on the concurrency and the provider's rate limit than on the model."]
    return L


REPORT = "s1flow/report@1"  # <out>/<variant>.json


def write(task: Task, variant: str, out: Path, scope: evalset.Scope = "dev") -> str:
    """<out>/<variant>.md and <variant>.json from every run on the variant's question, scored on the cases of `scope`
    (evalset.Scope); the Markdown is returned."""
    data_digest = task.data_digest
    contract_digest = task.evaluation_contract_digest
    adapter_digest = task.input_adapter_digest
    names = available_models(task, variant)
    preds = {m: metrics.load(task, variant, m, scope=scope) for m in names}
    evs = [metrics.evaluate(task, preds[m], variant=variant) for m in names]
    md = render(task, variant, evs, preds, scope)
    sf = evalset.current(task)
    cases = {cid: c for cid, c in task.load_cases().by_id().items() if sf.scored(cid, scope)}
    listed = {e.candidate.name: unsure_or_wrong(preds[e.candidate.model], cases) for e in evs if e.n}
    out.mkdir(parents=True, exist_ok=True)
    charts = {e.candidate.name: metrics.chart_data(task, preds[e.candidate.model], e) for e in evs}
    saved = {"schema": REPORT, "task": task.id, "variant": variant, "scope": scope, "at": clock.now(),
             "data_digest": data_digest, "evaluation_contract_digest": contract_digest, "input_adapter_digest": adapter_digest,
             "evaluations": [e.model_dump(mode="json") for e in evs],
             "unsure_or_wrong": listed,
             "cases": {cid: {"case": cases[cid].text, "state": json.loads(json.dumps(cases[cid].state, default=str)),
                             "rationale": cases[cid].rationale}
                       for cid in sorted({d["id"] for rows in listed.values() for d in rows})},
             "charts": {name: values.model_dump(mode="json") for name, values in charts.items()}}

    (out / f"{variant}.md").write_text(md)
    (out / f"{variant}.json").write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    return md
