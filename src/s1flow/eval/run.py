"""Call the models and append to runs/<task>/<variant>/<model>.jsonl.

The file is append-only: one `PredictionRecord` per case asked (records.py), stamped with the
prompt hash, the model that actually answered (`answered_by`) and the time. A version asked for by
name (`jev:1.14`) is a run of its own, `jev:1.14.jsonl`: under an alias (`jev`) the answering version can
change between lines. Readers pick the lines for the current prompt and one answering model
(records.select), so nothing is ever overwritten and a failed run only adds failure lines; a rerun asks again the
cases only an earlier answering model answered. A ConfigError (a missing key) stops the run instead:
it is not the case's outcome.

Every call goes through the model-calling layer (`AsyncClient.responses.create`), wrapped in a cache:
the `Response` is kept under sha256(model id, request) in .cache/answers/, so a rerun
with the same settings costs nothing. Whatever a call ends with is recorded as its outcome, never raised.

A run asks in two steps. First the latency sample (`latency_sample`): a few dozen dev cases, the same for every
model, asked one call at a time, model after model, so nothing else is in flight while one is timed. Then the
rest of the cases, every model side by side, each at its own concurrency (or `--concurrency`'s), with the provider
path's retries per call; the candidates of one model share its concurrency. Only a call made in the sample records
its latency (`latency_ms`, marked `timed`): a call made beside others records none, so parallel answering never shows
up as a model's speed.
"""

import asyncio
import hashlib
import json
import sys
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..client import AsyncClient
from ..client.answers import Response
from ..client.identity import digest, execution_digest, request_digests, require_provider_revision, model_digest
from ..client.models import DecisionModel, ModelSpec
from ..client.questions import Questions
from ..client.state import State
from ..core import clock
from ..core.errors import ConfigError, DataError, NotFound, S1flowError
from .candidate import Candidate
from . import data, evalset, records
from .records import PredictionRecord
from .cases import Case
from .task import Task


def prompt_hash(questions: Questions) -> str:
    """The prompt as the model sees it: questions, options, instructions."""
    payload = json.dumps({k: q.model_dump() for k, q in questions.items()}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


class Cached(BaseModel):
    """One cached call (.cache/answers/): the Response, how many calls were in flight to the model when it was made,
    and whether it was timed: made in a latency sample, the only call in flight."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    schema_: Literal["s1flow/cached@1"] = Field(default="s1flow/cached@1", alias="schema")
    response: Response
    concurrency: int | None = None
    timed: bool = False

    def dump(self) -> str:
        return self.model_dump_json(by_alias=True)


def cache_path(cache_dir: Path, key: str) -> Path:
    return cache_dir / "answers" / key[:2] / f"{key}.json"


async def call(
    cache_dir: Path, client: AsyncClient, model: DecisionModel, state: State, questions: Questions, fresh: bool = False,
    concurrency: int | None = None, *, spec: ModelSpec, timed: bool = False,
) -> tuple[Cached, bool]:
    """A cached call keeps the latency and concurrency of the call that made it. A `timed` call (the latency sample)
    reads the cache only when the cached call was timed too, so a latency measured beside other calls is never
    taken for one measured alone."""
    require_provider_revision(spec)
    paths = [cache_path(cache_dir, key) for key in request_digests(spec, state, questions)]
    found = None if fresh else next((p for p in paths if p.exists()), None)  # an earlier release's key too
    if found is not None:
        try:
            hit = Cached.model_validate_json(found.read_text())
        except ValidationError:  # not a failed call: recorded as one, it would stay failed until --fresh
            raise ConfigError(f"{found}: an answer cached in an older shape; rewrite the cache entry "
                              "by rerunning with --fresh, or explicitly remove this entry before rerunning") from None
        if hit.timed or not timed:
            return hit, True
    d = await client.responses.create(model=model, state=state, questions=questions)
    got = Cached(response=d, concurrency=concurrency or model.concurrency, timed=timed)
    path = paths[0]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(got.dump())
    return got, False


def run_path(task: Task, variant: str, model_name: str) -> Path:
    return task.where.runs_dir / task.id / variant / f"{model_name}.jsonl"


def _run_digest(task: Task, candidate: Candidate) -> str:
    """The run's records and its .meta.json (the call conditions requested and measured), by file name: sha256, or None."""
    path = run_path(task, candidate.variant, candidate.model)
    return digest({file.name: hashlib.sha256(file.read_bytes()).hexdigest() if file.exists() else None
                   for file in (path, path.with_suffix(".meta.json"))})


def _binding(resolve: Callable[[str], ModelSpec], model: str) -> str:
    try:
        spec = resolve(model)
    except S1flowError:
        return "unresolved"  # no longer in the line-up
    return execution_digest(spec, "")


@dataclass(frozen=True)
class Conditions:
    """What scoring saved runs depends on, as digests. Taken before the runs are read (`now`) and again after
    (`changed`), so a comparison or a ranking is not trusted when any of it moved in between. `resolve` reads a model
    from the line-up the caller uses (Lineup.resolved, Connections.resolved)."""

    candidates: tuple[Candidate, ...]
    data: str  # Task.data_digest
    input_adapter: str  # Task.input_adapter_digest
    evaluation_contract: str  # Task.evaluation_contract_digest
    bindings: dict[str, str]  # model -> execution_digest(spec, ""), or "unresolved"
    runs: dict[str, str]  # candidate name -> its run's digest

    @classmethod
    def now(cls, task: Task, candidates: Iterable[Candidate], resolve: Callable[[str], ModelSpec]) -> "Conditions":
        cands = tuple(candidates)
        return cls(
            candidates=cands, data=task.data_digest, input_adapter=task.input_adapter_digest,
            evaluation_contract=task.evaluation_contract_digest,
            bindings={c.model: _binding(resolve, c.model) for c in cands},
            runs={c.name: _run_digest(task, c) for c in cands},
        )

    def changed(self, task: Task, resolve: Callable[[str], ModelSpec]) -> str | None:
        """What is no longer as it was, for a message ("input data or labels and the runs of m"); None: nothing."""
        now = Conditions.now(task, self.candidates, resolve)
        what = [label for label, was, is_ in (
            ("input data or labels", self.data, now.data),
            ("the input adapter", self.input_adapter, now.input_adapter),
            ("the evaluation contract", self.evaluation_contract, now.evaluation_contract),
        ) if was != is_]
        if moved := [m for m, was in self.bindings.items() if now.bindings[m] != was]:
            what.append(f"the execution conditions of {', '.join(moved)}")
        if moved := [c for c, was in self.runs.items() if now.runs[c] != was]:
            what.append(f"the runs of {', '.join(moved)}")
        return " and ".join(what) or None


def ask_again(task: Task, missing: list[tuple[str, str]]) -> str:
    """The command that asks (model, variant) pairs the cases they have no answer to: a run skips the answered and refused."""
    names = dict.fromkeys(Candidate(model=m, variant=v).name for m, v in missing)
    return f"s1flow run {task.id} --models {','.join(names)}"


def require_labels(task: Task, cases: list[Case]) -> None:
    """Refuse labels the question cannot score before any call, and before the held-out test share is drawn from them."""
    if wrong := data.label_errors(task, cases):
        raise DataError(f"{task.id}: {len(wrong)} labels the question cannot score, so no model is asked: "
                        f"{'; '.join(wrong[:3])}{' …' if len(wrong) > 3 else ''} (s1flow cases check {task.id} lists them all)")


LATENCY_SAMPLE = 30  # cases per model asked one call at a time, whose latency the reports read (`latency_sample`)


def latency_sample(task: Task, cases: list[Case]) -> set[str]:
    """The ids of the cases a run times: LATENCY_SAMPLE labelled cases outside the held-out test share (reports read
    latency on the dev cases), picked by a hash of their id, so every model is timed on the same cases and a case
    added later moves at most one of them."""
    test = set(evalset.current(task).ids("test")) if evalset.path(task).exists() else set()
    dev = sorted((c.id for c in cases if c.label is not None and c.id not in test),
                 key=lambda cid: hashlib.sha256(cid.encode()).hexdigest())
    return set(dev[:LATENCY_SAMPLE])


@dataclass
class _ModelRun:
    """One model's run on a task, ready to ask (`_prepare`): `timed` asks its latency sample, then `rest` the other
    cases and writes the run's .meta.json."""

    task: Task
    name: str
    spec: ModelSpec
    client: AsyncClient
    model: DecisionModel
    width: int  # calls in flight to the model while the rest are asked
    gate: asyncio.Semaphore  # holds the calls to the model to `width`, shared by every candidate of it (`run`)
    fresh: bool
    questions: Questions
    out: Path
    base: Callable[[Case], dict[str, Any]]
    inputs: dict[str, State]
    again: set[str]  # asked past the cache: another answering model's answer is cached for them
    sample: list[Case]  # the latency sample's cases not yet timed, in case order
    others: list[Case]  # the rest still to ask, in case order
    stats: dict[str, int]
    done: int = 0

    async def _ask(self, cases: list[Case], *, timed: bool) -> tuple[list[PredictionRecord], float]:
        """Ask `cases` (timed: one call at a time) and append their records in case order, whatever order the calls
        ended in; the records, and the wall time it took in seconds."""
        sem = asyncio.Semaphore(1) if timed else self.gate
        stats, task = self.stats, self.task

        async def one(case: Case) -> PredictionRecord:
            now = clock.now  # stamped when the call ends
            async with sem:
                try:
                    state = self.inputs[case.id] if case.id in self.inputs else task.model_state(case)
                    got, hit = await call(task.where.cache_dir, self.client, self.model, state, self.questions,
                                          self.fresh or case.id in self.again, 1 if timed else self.width,
                                          spec=self.spec, timed=timed)
                    rec = records.from_response(self.base(case) | {"at": now()}, got.response, task.question_id, hit,
                                                got.concurrency, timed=got.timed)
                    stats["cached" if hit else "calls"] += 1
                except ConfigError:
                    raise
                except Exception as e:  # every outcome is recorded (records.from_exception), none is raised
                    rec = records.from_exception(self.base(case) | {"at": now()}, e)
                    stats[{"unsupported": "unsupported", "rejected": "rejected", "data_error": "data_errors"}.get(rec.outcome, "errors")] += 1
            self.done += 1
            if self.done % 25 == 0:
                print(f"  {self.name}: {self.done}/{len(self.sample) + len(self.others)}", file=sys.stderr)
            return rec

        t0 = time.perf_counter()
        recs = await asyncio.gather(*(one(c) for c in cases))
        seconds = time.perf_counter() - t0
        if recs:
            self.out.parent.mkdir(parents=True, exist_ok=True)
            with self.out.open("a") as f:
                f.writelines(r.line() + "\n" for r in recs)
        return recs, seconds

    async def timed(self) -> None:
        recs, seconds = await self._ask(self.sample, timed=True)
        self.stats["timed"] = sum(1 for r in recs if r.timed)
        self.stats["seconds"] += round(seconds)

    async def rest(self) -> dict[str, int]:
        before = dict(self.stats)
        _, seconds = await self._ask(self.others, timed=False)
        self.stats["seconds"] += round(seconds)
        calls, cached = (self.stats[k] - before[k] for k in ("calls", "cached"))
        measured = {"seconds": round(seconds), "calls": calls, "concurrency": self.width} if calls and not cached else None
        _write_meta(self.out.with_suffix(".meta.json"), self.stats, measured, self.width, self.spec)
        return self.stats


def _prepare(
    task: Task, model_name: str, *, limit: int | None, variant: str, fresh: bool, concurrency: int | None,
    gates: dict[str, asyncio.Semaphore],
) -> _ModelRun:
    """`gates`: one per model (model_digest), shared by the candidates that call it, so they keep to its width together."""
    spec = task.where.lineup().resolved(model_name)
    require_provider_revision(spec)
    cases = task.load_cases().all()[:limit] if limit else task.load_cases().all()
    require_labels(task, cases)
    evalset.fix(task)  # the CLI shows what it did
    client = task.where.client()
    model = client.connections.build(spec, name=model_name)
    questions = task.questions(variant)
    prompt = prompt_hash(questions)
    out = run_path(task, variant, model_name)
    previous = records.read(out) if not fresh else []
    # Identity is checked per materialized input. An unchanged id/prompt alone is
    # insufficient, and legacy history without an identity never becomes current.
    inputs: dict[str, State] = {}
    identities: dict[str, tuple[str, ...]] = {}  # the current one first, then those earlier releases wrote
    for case in cases:
        try:
            inputs[case.id] = task.model_state(case)
            identities[case.id] = request_digests(spec, inputs[case.id], questions)
        except ConfigError:
            raise
        except Exception:
            pass  # one() records the input error using the normal outcome path
    current = [r for r in previous if r.request_digest and r.request_digest in identities.get(r.id, ()) and r.prompt == prompt]
    selected = records.select(current, prompt)
    refused = {r.id for r in selected.records if r.outcome in records.REFUSED}
    done_before = refused | {r.id for r in selected.records if r.answered}
    # A case another answering model answered (an alias that moved on) and the scored one has not is asked again,
    # past the cache: it holds the other model's answer, which would make that model the scored one again.
    again = {r.id for r in current if r.answered and r.answered_by != selected.answered_by} - done_before
    # The sample is timed again where its answer was not timed alone (answered beside other calls, or by a release
    # that did not time a sample); a refusal has no latency to measure.
    timed_before = refused | {r.id for r in selected.records if r.answered and r.timed}
    to_time = latency_sample(task, cases) - timed_before
    sample = [c for c in cases if c.id in to_time]
    others = [c for c in cases if c.id not in done_before and c.id not in to_time]
    stats = {"calls": 0, "cached": 0, "skipped": len(cases) - len(sample) - len(others), "unsupported": 0, "rejected": 0,
             "errors": 0, "data_errors": 0, "timed": 0, "seconds": 0}
    distribution = model.capabilities.distribution

    def base(case: Case) -> dict[str, Any]:
        return {"id": case.id, "label": case.label, "model": model_name, "variant": variant, "prompt": prompt,
                "distribution": distribution, "request_digest": identities[case.id][0] if case.id in identities else None}

    width = concurrency or model.concurrency
    gate = gates.setdefault(model_digest(spec), asyncio.Semaphore(width))
    return _ModelRun(task=task, name=model_name, spec=spec, client=client, model=model, width=width, gate=gate,
                     fresh=fresh, questions=questions, out=out, base=base, inputs=inputs, again=again, sample=sample,
                     others=others, stats=stats)


async def run_model(
    task: Task, model_name: str, *, limit: int | None, variant: str, fresh: bool = False,
    concurrency: int | None = None,
) -> dict[str, int]:
    """One model: its latency sample, one call at a time, then the rest of its cases. `concurrency` overrides the
    model's own for the rest. The first run on a task fixes its held-out test share (evalset.fix)."""
    r = _prepare(task, model_name, limit=limit, variant=variant, fresh=fresh, concurrency=concurrency, gates={})
    await r.timed()
    return await r.rest()


META = "s1flow/run-meta@1"  # runs/<task>/<variant>/<model>.meta.json


def _write_meta(path: Path, stats: dict[str, int], measured: dict[str, int] | None, concurrency: int, spec: ModelSpec) -> None:
    """The concurrency the run asked the cases outside the latency sample at, and the wall time of the last run that
    asked all of those itself (`measured`). A run that called nothing measured nothing: the earlier concurrency stays."""
    meta = json.loads(path.read_text()) if path.exists() else {"schema": META}
    meta["last"] = stats
    if stats["calls"] or "requested" not in meta:
        meta["requested"] = {"concurrency": concurrency, "declared_concurrency": spec.concurrency, "model_digest": model_digest(spec)}
    if measured is not None:
        meta["measured"] = measured
    path.write_text(json.dumps(meta))


def candidates(task: Task, names: list[str]) -> list[Candidate]:
    """Candidate names (`jev:1.14`, `d1@vercel/policy`) checked before any call: the model and its version in the
    line-up, the variant in the task. A wrong one is a NotFound listing what there is."""
    models = task.where.lineup()
    out = []
    for name in names:
        c = Candidate.parse(name)
        require_provider_revision(models.resolved(c.model))
        if c.variant != "base" and c.variant not in task.variants:
            raise NotFound(f"{task.id} has no variant {c.variant!r}; variants: {', '.join(task.variants) or 'none'}")
        out.append(c)
    return out


async def run(
    task: Task, names: list[str], *, limit: int | None = None, fresh: bool = False, concurrency: int | None = None,
) -> dict[str, dict[str, int]]:
    """Every name is checked before any call (`candidates`). The candidates' latency samples run first, one after
    another and one call at a time, so each timed call is the only one in flight; then the rest of their cases, the
    candidates side by side, each model at its concurrency (or `concurrency`, for all), shared by its candidates."""
    cands = candidates(task, names)
    gates: dict[str, asyncio.Semaphore] = {}
    runs = [_prepare(task, c.model, limit=limit, variant=c.variant, fresh=fresh, concurrency=concurrency, gates=gates)
            for c in cands]
    for r in runs:
        await r.timed()
    return dict(zip((c.name for c in cands), await asyncio.gather(*(r.rest() for r in runs))))
