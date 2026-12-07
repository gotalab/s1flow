---
translated_from: d268b775e0c9
---

# フィードバックと改善

正解が分かったら判断ごとに記録し、本番でポリシーを測り、記録した判断を新しいケースにします。

## フィードバックを記録する { #record-feedback }

`case_id` はチケットのような業務上の項目を指します。`decision_id` は一つのポリシーが一つの入力について下した一つの判断を指します。フィードバックは、返ってきた判断 ID に対して記録します。issue が編集されたときや、もう一度呼び出したときは、新しい ID になります。

```bash
s1flow feedback record ticket-bug@v1 DECISION_ID true --log decisions.jsonl \
  --path policies/ticket-bug/v1.json
s1flow feedback measure ticket-bug decisions.jsonl --json         # measures; --add also adds the cases
```

レビュー担当がスプレッドシートでラベルを直すときのように、人がまとめて答えを直すときは、判断ごとに `record` せず、一度にインポートします。

```bash
s1flow feedback import ticket-bug@v1 labels.csv --log decisions.jsonl --path policies/ticket-bug/v1.json
```

ファイルは、ヘッダーに `decision_id` と `label` を持つ CSV（ほかの列は無視し、ラベルは `record` と同じように読みます）か、`{"decision_id": ..., "label": ...}` の JSON Lines です。インポートの前に、すべての行を確かめます。問いの答えになっていないラベル、ログ上では別のポリシーが下した判断、2 つのラベルが付いた判断のどれかがあれば、インポートを止め、何も書きません。ログに無い判断 ID は、別のログにあるかもしれないので、通知を出したうえで記録します。

アプリは、記録先を指定しない限り何も記録しません。`policies.load(..., log=PATH)`（または `decide --log`）を渡すか、OpenTelemetry のトレーサープロバイダーを設定してください。どちらも無ければ、最初の `decide` が警告を出し、`feedback` はラベルを捨てずにエラーになります。

## 本番で測る { #measure-in-production }

測定では、不明な ID、食い違う答え、ポリシーのダイジェストが合わないもの、有効な入力に結び付けられないフィードバックを飛ばし、飛ばしたものをそれぞれ報告します。重複したイベントは一度だけ数え、あとからの訂正は同じ判断の履歴に残ります。`measure` は測って、足せるケースを数えるだけです。`--add` を付けると、そのケースを `tasks/<task>/feedback.jsonl` に足します。判断の入力が新しいケースになるのは、その入力を記録していたときだけです。

本番での測定には採用した objective と判断のルールを使います。測定が表すのはフィードバックのある判断だけで、それが判断全体のどれだけに当たるかも報告します。ラベルがたくさんあっても、偏りなく集められたとは限りません。

## 多くのインスタンスで動くアプリを測る { #measure-an-app-that-runs-on-many-instances }

アプリが複数のプロセスやマシンで動くとき、それぞれに `log=` のファイルを置くと記録が分かれます。判断はあるファイルにあり、そのラベルは別のファイルに入ることがあります。OpenTelemetry を使うと、両方を一か所に集められます。s1flow は判断ごとに `s1flow.decide` の span を、ラベルごとに `s1flow.feedback` の span を送り、`feedback measure` はそれを OTLP JSON のエクスポートから読み戻します。s1flow は自前の保存先を持ちません。ファイルは OpenTelemetry Collector が書きます。

アプリでは、OTLP でエクスポートするトレーサープロバイダーを設定し（`pip install "s1flow[otel]" opentelemetry-sdk
opentelemetry-exporter-otlp-proto-http`）、ポリシーは `log=` なしで読み込みます。

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))  # OTEL_EXPORTER_OTLP_ENDPOINT=http://<collector>:4318
trace.set_tracer_provider(provider)
```

Collector では、s1flow の 2 つの span だけを残し、`file` エクスポーターで書き出します。`file` エクスポーターの既定の形式が、`measure` の読む形式です。OTLP JSON で、バッチごとに 1 行です（`compression` と `encoding` は設定しません）。`trace_conditions` は Collector 0.146 以降で使えます。それより古い Collector では、同じ条件を `traces: span:` の下に書きます。アプリの各インスタンスから届くように、レシーバーはすべてのインターフェースで待ち受けます。プライベートなネットワークの中に置いてください。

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

そのうえで、測りたい期間のファイルを渡して測ります（`measure` は渡したファイルをすべてメモリに読み込みます）。

```bash
s1flow feedback measure ticket-bug /var/lib/otel/s1flow*.jsonl
```

- **入力。** span は入力を持たないので、`--add` で span の判断をケースにすることはできません。ケースにしたいときは、各インスタンスでポリシーを `log=` と `keep_state=True` 付きでも読み込み、そのファイルをエクスポートと一緒に渡します。`measure` は両方にある判断を一度だけ数え、入力はファイルから取ります。
- **サンプリング。** サンプラーが捨てた span はファイルに届きません。また、判断とそのラベルはたいてい別のトレースに入ります。アプリのほかの部分をどうサンプリングしても、s1flow の span は残してください。上の `TracerProvider()` の代わりに、次のように作ったプロバイダーを使います。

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

- **ほかから来るラベル。** `feedback record` と `feedback import` は JSONL の `--log` に書きます。そのファイルもエクスポートと一緒に渡します。
- **失われた span。** エクスポートは確実には届きません。途中で失われた span は、`measure` から見えない判断やラベルになります。判断が見つからないラベルは、不明として報告します。

## 問いを改善する { #improve-the-question }

s1flow の Skill を入れたコーディングエージェントは、人がするのと同じやり方で問いを改善します。そのとき、ラベル付きケースの 3 つの分割（学習用、検証用、テスト用）に、それぞれ別の役目を持たせます。

```bash
s1flow report ticket-bug --split train --out work    # the mistakes to write from: work/questions/<variant>.md
s1flow cases check ticket-bug                        # names a variant that repeats a train case's text
s1flow run ticket-bug --models jev/plain,jev/scope   # the variants it wrote in task.py
s1flow report ticket-bug --split val                 # pick among them on cases their writer never read
s1flow adopt ticket-bug jev/plain --reason "..."     # the held-out test, read once, for the pick
```

各バリアントは学習用のケースだけから書きます。今の問いが間違えたケースと、0.9 未満で答えたケースのすべてを、モデルの上位の答えと一緒に読みます（`--split train --out`）。選ぶのは検証用のケースだけで行い、`adopt` は、それまで何も読んでいないテスト用のケースで、選んだものを確かめます。s1flow 自身の比較では、学習用と検証用の間違いをすべて読んで書いた問いは、そのケースでは良い値でしたが、テスト用のケースではそうなりませんでした。学習用から書いて検証用で選んだ問いは、テスト用のケースでも良い値を保ちました。学習用の言葉（あるケースの文、一つの学習用ケースで見つけたキーワードや例）を借りたバリアントは、そのケースにしか合いません。検証用やテスト用のケースが学習用と似た言い回しだと、検証用やテスト用の値にはこの問題が表れません。`cases check` は、学習用ケースの 6 語以上を続けてそのまま使うバリアントを挙げ、Skill は新しいエージェントに、借りた言葉を一つずつ探させます。`report` は、バリアントが、測っているそのケースから書かれたかもしれないことを注記します。その場合、そこでの値は高めに出ます。手順は Skill の `references/improve.md` にあります。
