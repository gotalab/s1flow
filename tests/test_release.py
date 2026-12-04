"""scripts/release.py: a release pull request raises the version and changes nothing else."""

import difflib
import re
import shutil

import pytest
from conftest import load_script

release = load_script("release")


@pytest.fixture
def repo(tmp_path):
    """A copy of what a release touches, with something unreleased in the changelog."""
    for path in [release.ROOT / "pyproject.toml", release.ROOT / "uv.lock", *release.copied_from(release.ROOT)]:
        (tmp_path / path.relative_to(release.ROOT)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, tmp_path / path.relative_to(release.ROOT))
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n\n## Unreleased\n\n- A change.\n\n## 0.1.0a1 (2026-10-01)\n")
    return tmp_path


def test_a_release_moves_the_version_and_every_pin_and_nothing_else(repo):
    old = release.version(repo)
    before = {p: p.read_text() for p in repo.rglob("*") if p.is_file()}
    release.main(["9.9.9a9", "--date", "2026-12-05", "--root", str(repo)])

    assert release.version(repo) == "9.9.9a9"
    assert 'name = "s1flow"\nversion = "9.9.9a9"\n' in (repo / "uv.lock").read_text()
    assert (repo / "CHANGELOG.md").read_text().startswith("# Changelog\n\n## 9.9.9a9 (2026-12-05)\n\n- A change.")
    pins = [ref for p in release.copied_from(repo) for pin in (release.ACTION, release.PACKAGE) for ref in pin.findall(p.read_text())]
    assert pins and set(pins) <= {"v9.9.9a9", "9.9.9a9"}, set(pins)
    for path, text in before.items():  # what .github/workflows/release-only.yml allows outside the changelog
        if path.name != "CHANGELOG.md":
            changed = [line for line in difflib.unified_diff(text.splitlines(), path.read_text().splitlines(), lineterm="", n=0)
                       if re.match(r"[-+](?![-+]{2} )", line)]
            assert all(old in line or "9.9.9a9" in line for line in changed), (path, changed)


def test_nothing_is_released_without_an_unreleased_section(repo):
    (repo / "CHANGELOG.md").write_text("# Changelog\n\n## 0.1.0a1 (2026-10-01)\n")
    with pytest.raises(SystemExit, match="no `## Unreleased`"):
        release.main(["9.9.9a9", "--root", str(repo)])
    assert release.version(repo) != "9.9.9a9"
