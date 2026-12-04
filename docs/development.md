# Develop s1flow

The checks and the rules for every change are in [AGENTS.md](https://github.com/gotalab/s1flow/blob/main/AGENTS.md).
To call real models from the bench project (`apps/bench`), put its keys in `apps/bench/.env` (ignored by Git);
`uv run s1flow doctor --project apps/bench` names any that are missing.

## The site

The public site, https://gotalab.github.io/s1flow, is `docs/` (and `docs-ja/` under `/ja/`) built with
[Zensical](https://zensical.org). To preview it:

```bash
python scripts/site_benchmarks.py           # writes docs/benchmarks/ from apps/bench/reports (not committed)
uvx zensical==0.1.1 serve                   # the Japanese pages: build -f zensical.ja.toml after the English site
```

## Release

A release pull request raises the version and changes nothing else: `uv run python scripts/release.py 0.1.0aN`
writes it. Merging it publishes: the publish workflow checks that commit, tags it `v<version>` and uploads it to PyPI.
What ships is main when it merges, so changes merged while it is open ship in it too. If a job fails for a reason
outside the code (a runner or PyPI outage), use "Re-run failed jobs" on that run; if the code needs a fix, merge it,
then run the publish workflow from main (Actions → publish → Run workflow).
