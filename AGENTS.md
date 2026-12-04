# Develop s1flow

## Check a change

```bash
uv sync --frozen
uv run pytest -q -n auto --dist worksteal
uv run ruff check
uv run mypy src/s1flow
```
