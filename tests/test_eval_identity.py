"""Current evidence requires the request measured then, and dev stays separate."""
import asyncio
import json

import pytest

from conftest import Parity, make_project, write_cases
from s1flow.client.identity import execution_digest, model_digest, request_digest, state_digest
from s1flow.client.models import ModelSpec, Price
from s1flow.client.questions import Boolean
from s1flow.client.state import Image
from s1flow.core.errors import ConfigError
from s1flow.eval import evalset, metrics, records, report, run
from s1flow.eval.evaluation import Calls
from s1flow.eval.objectives.declare import Constraints
from s1flow.eval.review import review
from s1flow.eval.select import rank, violations
from s1flow.eval.task import Task


@pytest.fixture
def task(tmp_path):
    project = make_project(tmp_path, {'fake': Parity})
    d = tmp_path / 'tasks' / 'identity'
    d.mkdir(parents=True)
    t = Task(id='identity', cases='cases.json', state=lambda r: r['state'], label=lambda r: r['label'],
             question=Boolean(instructions='Is even?'), project=project, dir=d)
    write_cases(t, [{'id': str(i), 'state': {'i': i}, 'label': i % 2 == 0} for i in range(12)])
    sf = evalset.SplitFile(seed=1, test_share=1/3, at='', source='test',
                           assign={str(i): 'test' if i >= 8 else 'train' for i in range(12)})
    (d / 'split.json').write_text(sf.model_dump_json(by_alias=True))
    Parity.calls = 0
    return t


def change_case(task, case_id, **changes):
    path = task.dir / task.cases
    rows = json.loads(path.read_text())
    for row in rows:
        if row['id'] == case_id:
            row.update(changes)
    path.write_text(json.dumps(rows))
    task.load_cases().forget()


def go(task):
    return asyncio.run(run.run_model(task, 'fake', limit=None, variant='base'))


def test_input_and_effective_binding_invalidate_skip_and_metrics(task):
    assert go(task)['calls'] == 12
    assert go(task)['skipped'] == 12
    change_case(task, '0', state={'i': 100})
    assert '0' not in metrics.load(task, 'base', 'fake').ids
    assert go(task)['calls'] == 1
    assert go(task)['skipped'] == 12
    task.where.client().connections.lineup.models['fake'].options['temperature'] = .7
    assert metrics.load(task, 'base', 'fake').ids == []
    assert go(task)['calls'] == 12


def test_digest_inputs_rules_secrets_and_images():
    spec = ModelSpec(provider='typesafe', id='v1', options={'base_url': 'https://example.test', 'api_key': 'one'})
    qs = {'q': Boolean(instructions='Yes?')}
    first = request_digest(spec, {'text': 'a'}, qs)
    assert first != request_digest(spec, {'text': 'b'}, qs)
    assert first != request_digest(spec.model_copy(update={'options': {'base_url': 'https://else.test'}}), {'text': 'a'}, qs)
    other_secret = spec.model_copy(update={'options': spec.options | {'api_key': 'two'}, 'note': 'changed', 'price': Price(as_of='2026-10-24', source='fixture', input_per_mtok=1)})
    assert model_digest(spec) == model_digest(other_secret)
    assert execution_digest(spec, 'rule-a') != execution_digest(spec, 'rule-b')
    with pytest.raises(TypeError):
        execution_digest(spec, 'rule-a', 'eval-only-adapter')  # runtime does not certify app preprocessing
    image = Image(media_type='image/png', data='YQ==', sha256='same-untrusted-value', width=1, height=1)
    changed = image.model_copy(update={'data': 'Yg=='})
    assert state_digest([image]) != state_digest([changed])
    assert request_digest(spec, [image], qs) != request_digest(spec, [changed], qs)


def test_defaults_exclude_test_values_errors_review_and_charts(task, monkeypatch):
    go(task)
    pr = metrics.load(task, 'base', 'fake')
    assert set(pr.ids) == {str(i) for i in range(8)}
    e = metrics.evaluate(task, pr)
    assert e.n == 8 and e.test is None and e.accuracy.value == 1
    assert not e.high_confidence_errors
    assert e.calls.cost_total_usd == pytest.approx(.08)
    full = metrics.load(task, 'base', 'fake', include_test=True)
    final = metrics.evaluate(task, full, include_test=True)
    assert final.test.n == 4 and final.test.accuracy == 0
    assert final.n == 8 and final.accuracy.value == 1 and not final.high_confidence_errors
    assert final.calls.cost_total_usd == pytest.approx(.08)
    reviewed = review(task, sample=99)
    assert {x.id for x in reviewed.listed + reviewed.sample} <= set(pr.ids)
    md = report.write(task, "base", task.where.root / "out")
    assert 'Test (read once' not in md and 'labelled dev cases' in md
    saved = json.loads((task.where.root / 'out' / 'base.json').read_text())
    chart = saved['charts']['fake']
    assert chart['scope'] == 'dev' and chart['n'] == 8 and chart['cv_value'] == e.objective.value


def test_unknown_constraints_and_different_populations_refuse_recommendation(task):
    go(task)
    e = metrics.evaluate(task, metrics.load(task, 'base', 'fake'))
    unknown = e.model_copy(update={'calls': Calls()})
    assert len(violations(Constraints(latency_p99_ms=100, cost_per_10k_usd=100), unknown)) == 2
    second = e.model_copy(update={'candidate': e.candidate.model_copy(update={'model': 'second'}), 'answered_ids': e.answered_ids[:-1]})
    ranked = rank(task.primary, [], task.constraints, [e, second])
    assert all(any('different scored' in reason for reason in r.excluded) for r in ranked)
    with pytest.raises(ValueError, match=f"answered_ids names {e.n - 1} cases, n is {e.n}"):  # a stored one cannot hide its population
        type(e).model_validate(second.model_dump())


def test_comparison_binds_saved_fold_values_to_the_current_data(task):
    from s1flow.eval import comparison
    go(task)
    original = comparison.collect(task, include_charts=True)
    row = next(r for r in original.candidates if r.candidate == "fake")
    assert row.n == 8 and row.charts.n == 8
    assert row.value == row.charts.cv_value
    assert len(row.charts.threshold_sweep) >= 101
    assert sum(b.positives + b.negatives for b in row.charts.distribution) == 8
    c = task.load_cases().all()[0]
    change_case(task, "0", label=not c.label)
    changed = comparison.collect(task, include_charts=True)
    assert changed.data_digest != original.data_digest and changed.id != original.id



def test_declared_custom_provider_revision_invalidates_current_answers(task):
    assert go(task)['calls'] == 12
    assert go(task)['skipped'] == 12
    spec = task.where.client().connections.lineup.models['fake']
    assert spec.provider_revision == 'test-fixture-v1'
    spec.provider_revision = 'test-fixture-v2'
    assert metrics.load(task, 'base', 'fake').ids == []
    rerun = go(task)
    assert rerun['calls'] == 12 and rerun['cached'] == 0 and rerun['skipped'] == 0


def test_unversioned_custom_code_cannot_reuse_or_create_evaluation_evidence(task):
    assert go(task)['calls'] == 12
    spec = task.where.client().connections.lineup.models['fake']
    spec.provider_revision = None
    before = Parity.calls
    # Even with persisted genuine answers, unversioned custom code cannot be
    # cached, skipped, scored, or presented as a fresh measurement.
    with pytest.raises(ConfigError, match='needs provider_revision'):
        go(task)
    with pytest.raises(ConfigError, match='needs provider_revision'):
        metrics.load(task, 'base', 'fake')
    client = task.where.client()
    model = client.connections.build(spec, name='fake')
    with pytest.raises(ConfigError, match='needs provider_revision'):
        asyncio.run(run.call(task.where.cache_dir, client, model, {'i': 0}, task.questions(), spec=spec))
    assert Parity.calls == before
    # Raw historical reading remains possible without certifying its identity.
    assert len(records.read(run.run_path(task, 'base', 'fake'))) == 12
    # The direct Client remains available for unassessed application calls.
    asyncio.run(client.responses.create(model=spec, state={'i': 0}, questions=task.questions()))
    assert Parity.calls == before + 1


def test_cloudflare_relay_is_part_of_effective_identity(monkeypatch):
    from s1flow.client.providers.cloudflare import CloudflareModel
    spec = ModelSpec(provider='cloudflare', id='clef')
    monkeypatch.setenv('CLEF_RELAY_URL', 'https://first-relay.test')
    first = model_digest(spec)
    monkeypatch.setenv('CLEF_RELAY_URL', 'https://second-relay.test')
    assert model_digest(spec) != first
    assert CloudflareModel('clef').request({'text': 'a'}, {'q': Boolean(instructions='?')}).url.startswith('https://second-relay.test/')


def test_latency_is_measured_alone_whatever_width_the_answers_are_collected_at(task):
    spec = task.where.lineup().resolved('fake')
    first = execution_digest(spec, 'policy')
    assert asyncio.run(run.run_model(task, 'fake', limit=None, variant='base', concurrency=1))['calls'] == 12
    assert metrics.evaluate(task, metrics.load(task, 'base', 'fake')).calls.latency.concurrency == [1]
    before = Parity.calls
    assert asyncio.run(run.run_model(task, 'fake', limit=None, variant='base', concurrency=8))['skipped'] == 12
    current = metrics.evaluate(task, metrics.load(task, 'base', 'fake'))  # a run that called nothing measured nothing
    assert current.n == 8 and current.calls.latency.concurrency == [1] and current.calls.case_latency_p90_ms is not None
    assert Parity.calls == before
    # The latency sample is timed one call at a time whatever the model's concurrency, so changing it keeps the timings.
    task.where.lineup().models['fake'].concurrency = 8
    assert metrics.evaluate(task, metrics.load(task, 'base', 'fake')).calls.latency.concurrency == [1]
    assert asyncio.run(run.run_model(task, 'fake', limit=None, variant='base', concurrency=8, fresh=True))['calls'] == 12
    assert metrics.evaluate(task, metrics.load(task, 'base', 'fake')).calls.latency.concurrency == [1]
    changed = spec.model_copy(update={'concurrency': 8})
    assert execution_digest(changed, 'policy') != first
    assert request_digest(spec.model_copy(update={'concurrency': 1}), {'i': 0}, task.questions()) == request_digest(changed, {'i': 0}, task.questions())


def test_comparison_identity_tracks_held_out_data_without_exposing_test_scores(task):
    from s1flow.eval import comparison
    go(task)
    original = comparison.collect(task, include_charts=True)
    change_case(task, "8", label=False)
    changed = comparison.collect(task, include_charts=True)
    assert changed.data_digest != original.data_digest and changed.id != original.id
    assert [r.value for r in changed.candidates] == [r.value for r in original.candidates]
    task.constraints = Constraints(latency_p99_ms=5)
    constrained = comparison.collect(task, include_charts=True)
    assert constrained.evaluation_contract_digest != changed.evaluation_contract_digest
    assert constrained.id != changed.id
    assert all("test" not in row.model_dump() for row in constrained.candidates)



def test_an_upgrade_keeps_the_identities_earlier_releases_wrote(monkeypatch):
    """Digests as s1flow 0.1.0a2 and 0.1.0a5 from PyPI computed them for this input. A release's version and
    source are in no identity now, and those releases' identities still name the same request and execution.
    0.1.0a2 sent the keys as written, so its answer stands for a state whose keys were already sorted only."""
    from s1flow.client import identity
    from s1flow.client.identity import execution_digests, request_digests

    spec = ModelSpec(provider='typesafe', id='jev-1.14.0')
    qs = {'bug': Boolean(instructions='Is it a bug?')}
    a2, a5 = '34b3a29c64ae0c289a4b2e6d15c6b4b6b051509bdef49d11d4419a54a4f81a01', 'de2ef803970cc25a361632b851d7e3c6dca791469ccc4ab13cb860facac406e9'
    sorted_state, as_written = {'body': 'x', 'title': 'y'}, {'title': 'y', 'body': 'x'}
    assert {a2, a5} <= set(request_digests(spec, sorted_state, qs))
    assert a5 in request_digests(spec, as_written, qs) and a2 not in request_digests(spec, as_written, qs)
    assert 'df0411239e2e708d86a65104c529c0f1031f0893a04a060d027b92609ae1d38f' in execution_digests(spec, 'policy')  # 0.1.0a5
    assert '81a6a455e10757041c4df11777abee74b41e0e246d83c8e58ce521a9fc58c702' not in execution_digests(spec, 'policy')  # 0.1.0a2
    now = request_digest(spec, sorted_state, qs), execution_digest(spec, 'policy')
    monkeypatch.setattr(identity, 'SDK_VERSION', '9.9.9')
    assert (request_digest(spec, sorted_state, qs), execution_digest(spec, 'policy')) == now


def test_a_format_bump_retires_what_earlier_releases_wrote(monkeypatch):
    """A bumped REQUEST says saved answers no longer stand: neither do those earlier releases wrote, nor the
    adoptions measured on them."""
    from s1flow.client import identity
    from s1flow.client.identity import execution_digests, request_digests

    spec = ModelSpec(provider='typesafe', id='jev-1.14.0')
    qs = {'bug': Boolean(instructions='Is it a bug?')}
    execution = execution_digest(spec, 'policy')
    monkeypatch.setattr(identity, 'REQUEST', 's1flow/request@4')
    assert request_digests(spec, {'body': 'x'}, qs) == (request_digest(spec, {'body': 'x'}, qs),)
    assert execution_digests(spec, 'policy') == (execution_digest(spec, 'policy'),)
    assert execution_digest(spec, 'policy') != execution


def test_a_capability_left_at_its_default_is_in_no_identity():
    """A release that adds a capability (audio, video and pdf came after 0.1.0a5) changes no saved identity;
    declaring one does."""
    from s1flow.client.models import Capabilities

    spec = ModelSpec(provider='typesafe', id='jev-1.14.0')
    assert model_digest(spec) == model_digest(spec.model_copy(update={'capabilities': Capabilities(audio=False, context_tokens=32_000)}))
    assert model_digest(spec) != model_digest(spec.model_copy(update={'capabilities': Capabilities(image=True)}))


def test_gateway_answers_from_before_its_decisions_wire_are_not_reused():
    """The AI Gateway moved from /v1/evaluate to /v1/decisions (2026-11-24): Mo had answered images there without
    seeing them, so what was saved through `gateway` before is asked again. Liquid reads a box it did not find as an answer
    of no box, no longer a refusal, so its saved answers are asked again too. Other providers keep theirs."""
    from s1flow.client import identity
    from s1flow.client.identity import digest, request_digests

    qs = {'bug': Boolean(instructions='Is it a bug?')}
    for provider, retired in (('gateway', True), ('liquid', True), ('typesafe', False)):
        spec = ModelSpec(provider=provider, id='m')
        before = digest({"schema": identity.REQUEST, "model": identity.model_digest(spec), "state": 'x', "questions": qs,
                         "dependencies": {}})
        assert (before not in request_digests(spec, 'x', qs)) is retired
