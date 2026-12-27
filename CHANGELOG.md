# Changelog

## 0.1.0a10 (2026-12-27)

### Added

- Evaluate and compare says how a slow answer is scored: like any other. Scores read the answers alone, a late answer
  is never counted as a case the model couldn't take, and a time limit is a limit on the calls
  (`Constraints(latency_p90_ms=...)`), which excludes a candidate and leaves its scores as they are. The page gives
  the measurement behind the rule: timed twice, a slow call was rarely slow again. Calling s1flow from your app
  points to it from the time limit, and the Skill's `references/measure.md` carries the rule.

### Changed

- A choice question's evaluation reports AURC in place of AUROC: the answers taken most probable first, the error
  rate of the first k, averaged over every k (lower is better), with its interval. The AUROC it replaces was averaged
  over the options and stayed high whatever the accuracy (0.95 for a model right 58% of the time), so it did not
  tell models apart. `AURC()` is the objective, and a choice no longer takes `AUROC()`. The question report, the
  comparison's metrics (`aurc`, in the evaluation's new `aurc` field) and the Skill's choice playbook name it;
  yes/no, score and box questions keep AUROC. Evaluations saved before keep the AUROC they recorded.
- `s1flow run` times a latency sample first, 30 labelled development cases asked one call at a time and one
  candidate after another, then collects the other answers with every candidate side by side, each at its model's
  concurrency (`--concurrency N` for all). Only the sample's calls record a latency, and reports read latency from
  them alone, so every candidate is timed alike and collecting faster doesn't change it. Before, `--concurrency` ran
  the candidates one after another to keep latency comparable, so re-asking many models took as long as asking each
  in turn. Changing a model's concurrency no longer drops its timings. Candidates that call the same model share its
  concurrency. The report's time estimate is the sample's mean latency times the calls, over the concurrency the
  answers were collected at. Latency in run files written before this change was not timed alone, so reports show
  none until the next `s1flow run` times the sample again: about 30 calls per candidate, the rest from the cache.
- The latency limit is `Constraints(latency_p90_ms=...)`, in place of `latency_p99_ms`, and the report's frontier
  reads the p90 too. A p99 and its spread show only from 100 timed calls: a 30-call sample reads the p99 low (on the
  bench's saved timings, more than 20% low for 37% of the models), while its p50 and p90 stay within a few percent.

## 0.1.0a9 (2026-12-21)

### Changed

- The comparison page the Skill's `charts.py` draws has s1flow's look: white with ink and grey, and dark grey with
  lime when the reader's system is dark (or the page's `<html>` has `data-theme="dark"`). A candidate's route
  (`@openrouter`) is quieter than its name and a narrow screen breaks before it, each column keeps one number of
  decimal places, the note on reading the table sits above it, and a saved SVG or PNG takes the colours on screen.
  Open the page with `#embed` at the end of its address to frame it in another page (`#embed-dark` or
  `#embed-light` to set the theme): it drops its own title and outer margins, and posts its height to the framing
  page.

## 0.1.0a8 (2026-12-16)

### Added

- Feedback and improvement says how an app that runs on many instances is measured from OpenTelemetry instead of
  one log file per instance: s1flow's `s1flow.decide` and `s1flow.feedback` spans, read by `s1flow feedback
  measure` from OTLP JSON (a Collector `file` exporter's default format), and what the join needs from the app's own
  OpenTelemetry setup (no sampling of s1flow spans, `keep_state` logs for new cases). The Skill's
  `references/learn.md` points apps on several instances to it.

### Changed

- s1flow runs on Python 3.11 and later, not only 3.13: an app on 3.11 or 3.12 can install it and call its policy.
  On 3.11 the `eval` extra takes numpy 2.4 and scipy 1.17, the newest releases that support it.
  A policy reads an answer the same on every supported Python: choice and score probabilities are added with
  `math.fsum`, since `sum()` of floats rounds differently before 3.12 and moved a level or the min probability at an edge.
- A policy's `decide` and `adecide` (and so `s1flow decide --policy` and the decide Action) give up after 30
  seconds by default, retries included, and raise `TimedOut`. Before, without `timeout=`, a provider that accepted
  the connection and never answered held a decision for about four minutes (four 60-second attempts). Pass
  `timeout=None` for no limit; `s1flow decide --policy` takes `--timeout SECONDS` and the decide Action a `timeout`
  input.
- Run decisions in your app, CLI, agents and CI and the Skill's `references/app.md` say to use the same s1flow
  version where policies are adopted, in the app and in the CI that runs `feedback measure`: policy files and log
  lines reject fields an older s1flow doesn't know.
- `examples/s1flow-decide-issues.yml` no longer asks the model again when a person labels an issue. The decide job
  writes the decision's id and policy in a comment on the issue, and the feedback job records the person's `area:`
  label against that decision: no second paid call, and the label joins the decision the workflow acted on.
- CLI, agents and CI shows the smallest GitHub Actions setup: a hand-written policy file, a connection file, the
  API key as a secret, and a workflow that writes the case as JSON and calls the decide Action with `path`.
- The README and Get started install the Skill in Antigravity as a plugin: `agy plugin install
  https://github.com/gotalab/s1flow/tree/main/plugin`, instead of copying it with `s1flow init --skill`.
- `s1flow init`'s line-up has Liquid's `d1.3-ultra@openrouter` in place of the older `d1-ultra@openrouter`, which
  Vercel AI Gateway no longer serves; OpenRouter lists both at the same price. The bench's `default` runs `d1.2` in place of `d1.1@openrouter`,
  which OpenRouter no longer serves (every call answered 404).
- The bench's line-up and reports drop the two models that no longer answer: `d1.1@openrouter` (OpenRouter, 404
  since 2026-12-01) and `drex-max-1.1@vercel` (Vercel AI Gateway, 404 by 2026-12-07; `drex-max-1.2@vercel` is its
  successor). Their last numbers stay in the reports as of commit `ae48f1a`.

### Fixed

- A policy decision's time limit holds even when httpx swallows the cancellation (it can when the limit lands while
  it releases a connection): `decide` raises `TimedOut` at the limit instead of returning the answer whenever it
  arrives. With a 1 ms limit against Google's API, 6 of 36 calls answered past it before; none do now.
- The `s1flow.decide` OpenTelemetry span opens before the model call and closes after it, so its length is the
  decision's and the provider's HTTP span (when the app instruments httpx) sits under it. A failed call sets its
  status to `ERROR` and records the exception. Before, the span was made after the call (about 0 ms) and a failure
  left its status unset. Its name and attributes are unchanged; its start time, which `s1flow feedback measure`
  reads as the record's `at`, is now when the call began.
- A policy's `decide` no longer loses the decision when its `log=` file can't be written (a full disk, a missing
  permission). It returns the decision, or raises the call's own error such as `ProviderError`, and logs the lost
  record as an error on the `s1flow` logger. Before, the write's `OSError` replaced both, after the model call was
  paid for.
- An app that decides with both `Client` and `AsyncClient` (a sync and an async endpoint in one FastAPI app)
  keeps one connection pool per event loop. Before, every switch between them dropped the other loop's HTTP client,
  so 20 alternating decisions opened 20 connections; now they open 2.

## 0.1.0a7 (2026-11-25)

### Added

- The Skill has a playbook per question type (`references/types/boolean.md`, `choice.md`, `score.md`, `box.md`): the
  purposes a decision of that type serves, the standard metric and the `task.py` objective for each, what to ask the
  person, and how the hand-off line (the min probability under which a person takes the answer) is set today. It also
  says plainly that an objective which sets no min probability leaves every answer acted on.
- The Skill has a procedure for improving the question (`references/improve.md`). The three shares of the labelled
  cases get three jobs: variants are written from the train mistakes alone, picked on val alone, and `adopt` checks
  the pick on the held-out test. A fresh agent lists what goes wrong, one fresh agent per pattern writes a variant,
  and the rounds stop after two with no gain on val.
- `s1flow report TASK --split train` (or `val`) scores that share of the development cases alone: the list, the
  comparison and the question reports. `adopt` still chooses on both.
- A question's report (`report --out`) lists every case each model got wrong or answered under 0.9, with the label,
  the answer, its probability and the three likeliest answers of a choice or a score: `unsure_or_wrong` in the
  JSON, in the cases file's order, with each case's state and `rationale` under `cases`. The Markdown counts them.
- `s1flow cases check` names each question variant in `task.py` that repeats a train case's text (six words or more
  in a row that the base question does not hold; a Japanese or Chinese character counts as a word, a katakana word
  as one), with the cases it comes from. A question that recites its cases fits them alone, and val and test cannot
  show it when their cases are worded like train's. The Skill's `improve.md` checks every variant this way before
  running it, and has a fresh agent look for the keywords, names and examples a variant borrowed from train.
- The README and Get started name Antigravity: `s1flow init --skill` writes the Skill into `.agents/skills/`, which
  Antigravity reads.

### Changed

- `s1flow decide` lists a choice's probabilities in the order the answer gives them, not
  highest first: ordering them for a reader is the agent's, not the command's.
- `report` notes that a question variant in `task.py` may have been written from the cases it is scored on, so its
  values lean high (on val: or that it was the best of several picked there). The note names the variants, not every
  candidate.

### Removed

- `s1flow optimize`, the `s1flow[optimize]` extra (GEPA), `Gepa`, the optimizer plug-in (`Optimizer`, `Problem`,
  `Found`, the `s1flow.optimizers` entry points), `task.py`'s `optimizer=` and the `tasks/<task>/optimized/` records.
  In a comparison on massive-ja-intent, a coding agent following the Skill wrote a better question than GEPA's
  (test accuracy 90.8% against 85.1%, from 83.9%), so the Skill's procedure is now the one way. A `task.py` that
  sets `optimizer=` fails to load: remove the line. The bench drops the GEPA-written questions of nod-wake,
  massive-ja-intent and gh-ruff-area.

## 0.1.0a6 (2026-11-24)

### Added

- `s1flow feedback import TASK labels.csv --log decisions.jsonl` records many right answers at once, such as labels
  a person corrected: a CSV with `decision_id` and `label` columns, or JSON Lines. Every row is checked first, and
  one wrong row writes nothing. A policy without `log=` (and with no OpenTelemetry tracer provider) now warns on its
  first decide that nothing is recorded, and its `feedback` raises instead of dropping the label.
- A policy holds a score or box question too, not only yes/no and choice: save it with `adopt --spec`, and its
  answers are logged and take feedback like any other (`feedback record <task> <id> 2`, or a box as JSON). `adopt`
  takes a score or box candidate from `report` like any other. `decide --policy` also prints the decision ID.
- `report` names a model and question pair nobody ran under `not run:`, and counts them once there are more than
  five, instead of listing each with "missing run evidence". `adopt --spec` outside a project says to save with
  `--root`. The Skill and `init --task`'s task.py say how to write question variants, and that turning production
  answers into cases needs a project with the task.
- `s1flow decide --model provider:id` (`liquid:d1.2`, `openrouter:typesafe/jev-1.14`) calls a model that no
  `s1flow.toml` names, with no project: try a model on an input before any task or evaluation. Only that
  provider's key is needed. A name in the line-up still comes first, and an explicit `--connections` file still
  lists every model allowed. The Skill starts with this step when the
  person wants to see what a model answers.
- The Skill walks through putting a yes/no or choice decision in production with no evaluation: one connection, a
  hand-written policy saved unevaluated with `adopt --spec`, and a log whose answers become cases later.
- A built-in `liquid` provider for Liquid's own API (`LIQUID_API_KEY`): d1.2 and d1.2-ultra without a gateway in
  between, with text and images, for yes/no, choice, score and box questions. It reports the cost Liquid billed.
  A box the model does not find counts as no answer for that case.
- A built-in `gemini` provider for Google's own Decisions API on the Gemini API (`GEMINI_API_KEY`): Gemini
  Decision 1 without OpenRouter in between, with text, images, audio, video and PDFs. An input Google's safety
  filters block counts as refused for that case.
- `s1flow init`'s line-up adds Gemini Decision 1 (through OpenRouter, the same key), so a new project has a model
  that hears audio, watches video and reads PDFs. The line-up is now four models.
- Audio, video and PDFs as input: `{"type": "audio" | "video" | "pdf", "path" | "url"}` as top-level items of a
  list state, like images, and `decide --audio`, `--video`, `--pdf`. They are sent as the file's own bytes
  (WAV or MP3, MP4, PDF), the same to every model. How many and how large is each model's own limit: a model
  that refuses an input counts as refused for that case.
  A model declares `capabilities.audio`, `video`, `pdf`, and `s1flow models --verify` checks each with an input
  only a model that hears, watches or reads it can answer. Through OpenRouter, Gemini Decision 1 takes all three,
  Clef Omni audio and video, ScaleDown Classify 1 PDFs (the Skill's setup reference has their entries).

- Four question types for the `Client`: `Text`, `Number` and `Date` read a value from the state (`None` when the
  model finds nothing, with `p_null`, `confidence` and `span` where the model gives them), and `RangeEstimate` asks for
  a number between a `min` and a `max` with its p10 - p90 interval. The `openrouter` provider sends them to
  OpenRouter's Extractions route (Clairic, Schematron, Perplexity's Decider v1.3, ScaleDown Extract), a model
  declares them in `capabilities.question_types`, and `s1flow models --verify` checks each. The `liquid` provider
  asks them too (d1.2, d1.2-ultra), in the same call as other questions: `found` is read as 1 - `p_null`, and a
  number in a range as the estimate with its interval.
- A `MultiChoice` question: every option that applies, possibly none, each with its own probability. The `liquid`
  provider asks it (d1.2, d1.2-ultra), `s1flow models --verify` checks it, and evaluation compares it: the label is
  the list of options, an answer is right when its set is exactly the label's, `Coverage` reads the probability of
  the whole set, and the new `OptionF1()` objective counts every option of every case. A policy holds one, and
  `feedback record` takes its options typed as `late,damage` (`none` for none).
- A `Boxes` question: a box for every instance of the target, none when there is none. The `liquid` provider asks
  it (d1.2, d1.2-ultra), `s1flow models --verify` checks it, and evaluation compares it: the label is the list of
  boxes, an answer is right when every label box has an answer box of its own at the IoU bar and none is left over,
  and the new `BoxF1()` objective counts box by box. The report adds box precision, box recall and the count error.
  A policy holds one, and `feedback record` takes its boxes as JSON (`none` for none).
- A box question can be answered with "not in the picture": `BoxAnswer.box` is `None`, with `found` where the model
  gives it (Liquid's d1.2). A box task labels such a case `False`; an answer of no box is right there, and how sure
  it is comes from `found`.
- Evaluation compares those four types. A value read is right when it equals the label, or when nothing is read on
  a case labelled `False` (no value there); reports add the accuracy on the cases with a value and on those with
  none, and `Coverage` reads `p_null` and `confidence`. A `RangeEstimate` task defaults to the new `MeanError()`
  objective, counts an answer as right within half a `step`, or 1% of the range without one
  (`KindParams(tolerance=...)`), and is sure where the p10 - p90 interval is narrow. A policy holds them like any
  other type (`feedback record` takes a number typed as text, and `false` for a case with no value); `cases review`
  does not take them yet.

### Changed

- The `gateway` provider (Vercel AI Gateway) calls `/v1/decisions` instead of the deprecated `/v1/evaluate`. Images
  now reach every model there as `input_image` parts: Drex Max v1.1 refused the old `image_url` parts and Mo read
  them without seeing the picture. Answers saved through `gateway` are asked again, and a policy adopted on one
  needs adopting again; other providers' saved answers stay valid.
- The `liquid` provider reads a box the model did not find as an answer of no box, not as a refusal: in an
  evaluation it is a wrong answer the model was sure of, where it was no answer before. Answers saved through
  `liquid` are asked again, and a policy adopted on one needs adopting again; other providers' saved answers stay
  valid.
- The summary `report --out` writes shows the `coverage` and `sure accuracy` columns only for a task whose
  objective or tiebreak is `Coverage(...)`, at that objective's target. For any other task they were printed at a
  95% target nobody set; `comparison.json` and the comparison page still hold that reference value. A task whose
  Coverage is only a tiebreak now gets its sure answers at the tiebreak's target, not at 95%.
- The comparison page (`charts.py`) orders its columns by what a choice weighs: the task's objective first, then
  latency, then API cost, then the other metrics. The column the table is sorted by carries a mark.
- `optimize` is marked experimental in `--help`, the docs and the Skill: its options and the record it saves may
  change between releases. It works as before.
- The summary `report --out` writes no longer sets a candidate's name in bold: `report` orders the candidates and
  picks none.
- `adopt --spec FILE --check` is now `adopt --spec FILE --validate`. It still validates the spec and its binding
  and writes nothing; "check" now names only `cases check`.
- A case the model refused (or whose input it does not take) is now scored as no answer instead of being left
  out: wrong for accuracy, not accepted for coverage, so every number's denominator is all the labelled cases
  the model answered or refused, and refusing a hard case no longer raises accuracy or coverage. `report` shows
  the refusal rate (`refused`, the share of the scored cases) beside `n`. Numbers change only for a model that
  refused at least one case. A model that answered nothing is still not measured, and a case whose every call
  failed still keeps the candidate out of the comparison.
- `ImageRef` is now `MediaRef`, and state preparation moved from `s1flow.client.images` to `s1flow.client.media`
  (`media.materialize`, `media.prepare(kind, data)`).
- s1flow no longer caps a state at 4 images; a model that takes fewer refuses the case, which counts as refused.
- Upgrading s1flow keeps saved answers, the answer cache and adopted policies: no s1flow version or source is part of
  a request's or a policy's identity any more, only the model, the input, the question and a format number bumped when
  what is sent or how an answer is read changes. Runs, cache entries and policies written by 0.1.0a4 and 0.1.0a5 stay
  current; answers from 0.1.0a2 and 0.1.0a3 stay current where the input's keys were already in sorted order (those
  releases sent the keys as written).

### Removed

- `s1flow check`, the check Action (`gotalab/s1flow@v...`, the repository's root `action.yml`) and `s1flow init --ci`
  are gone. They measured a policy change on their own path, apart from `report` and `adopt`, so the two could
  disagree. The held-out test verdict now comes from `adopt` alone: it tests the picked candidate and does not
  save one that falls short. Delete `.github/workflows/s1flow-check.yml` from a project that has it. The decide
  Action (`gotalab/s1flow/decide`) is unchanged.

### Fixed

- Measuring and choosing, from a whole-project check. Some numbers in `report` and `adopt` move a little once:
  - `run` refuses labels the question cannot score (a yes/no task labelled `0`/`1` or `"true"`) before its first
    call and before it fixes the held-out test share, instead of asking every case and leaving `report` to fail.
  - When the model behind an alias changes, the cases only the earlier model answered count as missing (`report`
    says "N cases the answering model was never asked", where it said "N cases never asked"), and the next `run`
    asks them again, past the cache. Before, they were neither scored nor missing: that candidate was scored on a
    few cases, and every other candidate became unrankable beside it.
  - The cross-validation folds and the 95% intervals no longer depend on the order the calls ended in: the cases
    are read in case-id order. `report` and `adopt` now give a candidate the same intervals (`adopt` also reads the
    test cases, and their count changed the bootstrap draws).
  - A `run` that calls nothing (every case already answered) no longer makes the latency measured before unknown.
    `optimize` asks the model at its own concurrency, so the new candidate's latency is known too.
  - A candidate whose objective has no rule that keeps its constraint (no min probability reaches Coverage's target)
    is left out of the list with the reason, instead of tying at 0 at the top and being refused by `adopt`.
  - `report --out` leaves out runs of a model no longer in `s1flow.toml`, as `report` does, instead of failing.
  - `optimize` leaves out the cases `cases correct` marked unclear or missing. `report` notes that an optimized
    question is scored on the train and val cases it was chosen on, so its values lean high; `adopt` confirms it
    on the held-out test.
  - `feedback measure` shows a share and its interval both in percent (`80.0% [62.0, 91.0]`, not `0.800 [62, 91]`).
- An app's `connections.toml` no longer needs a `default` line: copying a model's entry from `s1flow.toml` is
  enough, where it used to fail with "default: Field required". Without `default`, `doctor` checks every model and
  `run` asks for `--models`. The README's app example now sends the fields the measured cases had and keeps a log,
  so the correct answers can become new cases.
- A production decision on an image (or audio, video, PDF) now becomes a usable case: `feedback measure --add` wrote
  the kept state with its prepared media inline, and every later read of those cases (`cases check`, `run`)
  refused them as a bad media reference. Prepared media are now read back as they are, so the case holds the
  exact bytes the model saw, checked against their sha256 and format.
- An input Google's safety filters block is now recorded as refused (the model's limit, scored as no answer) when
  Gemini Decision 1 is reached through OpenRouter too, not only on Google's own API. Through OpenRouter it was a
  failed call, so the case was left out of the scores.

## 0.1.0a5 (2026-11-12)

### Added

- `policy.decide(state, timeout=SECONDS)` (and `adecide`) caps how long one decision may take, retries and their
  waits included. Past it the call is cancelled and `TimedOut`, a `ProviderError`, is raised and logged as
  `failed`. Without a limit, a throttled provider could hold one decision for minutes.

### Fixed

- An `llm` model on the AI Gateway fetched the gateway's price list on the event loop, holding every other call
  on it (and a timeout) until the fetch ended. It is fetched off the loop now.

## 0.1.0a4 (2026-11-12)

### Changed

- Every model call sends the state with the keys of each JSON object sorted, at any depth; lists keep their order.
  The request identity already ignored key order, so an evaluation case and a production call that differed only in
  key order counted as the same request while the model read different text. As after every release, `run` calls
  the models again instead of reusing answers recorded by an earlier one.

## 0.1.0a3 (2026-11-10)

### Changed

- The chart page (`scripts/charts.py`) opens on a table of every compared candidate across the task's objectives,
  the question type's metrics, API cost and latency, with the best per column highlighted and a ◆ on candidates no
  other matches or beats on every measure shown. Candidates never run and the details are folded away.
- `feedback record` calls no model, so it takes no `--connections` (passing one is a usage error).
- `init --ci` outside a Git repository exits 2 and says why, instead of writing the project without the workflow.
  A bad `--task` id is also refused before anything is written.

### Added

- `doctor --policy TASK --path policies.json --connections FILE` checks a policy from an exported file, outside an
  s1flow project.

### Fixed

- The `policies.load(...)` line `export` prints names `client=`.
- `report` on a task whose cases file is missing, and `feedback measure` on a log that is missing, print one error
  line (exit 2) instead of a traceback.
- `doctor` names a project's Skill copy written by an earlier alpha (0.1.0a2 under 0.1.0a3); the alpha number was
  ignored. Its hint is `s1flow init --skill`, which already updates the files s1flow wrote, without `--force`.
- `init` adds `.write.lock` (the policy store's lock file) to the project's `.gitignore`.
- A `.env` value in quotes followed by a comment (`KEY="value" # note`) is read without the quotes and the comment.
- `adopt` records no `git_sha` in a repository without a commit; it recorded the word `HEAD`.
- The Skill's `scripts/github.py`: the day after a labelling is 24 hours in every time zone (it was 23 where summer
  time applies), and a call that keeps hitting GitHub's secondary rate limit stops with that reason.
- The generated check workflow's comment gives the `doctor --policy` command with the `--connections` it needs.

## 0.1.0a2 (2026-11-01)

### Breaking changes

0.1.0a1 had almost no users, so these come with no migration path: a file in an older format is refused.

- The CLI has 12 commands. `compare` and `rank` are `report`; `tasks` is `report` with no task; `policy create`
  and `policy validate` are `adopt --spec` (with `--check` to validate only); `policy export` is `export`;
  `skill install` is `init --skill`; `optimize prompt` is `optimize`. `promote`, `guide`, `skill path` and
  `github` are gone (the Skill's `scripts/github.py` fetches from GitHub).
- Merging the pull request is the release: `adopt` saves the next version and makes it current. A policy is
  `TASK` or `TASK@vN`; the `next` and named channels are gone. Each switch appends to `policies/<task>/history.jsonl`.
- `adopt` refuses a candidate below on the held-out test unless `--force`. `optimize` writes a candidate and
  makes nothing current. Only `s1flow run` writes `split.json`.
- `check` asks both versions again and compares current with `--against vN`. The Action fails a pending check
  by default, and a pull request that rewrites, renames or removes a saved version.
- `report` marks no pick: `=` marks the candidates tied at the top, ordered only by task.py's `tiebreak`.
- `feedback measure` only measures; `--add` also adds the cases.
- `optimize` runs the optimizer task.py names (`Gepa` by default).
- Files now read only as `s1flow/policy-evaluation@3`, `s1flow/split@2`, `s1flow/optimized@2` and `s1flow/run@2`.
- Evaluation records, runs and cached answers written before retries, case counts and evidence digests were
  recorded are no longer read.
- `S1FLOW_CONNECTIONS` is gone: pass `--connections PATH`, else the project's `s1flow.toml` is read.
- `s1flow init` inside a project adds to it. The Agent Skill is one `SKILL.md` and six references by stage.

### Added

- A task can ask a `Score` question (levels 0 to L-1): `MAE()` is its default objective, with `QWK()` and
  `Accuracy()` of the rounded level; comparison, report and charts read it. A policy still holds a boolean or
  choice question.
- `s1flow models` runs on the base install. `s1flow models --verify` needs only `s1flow[images]`; before, both
  needed `s1flow[eval]` and `s1flow[images]`.
- `tiebreak` takes `"latency"` and `"cost"` beside objectives, in the order that ranks the tied candidates
  (`tiebreak=["cost", "latency"]` puts API cost first).
- `s1flow init --task` writes every default into task.py: `split=Split(test=0.3, k=5, seed=1)`,
  `objective=Accuracy()`, `tiebreak=["latency", "cost"]`, `constraints=Constraints()`. The task measures as it
  did with them left out, and orders tied candidates as 0.1.0a1 did.
