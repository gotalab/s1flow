"""Prepare a release pull request: raise the version and change nothing else.

    uv run python scripts/release.py 0.1.0a8                    # the changelog section is dated today
    uv run python scripts/release.py 0.1.0a8 --date 2026-12-05

It sets the version in pyproject.toml and uv.lock, names CHANGELOG.md's `## Unreleased` section `## NEW (DATE)`, and
moves every pin of the decide Action (`gotalab/s1flow/decide@vOLD`) and of the package (`s1flow==OLD`) in what people
copy. Outside the changelog every line it changes names the old or the new version, which is all
.github/workflows/release-only.yml lets a release change. tests/test_docs.py reads the pins with the patterns here.

Merging that pull request publishes: .github/workflows/publish.yml checks the commit, tags it v<version> and uploads it
to PyPI. What ships is main when it merges. If a job fails outside the code (a runner or PyPI outage), use "Re-run
failed jobs" on that run; if the code needs a fix, merge it, then run the publish workflow from main.
"""

import argparse
import datetime
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTION = re.compile(r"gotalab/s1flow(?:/decide)?@([\w.-]+)(?![\w.<-])")  # the Action's ref; not prose naming @v<version>
PACKAGE = re.compile(r"\bs1flow(?:\[[\w,]+\])?==([\w.]+)")


def copied_from(root: Path) -> list[Path]:
    """What people read and copy commands and pins from."""
    return [root / "README.md", root / "AGENTS.md", root / "decide" / "action.yml",
            *sorted(root.glob("docs/*.md")), *sorted(root.glob("docs-ja/*.md")),
            *sorted(root.glob("plugin/skills/**/*.md")), *sorted(root.glob("examples/*"))]


def version(root: Path) -> str:
    return str(tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"])


def edit(path: Path, change) -> None:
    text = path.read_text()
    changed = change(text)
    if changed != text:
        path.write_text(changed)


def release(root: Path, new: str, date: str) -> list[Path]:
    """Raise root's version to `new`; return the files changed."""
    old = version(root)
    if new == old:
        raise SystemExit(f"error: the version is already {old}")
    changelog = (root / "CHANGELOG.md").read_text()
    if not re.search(r"^## Unreleased$", changelog, re.M):
        raise SystemExit("error: CHANGELOG.md has no `## Unreleased` section: nothing to release")
    entry = 'name = "s1flow"\nversion = "{}"\n'
    if entry.format(old) not in (root / "uv.lock").read_text():
        raise SystemExit(f"error: uv.lock does not hold s1flow {old}: run `uv lock` first")
    before = {p: p.read_text() for p in [root / "pyproject.toml", root / "uv.lock", root / "CHANGELOG.md", *copied_from(root)]}

    edit(root / "pyproject.toml", lambda t: re.sub(rf'^version = "{re.escape(old)}"$', f'version = "{new}"', t, count=1, flags=re.M))
    edit(root / "uv.lock", lambda t: t.replace(entry.format(old), entry.format(new), 1))
    edit(root / "CHANGELOG.md", lambda t: re.sub(r"^## Unreleased$", f"## {new} ({date})", t, count=1, flags=re.M))
    for path in copied_from(root):
        edit(path, lambda t: PACKAGE.sub(lambda m: m[0].replace(f"=={old}", f"=={new}"),
                                         ACTION.sub(lambda m: m[0].replace(f"@v{old}", f"@v{new}"), t)))
    return [p for p, text in before.items() if p.read_text() != text]


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("version", help="the new version, e.g. 0.1.0a8")
    p.add_argument("--date", default=datetime.date.today().isoformat(), help="the release date in the changelog")
    p.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    for path in release(a.root, a.version, a.date):
        print(path.relative_to(a.root))


if __name__ == "__main__":
    sys.exit(main())
