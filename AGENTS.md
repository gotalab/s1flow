# Develop s1flow

## Check a change

They run offline and need no API keys. CI runs the same on every pull request (`tests/test_docs.py` keeps this list
equal to it).

```bash
uv sync --frozen
uv run pytest -q -n auto --dist worksteal
uv run ruff check
uv run mypy src/s1flow
```

## What the checks cannot see

- Commit messages and pull requests are in English, like every committed file (a test checks the files): the
  repository is public and its readers are outside users.
- Change formats and interfaces directly. Add no compatibility layer, deprecation path or migration: s1flow is an
  alpha with almost no users.
- The CLI only measures, records and switches: the same input gives the same output. Ranking, recommending,
  highlighting or ordering things for a reader belongs to the Skill (`plugin/skills/s1flow`) or the agent using it,
  never to a command or the files it writes.
- A pull request that changes what users see (the CLI, the Python API, the decide Action, the Skill, file formats)
  adds a line under `## Unreleased` in `CHANGELOG.md` and keeps the version. A release is a pull request of its own:
  `uv run python scripts/release.py <version>` ([docs/development.md](docs/development.md)).
