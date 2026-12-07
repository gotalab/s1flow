"""Execute a PolicySpec only through the Client explicitly supplied by its application."""
import asyncio
import contextlib
import json
import logging
import math
import time
import warnings
from collections.abc import Coroutine, Iterable
from pathlib import Path
from typing import Any, TypeVar
from uuid import uuid4

from ..client import AsyncClient, Client, loop
from ..client.answers import Refusal
from ..client.identity import execution_digest, execution_digests, state_digest
from ..client.models import ModelSpec
from ..client.state import State, has_unprepared_media
from ..core import clock, place
from ..core.errors import ConfigError, DataError, NotFound, ProviderError, Rejected, TimedOut
from . import log as logs
from . import policy_set as policy_sets
from .file import Policies, PolicySpec, Ref, read_file
from .log import AnsweredLog, Decision, FailedLog, FeedbackLog
from .state_shape import mismatch

try:
    from opentelemetry import trace as _otel_trace
    _tracer: Any = _otel_trace.get_tracer('s1flow')
except ImportError:  # pragma: no cover
    _tracer = None

T = TypeVar('T')
_logger = logging.getLogger('s1flow')
# Seconds a policy decision may take when its caller gives no timeout, retries and their waits included. The slowest
# single answer across the bench's models and tasks took 10 s (apps/bench/reports, 2026-12-07); without a limit a
# provider that never answers holds a decision for 4 attempts x 60 s.
DEFAULT_TIMEOUT = 30.0


class DecisionPolicy:
    """Bind a validated execution specification to the application's allowed connections."""

    def __init__(self, spec: PolicySpec, *, client: Client | AsyncClient, log: Path | str | None = None,
                 keep_state: bool = False):
        if not isinstance(client, (Client, AsyncClient)):
            raise ConfigError('DecisionPolicy requires an explicit Client or AsyncClient')
        # Revalidate copies: model_copy(update=...) and mutation of nested dicts bypass pydantic validators.
        self.spec = PolicySpec.model_validate_json(spec.dump())
        self.client = client
        self._aio = client.aio if isinstance(client, Client) else client
        self.log = place.absolute(log, "log") if log is not None else None
        self.keep_state = keep_state
        self.model_spec = self._bind()
        self._told_unrecorded = False

    @property
    def execution_digest(self) -> str:
        return execution_digest(self.model_spec, self.spec.digest)

    def same_execution(self, recorded: str) -> bool:
        """Whether a recorded execution digest is this one's, also as an earlier release wrote it."""
        return recorded in execution_digests(self.model_spec, self.spec.digest)

    def _bind(self) -> ModelSpec:
        connection, wanted = self.spec.connection, self.spec.model_id
        try:
            trusted = self.client.connections.resolved(connection)
            if trusted.id != wanted and ':' not in connection:
                declared = self.client.connections.retrieve(connection).spec
                version = next((name for name, item in (declared.versions or {}).items() if item.id == wanted), None)
                if version is not None:
                    trusted = declared.at(version)
            if trusted.id != wanted:
                raise ConfigError(f'{self.spec.ref}: {connection!r} does not allow model_id {wanted!r}')
        except NotFound as e:
            raise ConfigError(f'{self.spec.ref}: {e}') from None
        return trusted.model_copy(deep=True)

    def decide(self, state: State, case_id: str | None = None, *, timeout: float | None = DEFAULT_TIMEOUT) -> Decision:
        """`timeout`: seconds the whole model call may take, retries and their waits included (`DEFAULT_TIMEOUT` by default). Past
        it the call is cancelled and `TimedOut` is raised (and logged as failed); None waits as long as the retries
        take."""
        self._warn_if_unrecorded()
        return loop.run(self._decide(state, case_id, timeout))

    def adecide(self, state: State, case_id: str | None = None, *,
                timeout: float | None = DEFAULT_TIMEOUT) -> Coroutine[Any, Any, Decision]:
        self._warn_if_unrecorded()  # here, not in the coroutine: under gather the caller's line is gone by then
        return self._decide(state, case_id, timeout)

    def _warn_if_unrecorded(self) -> None:
        """Once per policy, at the caller's line: a decision nothing records can never take a right answer."""
        if self._told_unrecorded or recorded(self.log):
            return
        self._told_unrecorded = True
        warnings.warn(f"{self.spec.ref}: decisions are not recorded: no log= and no OpenTelemetry tracer provider, so "
                      "no right answer can be joined to them and production can't be measured; pass log=PATH "
                      "(decide --log FILE)", stacklevel=3)

    async def _decide(self, state: State, case_id: str | None, timeout: float | None) -> Decision:
        spec = self.spec
        if timeout is not None and (isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0):
            raise ConfigError(f'timeout must be a positive number of seconds, not {timeout!r}')
        started = time.perf_counter()
        try:
            input_digest = state_digest(state)
        except (ValueError, TypeError) as e:
            raise DataError(f"policy input is not finite JSON or prepared media: {e}") from None
        # The span covers the call, so its length is the decision's and the provider's request is under it; an
        # error leaving it sets its status to ERROR and records the exception (the SDK's defaults).
        with (_tracer.start_as_current_span(logs.DECIDE) if _tracer is not None else contextlib.nullcontext()) as span:
            try:
                if has_unprepared_media(state):
                    raise DataError('policy input has a media reference; prepare it explicitly (media.prepare) before deciding')
                if spec.state_schema is not None and (wrong := mismatch(spec.state_schema, state)):
                    raise DataError(f'{spec.ref}: input shape mismatch: {"; ".join(wrong[:3])}')
                try:
                    result = await _within(self._aio.responses.create(model=self.model_spec, state=state,
                                                                      questions={spec.question_id: spec.question}), timeout)
                except _Late:
                    raise TimedOut(f'{spec.ref}: no answer within the {timeout:g}s timeout') from None
                answer = result.answers[spec.question_id]
                if isinstance(answer, Refusal):
                    raise Rejected(f'{spec.ref}: the model refused {spec.question_id}' + (f': {answer.reason}' if answer.reason else ''))
                try:
                    reading = spec.kind.read([answer], spec.rule)
                except ProviderError as e:
                    raise ProviderError(f'{spec.ref}: {spec.question_id}: {e}') from None
            except Exception as e:
                self._write(span, FailedLog(at=clock.now(ms=True), case_id=case_id, state_sha256=input_digest,
                                            policy=spec.ref, policy_digest=spec.digest, error=f'{type(e).__name__}: {str(e)[:300]}'))
                raise
            decision = Decision(**dict(reading), decision_id=str(uuid4()), policy=spec.ref, policy_digest=spec.digest,
                                execution_digest=self.execution_digest, answered_by=result.answered_by,
                                latency_ms=(time.perf_counter() - started) * 1000, response=result)
            self._write(span, AnsweredLog(at=clock.now(ms=True), case_id=case_id, state_sha256=input_digest,
                                          state=state if self.keep_state else None, decision=decision))
            return decision

    def feedback(self, decision_id: str, label: Any, *, policy_digest: str | None = None) -> None:
        """Record a label for an explicit decision ID. Cross-process joins belong to evaluation."""
        record_feedback(self.spec, decision_id, label, log=self.log, policy_digest=policy_digest)

    def _write(self, span: Any, rec: AnsweredLog | FailedLog) -> None:
        """Record a decide event on its span and in the log file. A log file that can't be written loses the record,
        not the decision (already paid for) nor the call's own error: it is reported on the `s1flow` logger instead."""
        if span is not None:
            span.set_attributes(logs.span(rec, self.model_spec.provider, self.model_spec.id)[1])
        try:
            _append(self.log, rec)
        except OSError as e:
            what = f'decision {rec.decision.decision_id}' if isinstance(rec, AnsweredLog) else 'failed call'
            _logger.error('%s: %s not recorded: could not write the log %s: %s', self.spec.ref, what, self.log, e)


class _Late(Exception):
    """The call passed its time limit."""


async def _within(call: Coroutine[Any, Any, T], timeout: float | None) -> T:
    """Await the call, but give control back at `timeout` seconds whatever the call does with its cancellation.
    httpx can swallow a cancellation that lands while it releases a connection (1 of 180 calls with a 1 ms limit,
    2026-12-07), and asyncio.timeout alone would then wait for the answer. The call is cancelled at the limit and
    left to end on its own."""
    if timeout is None:
        return await call
    task = asyncio.ensure_future(call)  # in a copy of this context: an OTel parent span stays the parent
    try:
        done, _ = await asyncio.wait({task}, timeout=timeout)
    except BaseException:  # the caller was cancelled: so is the call
        task.cancel()
        raise
    if not done:
        task.cancel()
        task.add_done_callback(lambda t: t.cancelled() or t.exception())  # its late error is nobody's to raise
        raise _Late
    return task.result()


def recorded(log: Path | str | None) -> bool:
    """Whether a decide or feedback event goes anywhere: a log file, or a tracer provider the app set up for
    OpenTelemetry (without one, the API drops every span)."""
    if log is not None:
        return True
    if _tracer is None:
        return False
    return not isinstance(_otel_trace.get_tracer_provider(), (_otel_trace.ProxyTracerProvider, _otel_trace.NoOpTracerProvider))


def feedback_event(spec: PolicySpec, decision_id: str, label: Any, *, policy_digest: str | None = None) -> FeedbackLog:
    """The feedback record of a label for a decision of this policy, once the label is checked against its question."""
    if not decision_id or not isinstance(decision_id, str):
        raise ConfigError('feedback requires a decision_id')
    if policy_digest is not None and policy_digest != spec.digest:
        raise ConfigError('feedback policy_digest does not match this policy')
    kind = spec.kind
    labels = [*kind.options, *(['true', 'false'] if kind.binary else [])]
    if labels:
        if label not in kind.options if isinstance(label, str) and kind.options else kind.label_error(kind.as_label(label)) is not None:
            raise ConfigError(f'{spec.ref}: label {label!r} is not an answer to its question; one of: {", ".join(labels)}')
    else:
        try:
            wrong = kind.label_error(kind.as_label(label))
        except (TypeError, ValueError):  # a label its kind cannot read (a value read, a multichoice): say what one is
            wrong = kind.label_error(label) or f'{label!r} is not a label of a {kind.type} question'
        if wrong:
            raise ConfigError(f'{spec.ref}: {wrong}')
    return FeedbackLog(at=clock.now(ms=True), decision_id=decision_id, policy=spec.ref, policy_digest=spec.digest,
                       label=kind.as_label(label))


def record_feedback(spec: PolicySpec, decision_id: str, label: Any, *, log: Path | str | None,
                    policy_digest: str | None = None) -> None:
    """Record a label for a decision of this policy. It calls no model, so it needs no connections."""
    write_feedback([feedback_event(spec, decision_id, label, policy_digest=policy_digest)], log=log)


def write_feedback(events: Iterable[FeedbackLog], *, log: Path | str | None) -> None:
    """Append checked feedback records; with nowhere to record them, raise rather than drop them."""
    if not recorded(log):
        raise ConfigError('feedback has nowhere to be recorded: no log= and no OpenTelemetry tracer provider; pass log=PATH')
    target = place.absolute(log, "log") if log is not None else None
    for rec in events:
        _emit(target, rec)


def _append(log: Path | None, rec: AnsweredLog | FailedLog | FeedbackLog) -> None:
    if log:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open('a', encoding='utf-8') as stream:
            stream.write(rec.model_dump_json(by_alias=True) + '\n')


def _emit(log: Path | None, rec: FeedbackLog) -> None:
    _append(log, rec)
    if _tracer is not None:
        name, attrs = logs.span(rec)
        with _tracer.start_as_current_span(name) as span:
            span.set_attributes(attrs)


def resolve(policy: str | None = None, *, path: Path | str | None = None, root: Path | None = None) -> PolicySpec:
    """The policy spec `load` binds: from a policy file or policy set at `path`, or from the policies directory `root`."""
    ref = Ref.parse(policy) if policy is not None else None
    if path is not None:
        source = place.absolute(path, "policy path")
        try:
            data = json.loads(source.read_text()) if source.is_file() else None
        except (ValueError, OSError) as e:
            raise ConfigError(f'{source}: {e}') from None
        spec = policy_sets.read(source, data, ref) if policy_sets.is_policy_set(data) else read_file(source)
        if ref is not None and not ref.names(spec.task, spec.version):
            raise NotFound(f'{source} holds {spec.ref}, not {policy}')
        return spec
    if ref is None:
        raise ConfigError('load requires a policy reference or path=')
    if root is None:
        raise ConfigError("policy loading requires path=FILE or root=DIRECTORY; the SDK does not discover projects")
    return Policies(root).get(ref)


def load(policy: str | None = None, *, client: Client | AsyncClient, path: Path | str | None = None,
         root: Path | None = None, log: Path | str | None = None, keep_state: bool = False) -> DecisionPolicy:
    return DecisionPolicy(resolve(policy, path=path, root=root), client=client, log=log, keep_state=keep_state)
