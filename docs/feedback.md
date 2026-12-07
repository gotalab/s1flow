# Feedback and improvement

Record the correct answer for each decision once you know it, measure the policy in production, and turn logged
decisions into new cases.

## Record feedback

A `case_id` identifies a business item, such as a ticket. A `decision_id` identifies one judgment of one input by
one policy. Record feedback against the decision ID you got back; if the issue is edited or you call again, you
get a new ID.

```bash
s1flow feedback record ticket-bug@v1 DECISION_ID true --log decisions.jsonl \
  --path policies/ticket-bug/v1.json
s1flow feedback measure ticket-bug decisions.jsonl --json         # measures; --add also adds the cases
```

When people correct answers in bulk, such as a reviewer fixing labels in a spreadsheet, import them in one go
instead of one `record` per decision:

```bash
s1flow feedback import ticket-bug@v1 labels.csv --log decisions.jsonl --path policies/ticket-bug/v1.json
```

The file is a CSV whose header has `decision_id` and `label` (other columns are ignored, and a label is read as
`record` reads it), or JSON Lines of `{"decision_id": ..., "label": ...}`. Every row is checked first: a label that
doesn't answer the question, a decision the log holds under another policy, or two labels for one decision stops
the import, and nothing is written. A decision ID the log doesn't hold is recorded, with a notice, since its
decision may be in another log.

Your app records nothing unless it says where: give `policies.load(..., log=PATH)` (or `decide --log`), or set up an
OpenTelemetry tracer provider. Without either, the first `decide` warns, and `feedback` raises instead of dropping
the label.

## Measure in production

Measurement skips unknown IDs, conflicting answers, mismatched policy digests and feedback that can't be tied
to a valid input, and reports each one it skipped. Duplicate events are counted once, and later corrections stay in
the history of the same decision. `measure` only measures and counts the cases it could add; `--add` adds them
to `tasks/<task>/feedback.jsonl`. A decision's input becomes a new case only if that input was logged.

Production measurement uses the objective and decision rule you adopted. It describes only the decisions that
have feedback, and reports what share of decisions that is. Having lots of labels doesn't mean they were
collected without bias.

## Measure an app that runs on many instances

When your app runs as several processes or machines, a `log=` file on each splits the record: a decision is in one
file and its label can land in another. OpenTelemetry brings both to one place instead. s1flow sends a
`s1flow.decide` span for each decision and a `s1flow.feedback` span for each label, and `feedback measure` reads them
back from an OTLP JSON export. s1flow keeps no store of its own: an OpenTelemetry Collector writes the file.

In the app, set a tracer provider that exports over OTLP (`pip install "s1flow[otel]" opentelemetry-sdk
opentelemetry-exporter-otlp-proto-http`), and load the policy without `log=`:

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))  # OTEL_EXPORTER_OTLP_ENDPOINT=http://<collector>:4318
trace.set_tracer_provider(provider)
```

In the Collector, keep the two s1flow spans and write them with the `file` exporter. Its default format is what
`measure` reads: OTLP JSON, one line per batch (set no `compression` and no `encoding`). `trace_conditions` needs
Collector 0.146 or later; older ones write the same conditions under `traces: span:`.
The receiver listens on every interface so the app instances can reach it: keep it on your private network.

```yaml
receivers:
  otlp:
    protocols:
      http:
        endpoint: 0.0.0.0:4318   # the default, localhost:4318, takes no other machine
processors:
  filter/s1flow:
    trace_conditions:   # a span that matches is dropped
      - span.name != "s1flow.decide" and span.name != "s1flow.feedback"
exporters:
  file/s1flow:
    path: /var/lib/otel/s1flow.jsonl
    rotation:
      max_megabytes: 100   # full files are renamed s1flow-<time>-size.jsonl
service:
  pipelines:
    traces/s1flow:
      receivers: [otlp]
      processors: [filter/s1flow]
      exporters: [file/s1flow]
```

Then measure the files for the period you want (`measure` reads every file it is given into memory):

```bash
s1flow feedback measure ticket-bug /var/lib/otel/s1flow*.jsonl
```

- **Inputs.** A span carries no input, so `--add` can't turn its decisions into cases. To add them, also load the
  policy with `log=` and `keep_state=True` on each instance, and pass those files with the export: `measure` counts
  a decision found in both once, and takes its input from the file.
- **Sampling.** A span your sampler drops never reaches the file, and a decision and its label are usually in
  different traces. Keep the s1flow spans whatever the rest of the app samples, with a provider built this way in
  place of `TracerProvider()` above:

  ```python
  from opentelemetry.sdk.trace.sampling import ALWAYS_ON, ParentBased, Sampler, TraceIdRatioBased

  class KeepS1flow(Sampler):
      def __init__(self, rest: Sampler):
          self.rest = rest

      def should_sample(self, parent_context, trace_id, name, *args, **kwargs):
          sampler = ALWAYS_ON if name.startswith("s1flow.") else self.rest
          return sampler.should_sample(parent_context, trace_id, name, *args, **kwargs)

      def get_description(self) -> str:
          return f"KeepS1flow({self.rest.get_description()})"

  provider = TracerProvider(sampler=KeepS1flow(ParentBased(TraceIdRatioBased(0.1))))
  ```

- **Labels from elsewhere.** `feedback record` and `feedback import` write to a JSONL `--log`; pass that file with
  the export.
- **Lost spans.** Export is best effort: a span lost on the way is a decision or a label `measure` never sees. It
  reports a label whose decision it can't find as unknown.

## Improve the question

A coding agent with the s1flow Skill improves the question the way a person would, and keeps the three shares of
the labelled cases to three jobs:

```bash
s1flow report ticket-bug --split train --out work    # the mistakes to write from: work/questions/<variant>.md
s1flow cases check ticket-bug                        # names a variant that repeats a train case's text
s1flow run ticket-bug --models jev/plain,jev/scope   # the variants it wrote in task.py
s1flow report ticket-bug --split val                 # pick among them on cases their writer never read
s1flow adopt ticket-bug jev/plain --reason "..."     # the held-out test, read once, for the pick
```

It writes each variant from the train cases alone: every case the current question got wrong or answered under 0.9,
with the model's top answers (`--split train --out`). It picks on the validation cases alone, and `adopt` checks the
pick on the test share, which nothing read before. In s1flow's own comparison, a question written from every train
and validation mistake scored well on them but not on the test share, while one written from train and picked on
validation held up there. A variant that borrows train's words (a case's text, a keyword or an example found in one
train case) fits those cases alone, and validation and test cannot show it when their cases are worded like train's:
`cases check` names a variant that repeats six words or more of a train case in a row, and the Skill has a fresh
agent look for the words it borrowed one by one. `report` notes that a variant may have been written from the cases
it is scored on, so its values there lean high. The Skill's `references/improve.md` holds the steps.
