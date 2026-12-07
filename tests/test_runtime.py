"""Runtime-only boundaries: no evaluation imports or external provider calls."""
from conftest import fake_client, runtime_spec, ship

import asyncio
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx
from pydantic import ValidationError

from s1flow import Client, ConfigError, DataError, ProviderError, TimedOut
from s1flow.client.answers import BooleanAnswer, Response
from s1flow.client.lineup import Lineup
from s1flow.client.models import Capabilities, ModelSpec, Version
from s1flow.client.state import Image
from s1flow.policies import DecisionPolicy, DecisionRule, Policies, PolicySpec, asked, load
from s1flow.policies.file import Ref
from s1flow.policies.history import Switch
from s1flow.policies.state_shape import schema_of
from s1flow.questions import Boolean, Choice, Score


def test_unevaluated_policy_roundtrip_and_events(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    store = Policies(tmp_path / 'policies')
    spec = runtime_spec()
    ship(store, spec)
    assert store.read('ticket').digest == spec.digest
    c, calls = fake_client(monkeypatch)
    log = tmp_path / 'events.jsonl'
    runtime = load('ticket', root=store.root, client=c, log=log)
    first = runtime.decide({'text': 'broken'}, case_id='same')
    second = runtime.decide({'text': 'different'}, case_id='same')
    assert first.value is True and first.below_min_probability is None
    assert first.decision_id != second.decision_id
    runtime.feedback(first.decision_id, True, policy_digest=first.policy_digest)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert all(event['schema'] == 's1flow/log@2' for event in events)
    assert events[0]['state_sha256'] != events[1]['state_sha256']
    assert events[2]['decision_id'] == first.decision_id
    assert events[2]['policy_digest'] == spec.digest
    assert 'case_id' not in events[2]
    assert 'state_schema' in json.loads((store.dir('ticket') / 'v1.json').read_text())
    assert len(calls) == 3  # one trusted model build, two calls
    with pytest.raises(ConfigError, match='policy_digest'):
        runtime.feedback(first.decision_id, True, policy_digest='different')
    with pytest.raises(ConfigError, match='label'):
        runtime.feedback(first.decision_id, 'true')


def test_no_implicit_client() -> None:
    with pytest.raises(TypeError):
        DecisionPolicy(runtime_spec())  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        load('ticket')  # type: ignore[call-arg]


@pytest.mark.parametrize('changes', [
    {'candidate': {'model': 'trusted'}}, {'evidence': {}}, {'model': {'provider': 'evil:factory', 'id': 'x'}},
    {'connection': 'https://evil.invalid'}, {'task': '../escape'}, {'questions': {}},
    {'questions': {'q': {'question': {'type': 'score', 'instructions': 'rate', 'criteria': ['low', 'high']}, 'rule': {'threshold': .5}}}},
    {'schema': 's1flow/policy@1'},
])
def test_spec_rejects_legacy_or_authority_fields(changes: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        runtime_spec(**changes)


def test_choice_threshold_cannot_be_ignored() -> None:
    q = Choice(instructions='area', criteria={'a': 'A', 'b': 'B'})
    with pytest.raises(ValidationError, match='threshold'):
        asked(q, DecisionRule(threshold=.6))
    with pytest.raises(ValidationError, match='finite|less than|greater than'):
        DecisionRule(min_probability=float('nan'))


def test_binding_fails_before_model_build_or_communication(monkeypatch: pytest.MonkeyPatch) -> None:
    c, calls = fake_client(monkeypatch)
    for changes in ({'model_id': 'not-authorized'}, {'connection': 'missing'}):
        with pytest.raises(ConfigError):
            DecisionPolicy(runtime_spec(**changes), client=c)
    assert calls == []


def test_binding_declared_versions_is_exact(monkeypatch: pytest.MonkeyPatch) -> None:
    c, calls = fake_client(monkeypatch, spec=ModelSpec(provider='app:factory', id='alias', versions={
        'v1': Version(id='fixed-v1'), 'v2': Version(id='fixed-v2'),
    }))
    assert DecisionPolicy(runtime_spec(), client=c).model_spec.id == 'fixed-v1'
    assert DecisionPolicy(runtime_spec(connection='trusted:v1'), client=c).model_spec.id == 'fixed-v1'
    with pytest.raises(ConfigError):
        DecisionPolicy(runtime_spec(connection='trusted:v2'), client=c)
    assert calls == []


def test_shape_and_image_refs_fail_before_call(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    c, calls = fake_client(monkeypatch)
    runtime = DecisionPolicy(runtime_spec(state_schema=schema_of([{'text': 'a'}])), client=c)
    with pytest.raises(DataError, match='shape mismatch'):
        runtime.decide({'changed': 'a'})
    runtime = DecisionPolicy(runtime_spec(), client=c)
    for state in ([{'type': 'image', 'path': str(tmp_path / 'secret')}], [{'type': 'image', 'url': 'https://example.invalid/a.png'}]):
        with pytest.raises(DataError, match='prepare it explicitly'):
            runtime.decide(state)
    assert calls == []
    # The entire array is checked, including elements after the old preview limit.
    runtime = DecisionPolicy(runtime_spec(state_schema={'type': 'array', 'items': {'type': 'string'}}), client=c)
    with pytest.raises(DataError, match=r'state\[20\]'):
        runtime.decide(['x'] * 20 + [1])
    assert calls == []


def test_prepared_image_is_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    c, calls = fake_client(monkeypatch)
    image = Image(media_type='image/png', data='YWJj', sha256='x', width=1, height=1)
    runtime = DecisionPolicy(runtime_spec(state_schema={'type': 'array', 'items': {'type': 'image'}}), client=c)
    assert runtime.decide([image]).value is True
    assert calls[-1] == [image]


def test_invalid_answer_never_becomes_decision(monkeypatch: pytest.MonkeyPatch) -> None:
    c, _ = fake_client(monkeypatch, probability=1.2)
    with pytest.raises(ProviderError):
        DecisionPolicy(runtime_spec(), client=c).decide('input')


def test_immutable_publish_and_concurrent_adopts(tmp_path: Path) -> None:
    root = tmp_path / 'policies'
    stores = [Policies(root), Policies(root)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda store: _publish(store, runtime_spec()), stores))
    assert sorted(results) == ['conflict', 'saved']
    assert stores[0].read('ticket', version=1).digest == runtime_spec().digest
    assert not list((root / 'ticket').glob('.v1.json.*'))
    # two adopts from v1 at once: one makes its version current, the other finds current changed and writes nothing
    stores[0].write_new(runtime_spec(version=2), adopted=Switch(action='spec', version=2, previous=None, by='a', reason='r'))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda sv: _publish(sv[0], runtime_spec(version=sv[1]), Switch(action='spec', version=sv[1], previous=2, by='a', reason='r')),
                                [(stores[0], 3), (stores[1], 4)]))
    assert sorted(results) == ['conflict', 'saved']
    current = stores[0].current('ticket')
    assert current in (3, 4) and len(stores[0].versions('ticket')) == 3  # v1, v2 and the winner
    assert [line['version'] for line in map(json.loads, (root / 'ticket' / 'history.jsonl').read_text().splitlines())] == [2, current]


def _publish(store: Policies, spec: PolicySpec, adopted: Switch | None = None) -> str:
    try:
        store.write_new(spec, adopted=adopted)
    except ConfigError:
        return 'conflict'
    return 'saved'


@pytest.mark.parametrize('reference', ['../escape', '/tmp/a', 'a/../b', 'a@v0', 'a@../x', 'a@v1@next'])
def test_reference_traversal_rejected(reference: str) -> None:
    with pytest.raises(ConfigError):
        Ref.parse(reference)


def test_named_store_rejects_symlink_escape(tmp_path: Path) -> None:
    root, outside = tmp_path / 'policies', tmp_path / 'outside'
    root.mkdir(); outside.mkdir()
    (root / 'ticket').symlink_to(outside, target_is_directory=True)
    with pytest.raises(ConfigError, match='escapes'):
        Policies(root).write_new(runtime_spec())


@pytest.mark.parametrize(('minimum', 'expected'), [(None, None), (.9, True), (.8, False)])
def test_probability_lower_bound_is_explicit(monkeypatch: pytest.MonkeyPatch, minimum: float | None, expected: bool | None) -> None:
    c, _ = fake_client(monkeypatch)
    spec = runtime_spec(questions={'bug': asked(Boolean(instructions='bug'), DecisionRule(min_probability=minimum))})
    assert DecisionPolicy(spec, client=c).decide('input').below_min_probability is expected


def test_empty_choice_and_unsupported_shape_rejected() -> None:
    with pytest.raises(ValidationError, match='at least one'):
        asked(Choice(instructions='choose', criteria={}), DecisionRule())
    for shape in ({'anyOf': []}, {'type': 'array', 'items': []}, {'type': 'string', 'minLength': 2}):
        with pytest.raises(ValidationError):
            runtime_spec(state_schema=shape)


@pytest.mark.parametrize('state', [{'number': float('nan')}, {'object': object()}])
def test_unhashable_or_nonfinite_input_is_data_error_before_call(monkeypatch: pytest.MonkeyPatch, state: Any) -> None:
    c, calls = fake_client(monkeypatch)
    with pytest.raises(DataError, match='not finite JSON'):
        DecisionPolicy(runtime_spec(), client=c).decide(state)
    assert calls == []


def test_runtime_import_does_not_require_posix_locking() -> None:
    import subprocess
    import sys

    # A Windows Python installation has no fcntl module. Read-only SDK imports
    # must work before any platform-specific writer implementation is needed.
    code = "import sys; sys.modules['fcntl'] = None; import s1flow.policies; print('ok')"
    result = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == 'ok'


def test_windows_writer_locks_byte_zero_and_unlocks_on_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace
    import os
    import sys
    from s1flow.policies import file as storage

    observed = []

    def locking(fd: int, operation: int, count: int) -> None:
        observed.append((operation, os.lseek(fd, 0, os.SEEK_CUR), count))

    fake_msvcrt = SimpleNamespace(LK_LOCK=1, LK_UNLCK=2, locking=locking)
    monkeypatch.setitem(sys.modules, 'msvcrt', fake_msvcrt)
    monkeypatch.setattr(storage.sys, 'platform', 'win32')
    with pytest.raises(RuntimeError, match='write failed'):
        with storage._writer_lock(tmp_path / '.write.lock'):
            raise RuntimeError('write failed')
    assert observed == [(1, 0, 1), (2, 0, 1)]
    assert (tmp_path / '.write.lock').read_bytes() == b'\0'


def test_runtime_conditions_need_no_evaluation_adapter_metadata(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from s1flow.client.identity import execution_digest

    c, _ = fake_client(monkeypatch)
    spec = runtime_spec()
    path = tmp_path / 'policy.json'
    path.write_text(spec.dump())
    direct = DecisionPolicy(spec, client=c)
    loaded = load(path=path, client=c)
    first = direct.decide({'text': 'first input'})
    second = loaded.decide({'text': 'second input'})
    expected = execution_digest(c.connections.resolved('trusted'), spec.digest)
    assert first.execution_digest == second.execution_digest == expected
    assert not hasattr(direct, 'input_adapter_digest')
    with pytest.raises(TypeError, match='input_adapter_digest'):
        DecisionPolicy(spec, client=c, input_adapter_digest='evaluation-only')  # type: ignore[call-arg]
    with pytest.raises(TypeError, match='input_adapter_digest'):
        load(path=path, client=c, input_adapter_digest='evaluation-only')  # type: ignore[call-arg]


@pytest.mark.parametrize('answered_by', ['', '  \t\n'])
def test_missing_answering_identity_is_failed_event_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answered_by: str) -> None:
    c, _ = fake_client(monkeypatch)
    class BlankIdentity:
        id, concurrency, capabilities = 'fixed-v1', 1, Capabilities()
        async def decide(self, state: Any, questions: Any, **kw: Any) -> Response:
            return Response(answers={'bug': BooleanAnswer(probability=.8)}, answered_by=answered_by)
    monkeypatch.setattr(c.connections, 'build', lambda *args, **kw: BlankIdentity())
    log = tmp_path / 'events.jsonl'
    with pytest.raises(ProviderError, match='answered_by'):
        DecisionPolicy(runtime_spec(), client=c, log=log).decide('input')
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [event['type'] for event in events] == ['failed']
    assert 'answered_by' in events[0]['error']


def test_policy_schema_matches_runtime_question_scope() -> None:
    from jsonschema import Draft202012Validator
    from s1flow.questions import Box

    validator = Draft202012Validator(PolicySpec.model_json_schema(by_alias=True))
    valid = runtime_spec().model_dump(mode='json', by_alias=True)
    assert list(validator.iter_errors(valid)) == []
    for question in [Score(instructions='rate', criteria=['a', 'b']), Box(instructions='find')]:
        shipped = {**valid, 'questions': {'q': asked(question, DecisionRule()).model_dump(mode='json')}}
        assert list(validator.iter_errors(shipped)) == []
        PolicySpec.model_validate(shipped)
    with pytest.raises(ValidationError, match='two levels'):
        asked(Score(instructions='rate', criteria=['only']), DecisionRule())
    for questions in [{}, {'q1': valid['questions']['bug'], 'q2': valid['questions']['bug']}]:
        invalid = {**valid, 'questions': questions}
        assert list(validator.iter_errors(invalid))
        with pytest.raises(ValidationError):
            PolicySpec.model_validate(invalid)


def _answering(monkeypatch: pytest.MonkeyPatch, answer: Any) -> Client:
    """A Client whose `trusted` model gives `answer` to every question."""
    from s1flow.client.questions import TEXT_TYPES

    out = Client(connections=Lineup(default=[], models={'trusted': ModelSpec(provider='application:factory', id='fixed-v1')}))

    class Model:
        id, concurrency = 'fixed-v1', 1
        capabilities = Capabilities(image=True, question_types=TEXT_TYPES | {'box'})

        async def decide(self, state: Any, questions: Any, **kw: Any) -> Response:
            return Response(answers={key: answer for key in questions}, answered_by=self.id)

    monkeypatch.setattr(out.connections, 'build', lambda *a, **kw: Model())
    return out


def test_a_score_policy_decides_logs_and_takes_feedback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from s1flow.client.answers import ScoreAnswer
    from s1flow.policies.policy import record_feedback

    spec = runtime_spec(task='severity', questions={'sev': asked(Score(instructions='How severe?', criteria=['low', 'mid', 'high']),
                                                                 DecisionRule(min_probability=.6))})
    client = _answering(monkeypatch, ScoreAnswer(score=1.8, probabilities={'0': .05, '1': .15, '2': .8}))
    log = tmp_path / 'events.jsonl'
    d = DecisionPolicy(spec, client=client, log=log, keep_state=True).decide({'text': 'data loss'})
    assert (d.value, d.probability, d.below_min_probability) == (2, pytest.approx(.8), False)
    record_feedback(spec, d.decision_id, '1', log=log)  # a level as the CLI types it
    for wrong in ['3', '²', '1.0', 'mid']:
        with pytest.raises(ConfigError, match='0..2'):
            record_feedback(spec, d.decision_id, wrong, log=log)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [e['type'] for e in events] == ['answered', 'feedback']
    assert events[0]['decision']['value'] == 2 and events[0]['state'] == {'text': 'data loss'}
    assert events[1]['label'] == 1


def test_a_box_policy_decides_logs_and_takes_feedback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from s1flow.client.answers import BoxAnswer, BoxEdges
    from s1flow.policies.log import AnsweredLog, from_span, span
    from s1flow.policies.policy import record_feedback
    from s1flow.questions import Box

    spec = runtime_spec(task='find-button', questions={'button': asked(Box(instructions='The submit button'), DecisionRule(min_probability=.5))})
    box = BoxEdges(top=.1, bottom=.3, left=.2, right=.6)
    client = _answering(monkeypatch, BoxAnswer(box=box, confidence=.4))
    log = tmp_path / 'events.jsonl'
    d = DecisionPolicy(spec, client=client, log=log).decide({'screen': Image(media_type='image/png', data='YWJj', sha256='x', width=1, height=1)})
    assert (d.value, d.probability, d.confidence, d.below_min_probability) == (box, None, .4, True)
    record_feedback(spec, d.decision_id, '{"top": 0.1, "bottom": 0.3, "left": 0.2, "right": 0.5}', log=log)
    with pytest.raises(ConfigError, match='top, bottom, left, right'):
        record_feedback(spec, d.decision_id, 'nowhere', log=log)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert events[0]['decision']['value'] == box.model_dump() and events[1]['label']['right'] == .5
    answered = AnsweredLog.model_validate(events[0])
    back = from_span(*span(answered)[:1], answered.at, span(answered)[1])
    assert isinstance(back, AnsweredLog) and back.decision.value == box and back.decision.confidence == .4


@pytest.mark.parametrize('question, answer, value, typed, label', [
    ('text', {'type': 'text', 'value': 'A-12', 'confidence': .9, 'p_null': .05}, 'A-12', 'A-13', 'A-13'),
    ('text', {'type': 'text', 'value': None, 'p_null': .95}, None, False, False),  # the CLI's `false`: the case holds none
    ('number', {'type': 'number', 'value': 12.5, 'confidence': .9}, 12.5, '12', 12.0),
    ('estimate', {'type': 'estimate', 'value': 40, 'p10': 35, 'p90': 45}, 40.0, '41', 41.0),
])
def test_a_value_policy_decides_logs_and_takes_feedback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, question: str, answer: dict[str, Any],
                                                        value: Any, typed: Any, label: Any) -> None:
    from pydantic import TypeAdapter
    from s1flow.client.answers import Answer
    from s1flow.policies.log import AnsweredLog, from_span, span
    from s1flow.policies.policy import record_feedback
    from s1flow.questions import Number, RangeEstimate, Text

    q = {'text': Text(instructions='The order number'), 'number': Number(instructions='The total'),
         'estimate': RangeEstimate(instructions='How many boxes', min=0, max=100)}[question]
    spec = runtime_spec(task='read', questions={'v': asked(q, DecisionRule(min_probability=.5))})
    log = tmp_path / 'events.jsonl'
    d = DecisionPolicy(spec, client=_answering(monkeypatch, TypeAdapter(Answer).validate_python(answer)), log=log).decide({'text': 'x'})
    assert d.value == value
    record_feedback(spec, d.decision_id, typed, log=log)
    with pytest.raises(ConfigError):
        record_feedback(spec, d.decision_id, [1], log=log)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [e['type'] for e in events] == ['answered', 'feedback'] and events[1]['label'] == label
    answered = AnsweredLog.model_validate(events[0])
    back = from_span(*span(answered)[:1], answered.at, span(answered)[1])
    assert isinstance(back, AnsweredLog) and back.decision.value == value


def test_a_multichoice_policy_decides_logs_and_takes_feedback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from s1flow.client.answers import MultiChoiceAnswer
    from s1flow.policies.log import AnsweredLog, from_span, span
    from s1flow.policies.policy import record_feedback
    from s1flow.questions import MultiChoice

    q = MultiChoice(instructions='What does the customer complain about?', criteria={'late': 'late', 'damage': 'damaged', 'billing': 'a wrong charge'})
    spec = runtime_spec(task='topics', questions={'topics': asked(q, DecisionRule(min_probability=.5))})
    log = tmp_path / 'events.jsonl'
    answer = MultiChoiceAnswer(choices=['damage', 'late'], probabilities={'late': .9, 'damage': .8, 'billing': .1})
    d = DecisionPolicy(spec, client=_answering(monkeypatch, answer), log=log).decide({'text': 'late and broken'})
    assert d.value == ('late', 'damage') and d.probability == pytest.approx(.9 * .8 * .9)
    record_feedback(spec, d.decision_id, 'damage,late', log=log)  # as the CLI types it
    record_feedback(spec, d.decision_id, 'none', log=log)
    with pytest.raises(ConfigError, match='list of the options that apply'):
        record_feedback(spec, d.decision_id, 'late,refund', log=log)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [e['label'] for e in events[1:]] == [['late', 'damage'], []]
    answered = AnsweredLog.model_validate(events[0])
    back = from_span(*span(answered)[:1], answered.at, span(answered)[1])
    assert isinstance(back, AnsweredLog) and back.decision.value == ('late', 'damage')


def test_a_box_policy_can_decide_the_target_is_not_there(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from s1flow.client.answers import BoxAnswer
    from s1flow.policies.log import AnsweredLog, from_span, span
    from s1flow.policies.policy import record_feedback
    from s1flow.questions import Box

    spec = runtime_spec(task='find-button', questions={'button': asked(Box(instructions='The submit button'), DecisionRule(min_probability=.5))})
    log = tmp_path / 'events.jsonl'
    d = DecisionPolicy(spec, client=_answering(monkeypatch, BoxAnswer(box=None, found=.02)), log=log).decide(
        {'screen': Image(media_type='image/png', data='YWJj', sha256='x', width=1, height=1)})
    assert (d.value, d.confidence, d.below_min_probability) == (None, pytest.approx(.98), False)
    record_feedback(spec, d.decision_id, False, log=log)  # the CLI's `false`: not in the picture
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert events[1]['label'] is False
    answered = AnsweredLog.model_validate(events[0])
    back = from_span(*span(answered)[:1], answered.at, span(answered)[1])
    assert isinstance(back, AnsweredLog) and back.decision.value is None


def test_a_boxes_policy_decides_logs_and_takes_feedback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from s1flow.client.answers import BoxEdges, BoxesAnswer, FoundBox
    from s1flow.policies.log import AnsweredLog, from_span, span
    from s1flow.policies.policy import record_feedback
    from s1flow.questions import Boxes

    spec = runtime_spec(task='discs', questions={'discs': asked(Boxes(instructions='every red disc'), DecisionRule(min_probability=.5))})
    a, b = BoxEdges(top=.1, bottom=.3, left=.2, right=.6), BoxEdges(top=.5, bottom=.7, left=.1, right=.3)
    log = tmp_path / 'events.jsonl'
    answer = BoxesAnswer(boxes=[FoundBox(box=a, found=.99, confidence=.9), FoundBox(box=b, found=.99, confidence=.9)], presence=[.99, .99, .01])
    d = DecisionPolicy(spec, client=_answering(monkeypatch, answer), log=log).decide(
        {'screen': Image(media_type='image/png', data='YWJj', sha256='x', width=1, height=1)})
    assert d.value == (a, b) and d.probability is None and d.confidence == pytest.approx(.99 ** 3 * .81)
    record_feedback(spec, d.decision_id, json.dumps([b.model_dump(), a.model_dump()]), log=log)  # as the CLI types it
    record_feedback(spec, d.decision_id, 'none', log=log)
    with pytest.raises(ConfigError, match="list of every instance's box"):
        record_feedback(spec, d.decision_id, '{"top": 0.1}', log=log)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [e['label'] for e in events[1:]] == [[a.model_dump(), b.model_dump()], []]
    answered = AnsweredLog.model_validate(events[0])
    back = from_span(*span(answered)[:1], answered.at, span(answered)[1])
    assert isinstance(back, AnsweredLog) and back.decision.value == (a, b)


def test_timeout_cancels_the_call_and_logs_it_failed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    c, _ = fake_client(monkeypatch)
    cancelled: list[bool] = []
    class Slow:
        id, concurrency, capabilities = 'fixed-v1', 1, Capabilities()
        async def decide(self, state: Any, questions: Any, **kw: Any) -> Response:
            try:
                await asyncio.sleep(30)
            except asyncio.CancelledError:
                cancelled.append(True)
                raise
            raise AssertionError('not cancelled')
    monkeypatch.setattr(c.connections, 'build', lambda *args, **kw: Slow())
    log = tmp_path / 'events.jsonl'
    policy = DecisionPolicy(runtime_spec(), client=c, log=log)
    started = time.perf_counter()
    with pytest.raises(TimedOut, match='0.05s'):
        policy.decide('input', case_id='c1', timeout=0.05)
    with pytest.raises(ProviderError):  # a fallback on ProviderError covers it
        asyncio.run(policy.adecide('input', timeout=0.05))
    assert time.perf_counter() - started < 5 and cancelled == [True, True]
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert [(e['type'], e['error'].partition(':')[0]) for e in events] == [('failed', 'TimedOut')] * 2


def test_timeout_holds_when_the_call_swallows_its_cancellation(monkeypatch: pytest.MonkeyPatch) -> None:
    """httpx can swallow a cancellation that lands while it releases a connection; the limit still holds: decide
    returns at it, not when the call ends."""
    c, _ = fake_client(monkeypatch)
    class Deaf:
        id, concurrency, capabilities = 'fixed-v1', 1, Capabilities()
        async def decide(self, state: Any, questions: Any, **kw: Any) -> Response:
            try:
                await asyncio.sleep(1)
            except asyncio.CancelledError:
                asyncio.current_task().uncancel()  # type: ignore[union-attr]
                await asyncio.sleep(1)
            raise ProviderError('answered too late to be used')
    monkeypatch.setattr(c.connections, 'build', lambda *args, **kw: Deaf())
    policy = DecisionPolicy(runtime_spec(), client=c)
    for decide in (lambda: policy.decide('input', timeout=0.1), lambda: asyncio.run(policy.adecide('input', timeout=0.1))):
        started = time.perf_counter()
        with pytest.raises(TimedOut):
            decide()
        assert time.perf_counter() - started < 0.5


def test_timeout_does_not_rename_the_models_own_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    c, _ = fake_client(monkeypatch)
    class Raises:
        id, concurrency, capabilities = 'fixed-v1', 1, Capabilities()
        async def decide(self, state: Any, questions: Any, **kw: Any) -> Response:
            raise TimeoutError('its own')
    monkeypatch.setattr(c.connections, 'build', lambda *args, **kw: Raises())
    with pytest.raises(TimeoutError, match='its own') as e:
        DecisionPolicy(runtime_spec(), client=c).decide('input', timeout=5)
    assert not isinstance(e.value, TimedOut)


def test_timeout_stops_retrying_a_throttled_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without a timeout, four 429s take 3.5 s of backoff before failing; the timeout ends it at its limit."""
    monkeypatch.setenv('TYPESAFE_API_KEY', 'test')
    c = Client(connections=Lineup(default=[], models={'trusted': ModelSpec(provider='typesafe', id='fixed-v1')}))
    with respx.mock:
        route = respx.post(url__startswith='https://api.typesafe.ai/').mock(return_value=httpx.Response(429))
        started = time.perf_counter()
        with pytest.raises(TimedOut):
            DecisionPolicy(runtime_spec(), client=c).decide('input', timeout=0.8)
        elapsed = time.perf_counter() - started
    assert elapsed < 2 and route.call_count == 2  # sent at 0 s and 0.5 s; the third would go at 1.5 s


@pytest.mark.parametrize('timeout', [0, -1, float('nan'), float('inf'), True, '5'])
def test_timeout_must_be_positive_seconds(monkeypatch: pytest.MonkeyPatch, timeout: Any) -> None:
    c, calls = fake_client(monkeypatch)
    policy = DecisionPolicy(runtime_spec(), client=c)
    with pytest.raises(ConfigError, match='timeout'):
        policy.decide('input', timeout=timeout)
    assert calls == []  # no model built or asked
