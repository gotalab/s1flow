"""scripts/check_changelog.py: a pull request that changes what users see adds a changelog line."""

import subprocess

import pytest
from conftest import load_script

check_changelog = load_script("check_changelog")


def commit(repo, files: dict[str, str]) -> str:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c"], cwd=repo, check=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def base(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path, commit(tmp_path, {"pyproject.toml": '[project]\nversion = "0.1.0a1"\n', "src/s1flow/x.py": "x = 1\n",
                                       "tests/test_x.py": "", "CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n- Earlier.\n\n## 0.1.0a0 (2026-10-01)\n"})


def test_a_change_users_see_needs_a_new_line_under_unreleased(base):
    repo, sha = base
    commit(repo, {"src/s1flow/x.py": "x = 2\n"})
    assert "src/s1flow/x.py" in check_changelog.check(sha)
    commit(repo, {"CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n- Earlier.\n- x is 2.\n\n## 0.1.0a0 (2026-10-01)\n"})
    assert check_changelog.check(sha) is None


def test_a_line_already_there_or_a_line_elsewhere_is_not_new(base):
    repo, sha = base
    commit(repo, {"src/s1flow/x.py": "x = 3\n",
                  "CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n- Earlier.\n\n## 0.1.0a0 (2026-10-01)\n\n- x is 3.\n"})
    assert check_changelog.check(sha) is not None


def test_tests_alone_and_a_release_need_no_line(base):
    repo, sha = base
    commit(repo, {"tests/test_x.py": "def test(): pass\n"})
    assert check_changelog.check(sha) is None
    commit(repo, {"pyproject.toml": '[project]\nversion = "0.1.0a2"\n', "src/s1flow/x.py": "x = 4\n"})
    assert check_changelog.check(sha) is None
