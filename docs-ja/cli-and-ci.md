---
translated_from: 0742c0ef945c
---

# CLI、エージェント、CI

## CLI { #the-cli }

どのコマンドにも `--help` があります。機械で読める出力が要るときは `--json` を付けます。通知とエラーは stderr に出ます。終了コードは、0 が成功、1 がゲートを通らなかったか何かが見つかったとき、2 が使い方や設定の誤り、または実行できなかったときです。

## Agent Skill { #the-agent-skill }

Skill は[はじめる](get-started.md#add-the-skill-to-your-coding-agent)のとおりに入れます。プラグインは Cursor のマニフェストも持ち、Agent Plugins の形式に従っているので、Cursor のチーム向けマーケットプレイスにインポートするチームにも向いています。`SKILL.md` は、6 つのリファレンス（collect、measure、ship、app、learn、setup）のうち、各段階でどれを読むかを示します。Skill は `plugin/skills/s1flow/` にあり、プラグインとパッケージの両方にこのフォルダが入っています。Skill は、ケース集め、比較、見直し、改善を同じ CLI で進めます。CLI とは別の実装ではありません。

「はじめる」の例のように頼むと、Skill は `github.py` スクリプトで issue を取ってきて、`cases check`、`run`、`report` を実行し、どの候補を選ぶかはあなたに任せます。

## GitHub Actions { #github-actions }

`decide/action.yml` は、ポリシーで 1 件のケースに答え、`answer`、`probability`、`below_min_probability`、`decision_id`、`policy` を出力します。本体のパッケージと明示的な `connections` の入力を使います。評価用の Action はありません。`adopt` が、実行したその場所で、ホールドアウトしたテスト用のケースで候補を試します。その結果はプルリクエストに含まれます（[ポリシー、証拠、リリース](policies.md#evidence-and-releases)）。

### ポリシーのファイル 1 つから始める { #start-from-one-policy-file }

リポジトリに要るのは次の 4 つです。プロジェクトも、ケースも、評価も要りません。

1. ポリシーのファイル。手で書いたものでも動きます（項目は[アプリで判断を動かす](app.md#your-first-decision)にあります）。たとえば `s1flow/gh-myrepo-bug.json`:

    ```json
    {
      "schema": "s1flow/policy@2",
      "task": "gh-myrepo-bug",
      "version": 1,
      "connection": "jev@openrouter",
      "model_id": "typesafe/jev-1.14",
      "questions": {
        "bug": {
          "question": {"type": "boolean", "instructions": "Does this issue report a bug?"},
          "rule": {"threshold": 0.5, "min_probability": 0.8}
        }
      }
    }
    ```

2. このワークフローが呼んでよいモデルだけを並べた connection のファイル、`s1flow/connections.toml`:

    ```toml
    [models."jev@openrouter"]
    provider = "openrouter"
    id = "typesafe/jev-1.14"
    ```

3. プロバイダの API キーを、リポジトリの secret に置いたもの。ここでは `OPENROUTER_API_KEY` です。
4. ケースを JSON で書き出し、そのファイルを `path` にして Action を呼ぶワークフロー。たとえば `.github/workflows/s1flow-bug.yml`:

    ```yaml
    name: s1flow bug label
    on:
      issues:
        types: [opened]
    permissions:
      contents: read
      issues: write
    jobs:
      decide:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
            with:
              persist-credentials: false
          - id: state
            env:
              TITLE: ${{ github.event.issue.title }}
              BODY: ${{ github.event.issue.body }}
            run: |
              {
                echo 'json<<S1FLOW_EOF'
                jq -cn --arg t "$TITLE" --arg b "${BODY:0:2000}" '{title: $t, body: $b}'
                echo 'S1FLOW_EOF'
              } >> "$GITHUB_OUTPUT"
          - id: s1
            uses: gotalab/s1flow/decide@v0.1.0a10
            with:
              working-directory: s1flow
              policy: gh-myrepo-bug@v1      # the task and version the file holds
              path: gh-myrepo-bug.json
              state: ${{ steps.state.outputs.json }}
              connections: connections.toml # the models this workflow lets the policy call
            env:
              OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
          - if: steps.s1.outputs.answer == 'true' && steps.s1.outputs.below_min_probability != 'true'
            env:
              GH_TOKEN: ${{ github.token }}
              ISSUE: ${{ github.event.issue.number }}
            run: gh issue edit "$ISSUE" -R "$GITHUB_REPOSITORY" --add-label bug
    ```

`s1flow adopt --spec s1flow/gh-myrepo-bug.json --connections s1flow/connections.toml --validate` は、モデルを呼ばずに 2 つのファイルが噛み合っているかを確かめます。誰も評価していないファイルには証拠がありません。ラベル付きのケースで測るまで、`min_probability` は、どこから人が引き取るかについてのあなたの見積もりです。

### タスクの current の版を動かす { #run-a-tasks-current-version }

リポジトリにプロジェクトができたら（`s1flow init` のあと `adopt`）、`path` を外してタスクの名前を渡します。Action は、プロジェクトの `policies/` から、`channels.json` が current と指す版を動かします。ここでは `s1flow/` に、プロジェクトの `policies/` と `s1flow.toml` があります。

```yaml
      - id: s1
        uses: gotalab/s1flow/decide@v0.1.0a10
        with:
          working-directory: s1flow
          policy: gh-myrepo-bug                   # the task's current version
          state: ${{ steps.state.outputs.json }}  # JSON in the shape the task was evaluated on
          connections: s1flow.toml                # the models this workflow lets the policy call
        env:
          OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
```

### 人の答えを記録する { #record-a-persons-answer }

`log` を渡すと答えが 1 件ずつ残ります。そのファイルを artifact としてアップロードしておくと、`s1flow feedback measure` で測れます。人の答えは、手で付けたラベルのように、あとの別のイベントで届くことがよくあります。そのイベントから読める場所に `decision_id` と `policy` を残しておき、`s1flow feedback record` でラベルをそれに対して記録します。モデルにもう一度聞くと、呼び出しが 1 回増えるうえ、ワークフローが動いたときの判断ではなく、新しい判断にラベルが付いてしまいます。[examples/s1flow-decide-issues.yml](https://github.com/gotalab/s1flow/blob/main/examples/s1flow-decide-issues.yml) は、それを issue のコメントに書き、人が `area:` のラベルを付けたときに読み戻します。プロジェクトがないときは、`feedback record` もポリシーをファイルから読みます（`--path gh-myrepo-bug.json`）。`feedback measure` はタスクに照らして測るので、プロジェクトが要ります。

入力はファイルと環境変数で渡し、シェルのコマンドに貼り込むことはありません。ワークフローは選んだパッケージを最初に入れます。実行時にポリシーを読み込んでも、何かがインストールされることはありません。本番のワークフローでは、Action をリリースのタグかコミットの SHA に、パッケージをバージョンに固定してください。パッケージのバージョンは、ポリシーを動かすアプリと揃えます。古い s1flow は、ポリシーのファイルやログにある知らないフィールドを受け付けないからです（[実行用のパッケージを入れる](app.md#install-the-runtime)）。decide の Action を呼ぶワークフローの例は [examples/](https://github.com/gotalab/s1flow/tree/main/examples) にあります。
