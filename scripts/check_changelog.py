"""Fail a pull request that changes what users see without a line under CHANGELOG.md's `## Unreleased`.

    python scripts/check_changelog.py BASE        # BASE: the commit the pull request merges into

What users see: the package (src/s1flow/), the decide Action (decide/), the Skill (plugin/skills/) and the file
formats (schema/). A release pull request (the version changes) is checked by release-only.yml instead. A change
there that users cannot see (a refactor, a comment) carries the pull request label `no changelog`, which skips this.
"""

import re
import subprocess
import sys
import tomllib

USER_FACING = ("src/s1flow/", "decide/", "plugin/skills/", "schema/")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def unreleased(changelog: str) -> list[str]:
    m = re.search(r"^## Unreleased\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    return [line for line in (m[1] if m else "").splitlines() if line.strip()]


def check(base: str) -> str | None:
    """None when the change passes, else why it fails."""
    version = lambda ref: tomllib.loads(git("show", f"{ref}:pyproject.toml"))["project"]["version"]
    if version(base) != version("HEAD"):
        return None  # a release: release-only.yml checks it
    changed = git("diff", "--name-only", base, "HEAD").split()
    seen = [f for f in changed if f.startswith(USER_FACING)]
    if not seen:
        return None
    before = set(unreleased(git("show", f"{base}:CHANGELOG.md")))
    if any(line not in before for line in unreleased(git("show", "HEAD:CHANGELOG.md"))):
        return None
    return (f"this pull request changes what users see ({', '.join(seen[:5])}{', ...' if len(seen) > 5 else ''}) "
            "and adds no line under `## Unreleased` in CHANGELOG.md. Add one, keeping the version; if users see no "
            "change, label the pull request `no changelog`.")


if __name__ == "__main__":
    why = check(sys.argv[1])
    if why:
        print(f"::error::{why}")
        sys.exit(1)
    print("CHANGELOG.md: ok")
