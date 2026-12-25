# CLI, agents and CI

## The CLI

Every command has `--help`. Add `--json` for machine-readable output; notices and errors go to stderr. Exit code 0
means success, 1 means a gate failed or something was found, and 2 means usage, configuration or could not run.

## The Agent Skill

Install the Skill as [Get started](get-started.md#add-the-skill-to-your-coding-agent) shows. The plugin also carries a Cursor
manifest and follows the Agent Plugins format, for teams that import it into a Cursor team marketplace. `SKILL.md`
says which of its six references (collect, measure, ship, app, learn, setup) to read at each stage. It lives in
`plugin/skills/s1flow/`, which the plugin and the package both carry. The Skill drives collecting cases, comparing,
reviewing and improving through the same CLI; it isn't a second implementation.

Given a request like the one in the quick start, the Skill fetches the issues with its `github.py` script, then
runs `cases check`, `run` and `report`, and leaves the choice of candidate to you.

## GitHub Actions

`decide/action.yml` answers one case with a policy and outputs `answer`, `probability`, `below_min_probability`,
`decision_id` and `policy`. It uses the base package and an explicit `connections` input. Evaluation has no
Action: `adopt` tests the candidate on the held-out test cases where you run it, and the pull request carries the
result ([Policies, evidence and releases](policies.md#evidence-and-releases)).

### Start from one policy file

A repository needs four things, and no project, cases or evaluation:

1. A policy file. One you write by hand works ([Run decisions in your app](app.md#your-first-decision) shows its
   fields), for example `s1flow/gh-myrepo-bug.json`:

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

2. A connection file that lists only the models this workflow may call, `s1flow/connections.toml`:

    ```toml
    [models."jev@openrouter"]
    provider = "openrouter"
    id = "typesafe/jev-1.14"
    ```

3. The provider's API key as a repository secret, here `OPENROUTER_API_KEY`.
4. A workflow that writes the case as JSON and calls the Action with the file as `path`, for example
   `.github/workflows/s1flow-bug.yml`:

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

`s1flow adopt --spec s1flow/gh-myrepo-bug.json --connections s1flow/connections.toml --validate` checks the two
files against each other without calling a model. A file nobody evaluated carries no evidence: `min_probability` is
your guess at where a person should take over until labelled cases measure it.

### Run a task's current version

Once the repository has a project (`s1flow init`, then `adopt`), drop `path` and name the task: the Action runs the
version `channels.json` names as current, from the project's `policies/`. Here `s1flow/` holds the project's
`policies/` and `s1flow.toml`:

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

### Record a person's answer

Pass `log` to keep each answer, and upload the file as an artifact for `s1flow feedback measure`. A person's answer
often arrives in a later event, such as a label added by hand. Keep the `decision_id` and `policy` where that event
can read them, and record the label against them with `s1flow feedback record`: asking the model again would cost
another call and give a new decision, not the one the workflow acted on.
[examples/s1flow-decide-issues.yml](https://github.com/gotalab/s1flow/blob/main/examples/s1flow-decide-issues.yml)
writes them in a comment on the issue and reads them back when a person adds an `area:` label.
Without a project, `feedback record` reads the policy from the file too (`--path gh-myrepo-bug.json`);
`feedback measure` needs the project, since it measures against the task.

Input is passed through files and environment variables, never pasted into shell commands. The workflow installs
the package you choose up front; loading a policy at runtime never installs anything. In production workflows,
pin the Action to a release tag or commit SHA, and the package to a version: the same version as the app that runs
the policy, since policy files and logs reject fields an older s1flow doesn't know
([Install the runtime](app.md#install-the-runtime)). See [examples/](https://github.com/gotalab/s1flow/tree/main/examples) for
workflows that call the decide Action.
