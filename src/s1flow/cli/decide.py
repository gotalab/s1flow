"""`s1flow decide`: call a model with questions given here (--model), or decide with a task's policy (--policy).
The base install runs it. `--model provider:id` (`liquid:d1.2`) calls a model no s1flow.toml names: try a model
on an input before any task or evaluation."""

import argparse
import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from ..core.errors import ConfigError, S1flowError
from .common import POLICY, client, command, json_arg, load_env, policy_client, policy_root, project_root

if TYPE_CHECKING:
    from ..client import Client, ModelSpec, Response
    from ..client.answers import Answer
    from ..client.state import State


def decide(a: argparse.Namespace) -> int:
    if a.policy is not None and not a.policy.strip():
        raise ConfigError(f"--policy is empty: name a policy, {POLICY}")
    if (a.model is None) == (a.policy is None):
        raise ConfigError("decide takes --model (call a model) or --policy (decide with a policy), one of them")
    root = project_root(a)
    load_env(root)
    if a.policy:
        return _decide_policy(a)
    state = _state(a)
    qs = _questions(a)
    if not qs:
        raise ConfigError('decide --model needs questions: --questions @qs.json ({"area": {"type": "choice", ...}}), or --boolean TEXT')
    if a.connections:
        c = policy_client(a)
    elif root is not None:
        c = client(a, root)
    else:
        from ..client import Client

        c = Client()  # no project: only provider:id names a model
    d = c.responses.create(model=_model(c, a.model, qs, trial=not a.connections), state=state, questions=qs)
    if a.json:
        print(d.model_dump_json(indent=1))
    else:
        _print_response(d)
    return 0


def _model(c: "Client", name: str, questions: dict[str, Any], *, trial: bool) -> "str | ModelSpec":
    """A name of the line-up (`jev`, `jev:1.14`) as it is, or, with `trial` and no such name in the line-up, `provider:id`
    for a built-in provider (`liquid:d1.2`, `openrouter:typesafe/jev-1.14`). That model is declared to take what this
    call asks, so nothing is checked before it: the model answers, refuses or fails. An explicit --connections file
    lists every model allowed (no trial). A wrong name lists the right ones before a key is read."""
    from ..client import Capabilities, ModelSpec
    from ..client._client import validate_questions
    from ..client.providers import BUILTIN
    from ..core.errors import NotFound

    configured = c.connections.path is not None
    base, _, model_id = name.partition(":")
    if configured and base in c.connections.names():
        c.connections.resolved(name)
        return name
    if trial and base in BUILTIN and model_id:
        asked = frozenset(q.type for q in validate_questions(questions).values())
        return ModelSpec(provider=base, id=model_id, capabilities=Capabilities(question_types=asked, image=True, audio=True, video=True, pdf=True))
    if not trial:
        raise NotFound(f"unknown model {base!r}; --connections {c.connections.path} names: {', '.join(c.connections.names()) or 'none'}")
    hint = f"or name a model as provider:id (liquid:d1.2); built-in providers: {', '.join(BUILTIN)}"
    if not configured:
        raise ConfigError(f"no s1flow.toml here to name {name!r}: use --project PATH or --connections PATH, {hint}")
    raise NotFound(f"unknown model {base!r}; {c.connections.path} names: {', '.join(c.connections.names()) or 'none'}; {hint}")


def _decide_policy(a: argparse.Namespace) -> int:
    from .. import policies

    if a.questions or a.boolean is not None:
        raise ConfigError("a policy asks its own question: leave out --questions and --boolean")
    out = os.environ.get("GITHUB_OUTPUT")
    if a.github_output and not out:
        raise S1flowError("--github-output needs $GITHUB_OUTPUT (set by GitHub Actions)")
    if a.keep_state and not a.log:
        raise ConfigError("--keep-state keeps the state in the log: give --log too")
    limit = {} if a.timeout is None else {"timeout": a.timeout}  # unset: the policy's own default
    r = policies.load(a.policy, client=policy_client(a), path=a.path, root=policy_root(a), log=a.log, keep_state=a.keep_state).decide(_state(a), case_id=a.case_id, **limit)
    if a.github_output and out:
        value = r.model_dump(mode="json")["value"]
        answer = value if isinstance(value, str) else json.dumps(value)  # a class key as is; true / false, a level, a box
        with open(out, "a") as f:
            for k, v in {"answer": answer, "probability": "" if r.probability is None else f"{r.probability:.4f}", "below_min_probability": json.dumps(r.below_min_probability), "decision_id": r.decision_id, "policy": r.policy}.items():
                f.write(f"{k}={v}\n")
    if a.json:
        print(r.model_dump_json(indent=1))
    else:
        sure = f"probability {r.probability:.3f}" if r.probability is not None else f"confidence {r.confidence:.3f}" if r.confidence is not None else "no probability"
        print(f"{r.policy}: {json.dumps(r.model_dump(mode='json')['value'], ensure_ascii=False)} ({sure}"
              + (", below minimum probability" if r.below_min_probability else "") + f"; {r.answered_by})")
        print(f"decision_id {r.decision_id}")
    return 0


def _questions(a: argparse.Namespace) -> dict[str, Any] | None:
    """--questions JSON, or the one yes / no question --boolean asks (named q)."""
    from ..client.questions import Boolean

    if a.boolean is not None and a.questions:
        raise ConfigError("give the questions once: --questions, or --boolean")
    if a.boolean is not None:
        return {"q": Boolean(instructions=a.boolean)}
    return json_arg(a.questions, "--questions") if a.questions else None


def _state(a: argparse.Namespace) -> "State":
    from ..client import media
    from ..client.state import MEDIA_KINDS, has_unprepared_media
    from ..core.errors import DataError

    state: Any = json_arg(a.state, "--state") if a.state is not None else None
    if has_unprepared_media(state):
        raise DataError("state cannot load files or URLs; use --image, --audio, --video or --pdf PATH for an explicit local file")
    files = [(kind, path) for kind in MEDIA_KINDS for path in getattr(a, kind) or []]
    if files:
        parts = [] if state is None else state if isinstance(state, list) else [state]
        state = media.materialize([*parts, *({"type": kind, "path": path} for kind, path in files)], Path.cwd())
    if state is None:
        raise ConfigError("decide needs a state: --state JSON, or --state @file.json")
    return cast("State", state)


def _line(qid: str, x: "Answer") -> str:
    from ..client.answers import BooleanAnswer, BoxAnswer, BoxesAnswer, ChoiceAnswer, DateAnswer, EstimateAnswer, MultiChoiceAnswer, NumberAnswer, ScoreAnswer, TextAnswer

    if isinstance(x, BooleanAnswer):
        return f"{qid}: P(true) {x.probability:.3f}"
    if isinstance(x, MultiChoiceAnswer):
        each = " · ".join(f"{k} {p:.3f}" for k, p in (x.probabilities or {}).items())
        return f"{qid}: {', '.join(x.choices) or 'none'}" + (f"  ({each})" if each else "")
    if isinstance(x, ChoiceAnswer):
        probs = list((x.probabilities or {}).items())  # in the answer's order: ranking them is the reader's
        dist = " · ".join(f"{k} {p:.3f}" for k, p in probs) if probs else x.choice
        return f"{qid}: {x.choice}" + (f"  ({dist})" if probs else "")
    if isinstance(x, ScoreAnswer):
        dist = " · ".join(f"{k}: {p:.3f}" for k, p in sorted((x.probabilities or {}).items(), key=lambda kv: int(kv[0])))
        return f"{qid}: {x.score:.2f}" + (f"  ({dist})" if dist else "")
    if isinstance(x, BoxesAnswer):
        each = "; ".join(f"top {b.box.top:.3f} bottom {b.box.bottom:.3f} left {b.box.left:.3f} right {b.box.right:.3f}" for b in x.boxes)
        return f"{qid}: {len(x.boxes)}{' or more' if x.at_least else ''} " + ("box" if len(x.boxes) == 1 else "boxes") + (f"  ({each})" if each else "")
    if isinstance(x, BoxAnswer):
        b = x.box
        if b is None:
            return f"{qid}: not in the picture" + ("" if x.found is None else f"  (found {x.found:.3f})")
        conf = x.confidence if x.confidence is not None else x.agreement
        return f"{qid}: top {b.top:.3f} bottom {b.bottom:.3f} left {b.left:.3f} right {b.right:.3f}" + ("" if conf is None else f"  (confidence {conf:.2f})")
    if isinstance(x, (TextAnswer, NumberAnswer, DateAnswer)):
        value = "none" if x.value is None else f"{x.value:g}" if isinstance(x, NumberAnswer) else str(x.value)
        said = [f"{name} {v:.3f}" for name, v in (("p_null", x.p_null), ("confidence", x.confidence)) if v is not None]
        return f"{qid}: {value}" + (f"  ({' · '.join(said)})" if said else "")
    if isinstance(x, EstimateAnswer):
        return f"{qid}: {x.value:g}" + ("" if x.p10 is None or x.p90 is None else f"  (p10 {x.p10:g} · p90 {x.p90:g})")
    return f"{qid}: refused" + (f" ({x.reason})" if x.reason else "")


def _print_response(d: "Response") -> None:
    for qid, x in d.answers.items():
        print(_line(qid, x))
    cost = "" if d.usage.cost_usd is None else f" · ${d.usage.cost_usd:.6f}"
    print(f"({d.answered_by} · {d.latency_ms:.0f}ms{cost})")


def add(sub: Any) -> None:
    d = command(sub, "decide", decide, context=("project", "connections"), help="call a model (--model) or decide with a policy (--policy)",
                description="Call a model with the questions given here (--model), or decide with a task's policy (--policy).")
    which = d.add_argument_group("what answers")
    which.add_argument("--model", help="a name in s1flow.toml (jev, or jev:1.14 for a version), or provider:id to try a model "
                       "no s1flow.toml names (liquid:d1.2, openrouter:typesafe/jev-1.14)")
    which.add_argument("--policy", metavar=POLICY, help="decide with this policy (policies/<task>/; the current version when no @ is given)")
    d.add_argument("--state", help="the state as JSON, or @file.json")
    d.add_argument("--image", action="append", metavar="PATH", help="add an image to the state (needs s1flow[images]); repeatable")
    d.add_argument("--audio", action="append", metavar="PATH", help="add audio (WAV or MP3) to the state; repeatable")
    d.add_argument("--video", action="append", metavar="PATH", help="add a video (MP4) to the state; repeatable")
    d.add_argument("--pdf", action="append", metavar="PATH", help="add a PDF to the state")
    asked = d.add_argument_group("the questions (--model)")
    asked.add_argument("--questions", help='the questions as JSON {"name": {"type": "choice", "instructions": ..., "criteria": ...}}, or @file.json')
    asked.add_argument("--boolean", metavar="TEXT", help="one yes / no question instead, named q")
    rel = d.add_argument_group("a policy (--policy)")
    rel.add_argument("--path", help="a policy file, or a policy set from `s1flow export` (policies.json), instead of policies/")
    rel.add_argument("--case-id", help="the case's id in your app, kept in the log for context (it may repeat; feedback record joins by decision_id)")
    rel.add_argument("--timeout", type=float, metavar="SECONDS", help="give up after this many seconds, retries included (default 30)")
    rel.add_argument("--log", help="append the log here (JSONL)")
    rel.add_argument("--keep-state", action="store_true", help="keep the state in the log, so `feedback measure --add` can add the case as a labelled one")
    rel.add_argument("--github-output", action="store_true", help="also write answer, probability, below_min_probability, decision_id, policy to $GITHUB_OUTPUT")
    d.add_argument("--json", action="store_true", help="print the Response (with --policy, the Decision) as JSON")
