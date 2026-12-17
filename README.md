<div align="center">
  <h1>s1flow</h1>
  <p><strong>Evaluate decision models on your own data, then ship the one you trust.</strong></p>
  <p>
    Decision models such as Jev, Clef, d1 and OpenAI's Decisions API (also called System One models)
    answer a typed question, like yes/no or pick one, with a probability instead of free text.
    s1flow measures on your own labeled cases how much work each model can take over at the accuracy you need,
    then runs that setup in your app.
  </p>
  <p><em>Is this ticket a bug? Which team owns it? Should the agent act or ask?</em></p>
  <p><a href="#quick-start">Quick start</a> · <a href="#docs">Docs</a> · <a href="apps/bench/reports">Benchmarks</a></p>
</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/how-it-works-dark.svg">
  <img alt="Your coding agent, with the s1flow Skill, collects your labeled cases and measures decision models on those cases. You choose the one you trust, and your app decides with it exactly as measured: answers above the confidence threshold are acted on, the rest go to a person, and the person's answers become new cases." src="docs/images/how-it-works.svg">
</picture>

## Accuracy hides what you can automate

<!-- readme_chart: written by scripts/readme_chart.py -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/automation-share-dark.svg">
  <img alt="Ruff issues, 361 cases, every model at 90% accuracy or more. Share each model can route on its own at a 95% accuracy target, accuracy over all cases, median latency and API cost per 10,000 cases: Clef 2 90%, 92.0%, 230 ms, $1.23; d1.3-ultra 90%, 92.0%, 169 ms, $0.17; Decider 1.3 89%, 90.6%, 369 ms, $0.09; Drex Max 1.2 89%, 92.0%, 412 ms, $0.14; d1.2-ultra 89%, 91.1%, 122 ms, $0.17; Drex Max 88%, 90.6%, 230 ms, $0.28; mammoth-1 87%, 90.3%, 187 ms, $0.47; Decider 1.2 87%, 91.7%, no latency, $0.09; Mo 87%, 90.0%, 337 ms, $0.19; Reflex 82%, 91.1%, 249 ms, $0.20; Microsoft Decision 1.1 76%, 90.6%, 223 ms, $0.18." src="docs/images/automation-share.svg">
</picture>

Routing Ruff's issues to the area they concern, these 11 models are within 2 points of each other on
accuracy, yet the share of issues each can route on its own at a 95% accuracy target ranges from 76% to 90%.
That share needs a confidence with every answer, so the uncertain issues can go to a person while the rest are
acted on. Latency and cost differ too, and do not follow the share. The numbers are a snapshot of the 11 that
reach 90% accuracy among the 31 decision models in the [reports](apps/bench/reports), each task scored
by its own objective, not a ranking of providers; latency depends on where you call from. Your own cases may tell
a different story, which is exactly why you measure them.
<!-- /readme_chart -->

## Quick start

**1. Install the CLI.** You need Python 3.11 or later.

```bash
uv tool install "s1flow[eval]"
```

**2. Add the s1flow Skill to your coding agent.**

| Agent | How |
|---|---|
| Claude Code | `/plugin marketplace add gotalab/s1flow`, then `/plugin install s1flow@s1flow` |
| Codex | `codex plugin marketplace add gotalab/s1flow`, then install s1flow from the Plugins directory |
| Antigravity | `agy plugin install https://github.com/gotalab/s1flow/tree/main/plugin`; run it again to update |
| Cursor and other agents | `s1flow init --skill` copies the Skill into `.agents/skills/` and `.claude/skills/` at the Git root |

Plugins update through your agent's plugin manager. `s1flow init --skill` copies the files into your
repository instead, so they change only when you run it again.

**3. Tell your agent what to decide, in your own words.**

> *Use s1flow to decide whether a new GitHub issue is a bug. Call the task is-bug, collect 200 labeled issues, compare the models and show me the result.*

The agent runs `s1flow init`, which creates an `s1flow/` folder and touches nothing else in your repository.
The default line-up needs one key, `OPENROUTER_API_KEY`, and fetching issues needs the `gh` CLI, signed in.

**4. Run your pick in your app.** Your choice is saved as a *policy*: one JSON file holding the model, the
question and the confidence threshold. Your app needs only the base package (`pip install s1flow`), which depends
on just httpx and pydantic, plus a `connections.toml` that lists the models it is allowed to call, including the
one the policy uses ([format](docs/app.md#your-first-decision)).

```python
from s1flow import Client, policies

client = Client(connections="connections.toml")
policy = policies.load(path="s1flow/policies/is-bug/v1.json", client=client,
                       log="decisions.jsonl", keep_state=True)
decision = policy.decide({"title": "Crash on startup", "body": "It panics on an empty file."})
decision.value, decision.probability          # True, 0.93
policy.feedback(decision.decision_id, True)   # the correct answer, once you know it
```

The input has the same fields as the cases the policy was measured on. `log=` keeps each decision and its correct
answer, so `s1flow feedback measure` can score the policy in production and add them as new cases
([Feedback and improvement](docs/feedback.md)).

No labels yet? You can [ship a policy today](docs/app.md) and evaluate it later.

## What you get

- **A comparison you can act on.** Pull cases from GitHub issues, app logs or labels you already have, and run every model and prompt against them. For each one you see how much it can handle at your target accuracy, with confidence intervals, cost and latency.
- **What runs is what you measured.** A policy pins the model, prompt and threshold you evaluated. Change any of them, or the cases, and the old results no longer apply to it.
- **A final test before a policy ships.** A share of your cases is held out while you compare. When you adopt a candidate, it is tested on that share, and one that falls short is not saved.
- **All the major decision models, plus LLMs for comparison.** Jev (TypeSafe), Clef (Cloudflare), d1 (Liquid) and pplx-decider (Perplexity) through TypeSafe's API, Liquid's API, OpenRouter, Vercel AI Gateway or Workers AI, OpenAI's Decisions API, LLMs through LiteLLM, or a provider you write yourself.
- **Production feedback becomes new cases.** Record the correct answer for a decision ID, and it goes into the next comparison.

## What s1flow leaves to your app

s1flow runs one decision the way you measured it, and records the correct answer once you know it so it goes into
the next comparison. What happens around the decision stays in your code or your agent framework: acting on the answer, where unsure answers go (a person, a
larger model, a default), falling back when a call fails, the order and branching of several decisions, and
combining scores. s1flow runs inside your Python app or as the CLI, with no server of its own.
[Why, and what it means for your app](docs/app.md#what-s1flow-leaves-to-your-app).

## Docs

| Page | What it covers |
|---|---|
| [Run decisions in your app](docs/app.md) | your first policy, the SDK, what stays in your app, calling a model directly |
| [Evaluate and compare](docs/evaluate.md) | cases, `report`, charts, thresholds |
| [Policies, evidence and releases](docs/policies.md) | versions, evidence, releasing with a pull request, schemas |
| [Feedback and improvement](docs/feedback.md) | recording correct answers, measuring in production, improving the question |
| [Connections and discovery](docs/connections.md) | which models your app may call, and how config files are found |
| [CLI, agents and CI](docs/cli-and-ci.md) | exit codes, the Agent Skill, GitHub Actions |
| [Develop s1flow](AGENTS.md) | running this repository's checks, the rules for every change, releases |
