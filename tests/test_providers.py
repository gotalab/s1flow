"""Provider contract on recorded responses (no network)."""

import asyncio
import json

import httpx
import pytest
import respx

from s1flow.client.providers.gateway import BASE_URL, GatewayModel
from s1flow.client.providers.llm import json_schema, to_answers
from s1flow.client.providers.openai_decisions import BASE_URL as OPENAI_URL, DecisionsModel
from s1flow.client.providers.http import classify, post_json
from s1flow.core.errors import ProviderError, Rejected, Unsupported
from s1flow.client import Boolean, Capabilities, Choice, Image, Score

QS = {
    "route": Choice(instructions="担当", criteria={"billing": "請求", "technical": None}),
    "refund": Boolean(instructions="返金を求めているか"),
}

# Recorded from typesafe-ai/jev on the AI Gateway's /v1/decisions on 2026-11-24, trimmed.
JEV = {
    "answers": [
        {"type": "choice", "name": "route", "choice": "billing", "confidence": 0.9994,
         "probabilities": [{"value": "billing", "probability": 0.9997}, {"value": "technical", "probability": 0.0003}]},
        {"type": "predicate", "name": "refund", "probability": 0.79},
    ],
    "model": "typesafe-ai/jev",
    "provider_metadata": {"typesafe": {"confidence": {"route": 0.9994}, "legend": {}},
                          "gateway": {"routing": {"finalProvider": "typesafe-ai"}, "cost": "0.000011256"}},
    "usage": {"input_tokens": 268, "output_tokens": 20, "total_tokens": 288},
}


URL = "https://example.test/v1/systemone"


@pytest.mark.parametrize("status, text, kind", [
    (422, "too long", Rejected),
    (413, "payload too large", Rejected),
    (400, '{"error":{"message":"Phala does not accept \\"image_url\\" parts in state"}}', Rejected),
    (400, '{"error":{"message":"Clef Omni accepts at most 4 audio clips, got 5","code":400}}', Rejected),
    (400, '{"error":{"message":"ScaleDown reads one document per request; state has 2 media parts","code":400}}', Rejected),
    (400, '{"error":{"message":"Input blocked","code":"prohibited_content"}}', Rejected),  # Google's safety filters
    (400, '{"error":{"message":"HTTP 400: {\\"error\\":{\\"code\\":\\"safety\\"}}","code":400}}', Rejected),  # the same, through OpenRouter
    (400, '{"error":"invalid max_tokens: at most 1024 tokens per request"}', ProviderError),  # our request, not a refusal
    (400, '{"detail":{"error_type":"api_usage_error","message":"Invalid request."}}', ProviderError),
    (400, '{"error":"response_format not supported"}', ProviderError),  # a bare "not supported" stays a failure
    (401, "unauthorized", ProviderError),
])
def test_classify(status, text, kind):
    e = classify(status, text)
    assert type(e) is kind and e.status == status


def test_each_live_event_loop_keeps_its_own_client():
    """An app deciding with Client (the background loop) and AsyncClient (its server's loop) alternately keeps one
    connection pool on each loop, instead of a new client on every switch; a loop that has stopped, closed or not,
    is let go."""
    import threading
    from s1flow.client import loop as background
    from s1flow.client.providers import http

    async def current():
        return http.client()

    server = asyncio.new_event_loop()
    threading.Thread(target=server.run_forever, daemon=True).start()
    on_server = lambda: asyncio.run_coroutine_threadsafe(current(), server).result()  # noqa: E731
    pairs = [(background.run(current()), on_server()) for _ in range(10)]
    assert len({id(b) for b, _ in pairs}) == 1 and len({id(s) for _, s in pairs}) == 1 and pairs[0][0] is not pairs[0][1]
    server.call_soon_threadsafe(server.stop)
    while server.is_running():
        pass
    asyncio.run(current())  # a new loop asks: the stopped one's client goes, and with it the last reference to it
    assert server not in http._clients and background._background_loop() in http._clients


@respx.mock
def test_post_json_retries_then_fails_with_the_status():
    route = respx.post(URL).mock(side_effect=[httpx.Response(503), httpx.Response(503), httpx.Response(503)])
    with pytest.raises(ProviderError) as e:
        asyncio.run(post_json(URL, {}, {}, attempts=3))
    assert e.value.status == 503 and route.call_count == 3


@respx.mock
def test_post_json_does_not_retry_a_refusal():
    route = respx.post(URL).mock(return_value=httpx.Response(422, text="nope"))
    with pytest.raises(Rejected):
        asyncio.run(post_json(URL, {}, {}))
    assert route.call_count == 1


@respx.mock
def test_post_json_rejects_an_unreadable_body():
    respx.post(URL).mock(return_value=httpx.Response(200, text="<html>"))
    with pytest.raises(ProviderError, match="unreadable"):
        asyncio.run(post_json(URL, {}, {}))


@respx.mock
def test_gateway_parses_answers(monkeypatch):
    monkeypatch.setenv("AI_GATEWAY_API_KEY", "test")
    route = respx.post(f"{BASE_URL}/decisions").mock(return_value=httpx.Response(200, json=JEV))
    r = asyncio.run(GatewayModel("typesafe-ai/jev").decide("二重に請求された", QS))
    assert route.calls[0].request.headers["authorization"] == "Bearer test"
    assert r.answers["route"].choice == "billing" and r.answers["route"].confidence == 0.9994
    assert r.answers["refund"].probability == 0.79
    assert r.usage.cost_usd == 0.000011256 and r.usage.cost_source == "billed" and r.usage.input_tokens == 268
    assert r.usage.raw == JEV["usage"]  # kept as returned, so a cost can be worked out again
    assert r.provider_metadata == {"routing": {"finalProvider": "typesafe-ai"}}


@respx.mock
def test_gateway_retries_on_429(monkeypatch):
    monkeypatch.setenv("AI_GATEWAY_API_KEY", "test")
    respx.post(f"{BASE_URL}/decisions").mock(side_effect=[httpx.Response(429), httpx.Response(200, json=JEV)])
    r = asyncio.run(GatewayModel("typesafe-ai/jev").decide("x", QS))
    assert r.answers["route"].choice == "billing"
    assert r.retries == 1 and r.latency_ms < 400  # the 500ms backoff is not the model's latency


def test_unsupported_is_raised_before_any_call():
    m = GatewayModel("typesafe-ai/jev", capabilities=Capabilities(question_types={"choice"}))
    with pytest.raises(Unsupported):
        asyncio.run(m.decide("x", QS))
    with pytest.raises(Unsupported):
        img = Image(media_type="image/png", data="AAAA", sha256="0", width=300, height=300)
        asyncio.run(GatewayModel("typesafe-ai/jev").decide(["x", img], QS))


def test_llm_schema_and_sampled_distribution():
    qs = QS | {"urgency": Score(instructions="緊急度", criteria=["low", "high"])}
    schema = json_schema(qs)
    assert schema["properties"]["route"]["enum"] == ["billing", "technical"]
    assert schema["properties"]["urgency"]["enum"] == [0, 1]
    one = to_answers([{"route": "billing", "refund": True, "urgency": 1}], qs, distribution=False)
    assert one["route"].probabilities is None and one["refund"].probability == 1.0
    many = to_answers(
        [{"route": "billing", "refund": True, "urgency": 1}] * 3 + [{"route": "technical", "refund": False, "urgency": 0}],
        qs,
        distribution=True,
    )
    assert many["route"].probabilities == {"billing": 0.75, "technical": 0.25}
    assert many["refund"].probability == 0.75
    assert many["urgency"].score == pytest.approx(0.75)


# Recorded from gpt-6-luna on the OpenAI Decisions API on 2026-10-07, usage trimmed.
LUNA = {
    "model": "gpt-6-luna",
    "answers": [
        {"type": "choice", "name": "route", "choice": "billing",
         "probabilities": [{"value": "billing", "probability": 0.94}, {"value": "technical", "probability": 0.06}], "confidence": 0.88},
        {"type": "predicate", "name": "refund", "probability": 0.47},
        {"type": "score", "name": "urgency", "score": 0.41,
         "probabilities": [{"value": 0, "label": "0", "probability": 0.59}, {"value": 1, "label": "1", "probability": 0.41}], "confidence": 0.18},
    ],
    "usage": {"input_tokens": 375, "output_tokens": 0, "total_tokens": 375},
}


@respx.mock
def test_decisions_wire_format_and_answers(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    route = respx.post(f"{OPENAI_URL}/decisions").mock(return_value=httpx.Response(200, json=LUNA))
    qs = QS | {"urgency": Score(instructions="緊急度", criteria=["low", "high"])}
    r = asyncio.run(DecisionsModel("gpt-6-luna").decide("二重に請求された", qs))
    sent = route.calls[0].request.read()
    assert b'"type":"predicate"' in sent.replace(b" ", b"") and b'"levels"' in sent
    assert r.answers["route"].probabilities == {"billing": 0.94, "technical": 0.06} and r.answers["route"].confidence == 0.88
    assert r.answers["refund"].type == "boolean" and r.answers["refund"].probability == 0.47
    assert r.answers["urgency"].score == 0.41 and r.answers["urgency"].probabilities == {"0": 0.59, "1": 0.41}
    # The provider knows no price: s1flow.toml's list price estimates it (tests/test_prices.py).
    assert r.usage.input_tokens == 375 and r.usage.cost_usd is None and r.usage.raw == {"input_tokens": 375, "output_tokens": 0, "total_tokens": 375}


# The response shape as documented (https://aistudio.google.com/docs/decisions-api) and returned on 2026-11-12.
GEMINI = {
    "answers": {
        "route": {"type": "choice", "choice": "billing", "probabilities": {"billing": 0.99, "technical": 0.01}, "confidence": 0.99},
        "refund": {"type": "noul", "noul": 0.03, "confidence": 0.97},
        "urgency": {"type": "score", "score": 1.12, "legend": {"0": "low", "1": "high"},
                    "probabilities": {"0": 0.03, "1": 0.97}, "confidence": 0.97},
    },
    "usage": {"total_input_tokens": 100, "input_tokens_by_modality": [{"modality": "text", "tokens": 100}],
              "total_output_tokens": 0, "total_tokens": 100},
}


@respx.mock
def test_gemini_sends_input_and_reads_system_one_answers(monkeypatch):
    from s1flow.client.providers.gemini import BASE_URL as GEMINI_URL, GeminiModel

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    route = respx.post(f"{GEMINI_URL}/decisions").mock(return_value=httpx.Response(200, json=GEMINI))
    qs = QS | {"urgency": Score(instructions="緊急度", criteria=["low", "high"]),
               "defect": Boolean(instructions="不良か", criteria={"true": "壊れている", "false": "好みの問題"})}
    gemini = GEMINI | {"answers": GEMINI["answers"] | {"defect": {"type": "noul", "noul": 0.5, "confidence": 0.5}}}
    route.mock(return_value=httpx.Response(200, json=gemini))
    r = asyncio.run(GeminiModel("gemini-decision-1").decide({"message": "二重に請求された"}, qs))
    req = route.calls[0].request
    sent = json.loads(req.read())
    assert req.headers["x-goog-api-key"] == "test" and "authorization" not in req.headers
    assert sent["input"] == '{\n "message": "二重に請求された"\n}'  # JSON goes as its text
    assert sent["questions"]["route"]["criteria"] == {"billing": "請求", "technical": ""}
    assert sent["questions"]["refund"] == {"type": "noul", "instructions": "返金を求めているか"}
    assert sent["questions"]["defect"]["criteria"] == {"true_description": "壊れている", "false_description": "好みの問題"}
    assert sent["questions"]["urgency"] == {"type": "score", "instructions": "緊急度", "criteria": ["low", "high"]}
    assert r.answers["route"].choice == "billing" and r.answers["route"].confidence == 0.99
    assert r.answers["refund"].type == "boolean" and r.answers["refund"].probability == 0.03
    assert r.answers["urgency"].score == 1.12 and r.answers["urgency"].probabilities == {"0": 0.03, "1": 0.97}
    assert r.answered_by == "gemini-decision-1"
    assert r.usage.input_tokens == 100 and r.usage.cost_usd is None and r.usage.raw == GEMINI["usage"]


@respx.mock
def test_gemini_safety_block_is_a_refusal_and_other_400s_are_failures(monkeypatch):
    from s1flow.client.providers.gemini import BASE_URL as GEMINI_URL, GeminiModel

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    blocked = {"error": {"code": "prohibited_content", "message": "Request blocked due to safety violations."}}
    respx.post(f"{GEMINI_URL}/decisions").mock(return_value=httpx.Response(400, json=blocked))
    with pytest.raises(Rejected, match="safety filters") as e:
        asyncio.run(GeminiModel("gemini-decision-1").decide("x", QS))
    assert e.value.status == 400
    bad = {"error": {"code": 400, "message": "Invalid question key", "status": "INVALID_ARGUMENT"}}
    respx.post(f"{GEMINI_URL}/decisions").mock(return_value=httpx.Response(400, json=bad))
    with pytest.raises(ProviderError) as e:
        asyncio.run(GeminiModel("gemini-decision-1").decide("x", QS))
    assert type(e.value) is ProviderError
    bad_key = {"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", "status": "INVALID_ARGUMENT",
                         "details": [{"reason": "API_KEY_INVALID", "domain": "googleapis.com"}]}}
    respx.post(f"{GEMINI_URL}/decisions").mock(return_value=httpx.Response(400, json=bad_key))
    with pytest.raises(ProviderError, match="did not accept GEMINI_API_KEY .*check the key"):
        asyncio.run(GeminiModel("gemini-decision-1").decide("x", QS))


# Recorded from google/gemini-decision-1 on OpenRouter's /systemone on 2026-11-23 (a ja-toxicity case): Google's
# error arrives as escaped JSON inside OpenRouter's message.
OPENROUTER_BLOCKED = (
    '{"error":{"message":"HTTP 400: {\\"error\\":{\\"message\\":\\"Input blocked: The prompt could not be submitted. '
    "The prompt contains sensitive words that violate Google's [Generative AI Prohibited Use policy]"
    '(https://policies.google.com/terms/generative-ai/use-policy). Try rephrasing the prompt.\\",'
    '\\"code\\":\\"prohibited_content\\"}}","code":400}}'
)


@respx.mock
def test_gemini_safety_block_through_openrouter_is_a_refusal(monkeypatch):
    from s1flow.client.providers.openrouter import BASE_URL as OR_URL, OpenRouterModel

    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    respx.post(f"{OR_URL}/systemone").mock(return_value=httpx.Response(400, text=OPENROUTER_BLOCKED))
    with pytest.raises(Rejected, match="safety filters") as e:
        asyncio.run(OpenRouterModel("google/gemini-decision-1").decide("x", QS))
    assert e.value.status == 400


def test_clef_option_names_are_made_safe_and_mapped_back():
    from s1flow.client.providers.cloudflare import safe_options

    sent, back = safe_options({"kind": Choice(instructions="種類", criteria={"kind/bug": "壊れている", "kind/question": None})})
    assert all("/" not in k for k in sent["kind"].criteria)
    assert sorted(back["kind"].values()) == ["kind/bug", "kind/question"]
    assert safe_options(QS)[1] == {}  # plain names go through unchanged


# Recorded from jev on TypeSafe's own API on 2026-10-07.
TYPESAFE = {"model": "jev-1.13.0", "answers": {"refund": {"type": "noul", "noul": 0.84}}, "usage": {"input_tokens": 276, "output_tokens": 0}}


@respx.mock
def test_typesafe_direct_sends_noul_and_reports_tokens(monkeypatch):
    from s1flow.client.providers.typesafe import BASE_URL as TS_URL, TypeSafeModel

    monkeypatch.setenv("TYPESAFE_API_KEY", "test")
    route = respx.post(f"{TS_URL}/systemone").mock(return_value=httpx.Response(200, json=TYPESAFE))
    r = asyncio.run(TypeSafeModel("jev-latest").decide("返金して", {"refund": QS["refund"]}))
    assert b'"noul"' in route.calls[0].request.read()
    assert r.answers["refund"].type == "boolean" and r.answers["refund"].probability == 0.84
    assert r.answered_by == "jev-1.13.0" and r.usage.input_tokens == 276 and r.usage.cost_usd is None and r.usage.cost_source is None


@respx.mock
def test_liquid_sends_images_in_the_state_and_reads_the_billed_cost_and_a_box_not_found(monkeypatch):
    from s1flow.client import Box, BoxAnswer
    from s1flow.client.providers.liquid import BASE_URL as LIQUID_URL, LiquidModel

    monkeypatch.setenv("LIQUID_API_KEY", "test")
    img = Image(media_type="image/png", data="iVBORw0KGgo=", sha256="0" * 64, width=10, height=10)
    qs = {"refund": QS["refund"], "stamp": Box(instructions="the stamp"), "sign": Box(instructions="the signature")}
    box = {"top": 0.1, "bottom": 0.5, "left": 0.2, "right": 0.9}
    reply = {"model": "d1.2", "usage": {"input_tokens": 300, "output_tokens": 0, "cost": 0.000006}, "answers": {
        "refund": {"type": "noul", "noul": 0.84},
        "stamp": {"type": "box", "box": box, "found": 0.97, "confidence": 0.8},
        "sign": {"type": "box", "box": None, "found": 0.12, "confidence": 0.3}}}
    route = respx.post(f"{LIQUID_URL}/systemone").mock(return_value=httpx.Response(200, json=reply))
    caps = Capabilities(image=True, question_types={"boolean", "box"})
    r = asyncio.run(LiquidModel("d1.2", capabilities=caps).decide(["請求書", img], qs))
    sent = json.loads(route.calls[0].request.read())
    assert route.calls[0].request.headers["authorization"] == "Bearer test"
    assert sent["state"] == ["請求書", {"type": "image_url", "image_url": {"url": "data:image/png;base64,iVBORw0KGgo="}}]
    assert sent["questions"]["refund"]["type"] == "noul" and "assets" not in sent and "images" not in sent
    assert r.answers["refund"].probability == 0.84 and r.answers["stamp"].box.model_dump() == box
    assert r.answers["stamp"].found == 0.97
    assert r.answers["sign"] == BoxAnswer(box=None, found=0.12)  # not in the picture: an answer, not a refusal
    assert r.usage.cost_usd == 0.000006 and r.usage.cost_source == "billed" and r.answered_by == "d1.2"
    wav = {"type": "audio", "media_type": "audio/wav", "data": "UklGRg==", "sha256": "1" * 64}
    from s1flow.client.state import Media
    with pytest.raises(Unsupported, match="cannot send audio"):
        asyncio.run(LiquidModel("d1.2", capabilities=Capabilities(audio=True)).decide(["x", Media.model_validate(wav)], {"refund": QS["refund"]}))


@respx.mock
def test_liquid_reads_values_and_estimates_in_the_same_call_as_a_decision(monkeypatch):
    from s1flow.client import EstimateAnswer, NumberAnswer, TextAnswer
    from s1flow.client.providers.liquid import BASE_URL as LIQUID_URL, LiquidModel
    from s1flow.questions import Number, RangeEstimate, Text

    monkeypatch.setenv("LIQUID_API_KEY", "test")
    qs = {"refund": QS["refund"], "order_number": Text(instructions="The order number"), "invoice_number": Text(instructions="The invoice number"),
          "total": Number(instructions="The total", unit="USD"), "days": RangeEstimate(instructions="Days until it is paid", min=0, max=30, step=1)}
    reply = {"model": "d1.2", "answers": {
        "refund": {"type": "noul", "noul": 0.84},
        "order_number": {"type": "text", "text": "A-17", "span": [6, 10], "found": 0.75},
        "invoice_number": {"type": "text", "text": None, "span": None, "found": 0.02},
        "total": {"type": "number", "number": 12, "unit": "USD", "text": "12", "span": [20, 22], "found": 1},
        "days": {"type": "number", "number": 13, "interval": [3, 20], "unit": None}}}
    route = respx.post(f"{LIQUID_URL}/systemone").mock(return_value=httpx.Response(200, json=reply))
    caps = Capabilities(question_types={"boolean", "text", "number", "estimate"})
    r = asyncio.run(LiquidModel("d1.2", capabilities=caps).decide("Order A-17, total 12 USD", qs))
    sent = json.loads(route.calls[0].request.read())["questions"]
    assert sent["refund"]["type"] == "noul" and sent["total"] == {"type": "number", "instructions": "The total", "unit": "USD"}
    assert sent["days"] == {"type": "number", "range": [0, 30], "step": 1, "instructions": "Days until it is paid"}  # an estimate is a number in a range
    assert r.answers["refund"].probability == 0.84
    assert r.answers["order_number"] == TextAnswer(value="A-17", p_null=0.25, span=(6, 10))  # found is 1 - p_null
    assert r.answers["invoice_number"] == TextAnswer(value=None, p_null=0.98)
    assert r.answers["total"] == NumberAnswer(value=12, p_null=0, span=(20, 22))
    assert r.answers["days"] == EstimateAnswer(value=13, p10=3, p90=20)
    r = asyncio.run(LiquidModel("d1.2", capabilities=caps).decide({"order": "A-17"}, qs))
    assert r.answers["order_number"].span is None  # in a JSON state Liquid counts in its own rendering


def test_an_answer_outside_the_contract_is_a_named_provider_failure():
    from s1flow.client.providers.systemone import answers as parse_answers
    from s1flow.client.providers.openai_decisions import parse_decisions
    from s1flow.core.errors import ProviderError

    with pytest.raises(ProviderError, match="answered level outside the contract: .*score"):
        parse_decisions([{"type": "score", "name": "level", "probabilities": []}])
    with pytest.raises(ProviderError, match="answered q outside the contract"):
        parse_answers({"q": {"type": "choice"}})
    with pytest.raises(ProviderError, match="answered q outside the contract"):
        parse_answers({"q": None})


def test_a_refusal_is_the_questions_answer_and_the_others_still_count():
    from s1flow.client import Refusal
    from s1flow.client.providers.systemone import answers as parse_answers
    from s1flow.client.providers.openai_decisions import parse_decisions

    got = parse_answers({"q": {"type": "refusal", "refusal": "unsafe"}, "b": {"type": "noul", "noul": 0.9}})
    assert got["q"] == Refusal(reason="unsafe") and got["b"].probability == 0.9
    assert parse_decisions([{"type": "refusal", "name": "q"}]) == {"q": Refusal()}


def test_the_system_one_dialect_is_one_module():
    from s1flow.client.providers import systemone

    qs = {"bug": Boolean(instructions="Is it a bug?"), "level": Score(instructions="How bad?", criteria=["low", "high"])}
    assert systemone.questions(qs)["bug"]["type"] == "noul"
    assert systemone.questions(qs)["level"] == {"type": "score", "instructions": "How bad?", "criteria": ["low", "high"]}
    got = systemone.answers({"bug": {"type": "noul", "noul": 0.8}, "level": {"type": "score", "score": 1, "probabilities": {"0": 0.2, "1": 0.8}, "confidence": 0.6}})
    assert got["bug"].probability == 0.8 and got["level"].confidence == 0.6 and got["level"].probabilities == {"0": 0.2, "1": 0.8}


def _keyed_models():
    from s1flow.client.providers.openrouter import BASE_URL as OR_URL, OpenRouterModel
    from s1flow.client.providers.liquid import BASE_URL as LIQUID_URL, LiquidModel
    from s1flow.client.providers.typesafe import BASE_URL as TS_URL, TypeSafeModel

    return [  # each built-in provider that sends a key: the model, the URL it posts to, the key it reads
        (lambda: GatewayModel("typesafe-ai/jev"), f"{BASE_URL}/decisions", "AI_GATEWAY_API_KEY"),
        (lambda: OpenRouterModel("typesafe-ai/jev"), f"{OR_URL}/systemone", "OPENROUTER_API_KEY"),
        (lambda: TypeSafeModel("jev-latest"), f"{TS_URL}/systemone", "TYPESAFE_API_KEY"),
        (lambda: DecisionsModel("gpt-6-luna"), f"{OPENAI_URL}/decisions", "OPENAI_API_KEY"),
        (lambda: LiquidModel("d1.2"), f"{LIQUID_URL}/systemone", "LIQUID_API_KEY"),
    ]


@pytest.mark.parametrize("model,url,env", _keyed_models(), ids=lambda x: x if isinstance(x, str) and x.endswith("KEY") else "")
@respx.mock
def test_an_unset_key_is_left_for_a_proxy_and_named_when_refused(monkeypatch, model, url, env):
    """No key in the environment: the call goes out without it (a sandbox's proxy may add it), and a 401 or 403
    back is the missing key's error, with where to get one."""
    from s1flow.core.errors import ConfigError

    monkeypatch.delenv(env, raising=False)
    route = respx.post(url).mock(return_value=httpx.Response(401, json={"error": "no key"}))
    with pytest.raises(ConfigError, match=rf"{env} is not set and the provider refused the call without it \(401: .*\): get one at https://"):
        asyncio.run(model().decide("返金して", {"refund": QS["refund"]}))
    assert "authorization" not in route.calls[0].request.headers


@respx.mock
def test_a_proxy_that_adds_the_key_answers_without_it(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    route = respx.post(f"{OPENAI_URL}/decisions").mock(return_value=httpx.Response(200, json=LUNA))
    r = asyncio.run(DecisionsModel("gpt-6-luna").decide("二重に請求された", QS))
    assert "authorization" not in route.calls[0].request.headers and r.answers["refund"].probability == 0.47


@respx.mock
def test_a_set_key_refused_is_named_and_a_403_stays_the_providers(monkeypatch):
    from s1flow.core.errors import ConfigError, ProviderError

    monkeypatch.setenv("OPENAI_API_KEY", "wrong")
    route = respx.post(f"{OPENAI_URL}/decisions").mock(return_value=httpx.Response(401, json={"error": "bad key"}))
    with pytest.raises(ProviderError, match=r"the provider did not accept OPENAI_API_KEY \(401: .*\): check the key") as e:
        asyncio.run(DecisionsModel("gpt-6-luna").decide("x", QS))
    assert not isinstance(e.value, ConfigError) and e.value.status == 401
    assert route.calls[0].request.headers["authorization"] == "Bearer wrong"
    route.mock(return_value=httpx.Response(403, json={"error": "flagged by moderation"}))
    with pytest.raises(ProviderError, match=r"^403: ") as e:
        asyncio.run(DecisionsModel("gpt-6-luna").decide("x", QS))
    assert not isinstance(e.value, ConfigError)


@pytest.mark.parametrize("model,env", [("vercel_ai_gateway/anthropic/claude-haiku-4.5", "AI_GATEWAY_API_KEY"), ("gpt-5-mini", "OPENAI_API_KEY")])
def test_an_llm_without_its_key_sends_a_stand_in_and_names_the_key_when_refused(monkeypatch, model, env):
    """LiteLLM will not send without a key, so an unset one goes as a stand-in a proxy replaces; a 401 back is the
    missing key's error. A key that is set goes as is."""
    litellm = pytest.importorskip("litellm")
    from s1flow.client.providers import llm
    from s1flow.core.errors import ConfigError

    sent = []

    async def refuse(**kw):
        sent.append(kw["api_key"])
        raise litellm.AuthenticationError("no key", llm_provider="openai", model=model)

    monkeypatch.setattr(litellm, "acompletion", refuse)
    monkeypatch.delenv(env, raising=False)
    with pytest.raises(ConfigError, match=rf"{env} is not set and the provider refused the call without it"):
        asyncio.run(llm.complete(model, []))
    assert sent == [llm.UNSET_KEY]

    async def answer(**kw):
        sent.append(kw["api_key"])
        return "response"

    monkeypatch.setattr(litellm, "acompletion", answer)
    monkeypatch.setenv(env, "real")
    assert asyncio.run(llm.complete(model, [])).response == "response" and sent[-1] == "real"


def test_an_llm_fetching_its_price_list_does_not_hold_the_event_loop(monkeypatch):
    """The gateway's price list is fetched with blocking I/O on first use; a caller's timeout still cancels the call."""
    import time
    from types import SimpleNamespace

    from s1flow import Client
    from s1flow.client import ModelSpec
    from s1flow.client.lineup import Lineup
    from s1flow.client.providers import llm

    model = Client(connections=Lineup(default=[], models={"m": ModelSpec(provider="llm", id="vercel_ai_gateway/x/m")})).connections.build("m")

    async def answered(*args, **kwargs):
        r = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="{}"))],
                            usage=SimpleNamespace(prompt_tokens=1, completion_tokens=1))
        return llm.Completed(r, 1.0, 0)

    monkeypatch.setattr(llm, "complete", answered)
    monkeypatch.setattr(llm, "response_cost", lambda *a: time.sleep(1))

    async def within_limit():
        started = time.perf_counter()
        with pytest.raises(TimeoutError):
            async with asyncio.timeout(0.2):
                await model.decide("text", {"q": Boolean(instructions="?")})
        return time.perf_counter() - started

    assert asyncio.run(within_limit()) < 0.8  # asyncio.run itself then waits for the abandoned fetch to end


@respx.mock
def test_liquid_asks_a_multichoice_and_the_others_refuse_it(monkeypatch):
    from s1flow.client import Client, MultiChoiceAnswer
    from s1flow.client.providers.liquid import BASE_URL as LIQUID_URL, LiquidModel
    from s1flow.client.providers.openrouter import OpenRouterModel
    from s1flow.core.errors import ProviderError
    from s1flow.questions import MultiChoice

    monkeypatch.setenv("LIQUID_API_KEY", "test")
    topics = MultiChoice(instructions="What does the customer complain about?", criteria={"late": "late", "damage": None})
    qs = {"refund": QS["refund"], "topics": topics}
    reply = {"model": "d1.2", "answers": {"refund": {"type": "noul", "noul": 0.84},
                                          "topics": {"type": "choice", "choices": ["late"], "probabilities": {"late": 0.97, "damage": 0.001}}}}
    route = respx.post(f"{LIQUID_URL}/systemone").mock(return_value=httpx.Response(200, json=reply))
    caps = Capabilities(question_types={"boolean", "multichoice"})
    r = Client().responses.create(model=LiquidModel("d1.2", capabilities=caps), state="It came late.", questions=qs)
    sent = json.loads(route.calls[0].request.read())["questions"]
    assert sent["topics"] == {"type": "choice", "multiple": True, "instructions": topics.instructions, "criteria": {"late": "late", "damage": None}}
    assert r.answers["topics"] == MultiChoiceAnswer(choices=["late"], probabilities={"late": 0.97, "damage": 0.001})
    reply["answers"]["topics"] = {"type": "choice", "choices": [], "probabilities": {"late": 0.01, "damage": 0.0}}
    route.mock(return_value=httpx.Response(200, json=reply))
    assert Client().responses.create(model=LiquidModel("d1.2", capabilities=caps), state="Thanks.", questions=qs).answers["topics"].choices == []
    reply["answers"]["topics"] = {"type": "choice", "choices": ["refund"], "probabilities": {}}
    route.mock(return_value=httpx.Response(200, json=reply))
    with pytest.raises(ProviderError, match="choices 'refund' are not options"):
        Client().responses.create(model=LiquidModel("d1.2", capabilities=caps), state="x", questions=qs)
    with pytest.raises(Unsupported, match=r"the System One format has no multichoice questions: topics"):
        Client().responses.create(model=OpenRouterModel("typesafe/jev", capabilities=caps), state="x", questions=qs)


@respx.mock
def test_liquid_asks_for_every_box_and_the_others_refuse_it(monkeypatch):
    from s1flow.client import Boxes, BoxesAnswer, Client, FoundBox
    from s1flow.client.providers.liquid import BASE_URL as LIQUID_URL, LiquidModel
    from s1flow.client.providers.openrouter import OpenRouterModel

    monkeypatch.setenv("LIQUID_API_KEY", "test")
    img = Image(media_type="image/png", data="iVBORw0KGgo=", sha256="0" * 64, width=10, height=10)
    qs = {"refund": QS["refund"], "stamps": Boxes(instructions="every stamp", max=4)}
    box = {"top": 0.1, "bottom": 0.5, "left": 0.2, "right": 0.9}
    reply = {"model": "d1.2", "answers": {"refund": {"type": "noul", "noul": 0.84}, "stamps": {
        "type": "boxes", "boxes": [{"box": box, "found": 0.98, "confidence": 0.93}], "count": 1, "at_least": False, "presence": [0.98, 0.02, 0, 0]}}}
    route = respx.post(f"{LIQUID_URL}/systemone").mock(return_value=httpx.Response(200, json=reply))
    caps = Capabilities(image=True, question_types={"boolean", "boxes"})
    r = Client().responses.create(model=LiquidModel("d1.2", capabilities=caps), state=["x", img], questions=qs)
    assert json.loads(route.calls[0].request.read())["questions"]["stamps"] == {"type": "boxes", "instructions": "every stamp", "max": 4}
    assert r.answers["stamps"] == BoxesAnswer(boxes=[FoundBox(box=box, found=0.98, confidence=0.93)], presence=[0.98, 0.02, 0, 0])
    reply["answers"]["stamps"] = {"type": "boxes", "boxes": [], "count": 0, "at_least": False, "presence": [0, 0, 0, 0]}
    route.mock(return_value=httpx.Response(200, json=reply))
    assert Client().responses.create(model=LiquidModel("d1.2", capabilities=caps), state=["x", img], questions=qs).answers["stamps"].boxes == []
    with pytest.raises(Unsupported, match=r"the System One format has no boxes questions: stamps"):
        Client().responses.create(model=OpenRouterModel("typesafe/jev", capabilities=caps), state=["x", img], questions=qs)
