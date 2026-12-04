"""What is committed here is written in English (AGENTS.md): Japanese appears only on the Japanese site, in the
bench's data and in test inputs."""

import io
import re
import subprocess
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAPANESE = re.compile(r"[぀-ヿ㐀-鿿！-｠]")  # kana, kanji, full-width forms
# Where Japanese belongs: the Japanese site and its labels, the bench's Japanese tasks, test fixtures.
PLACES = ("docs-ja/", "docs/.overrides/", "zensical.ja.toml", "apps/bench/", "tests/fixtures/")
EXCEPTIONS = {
    "zensical.toml": "the language selector names the Japanese site in Japanese",
    "plugin/skills/s1flow/references/improve.md": "an example of a Japanese phrase the train-copy check matches",
}


def code_outside_strings(source: str) -> str:
    """A test's Python with its string literals left out: Japanese test inputs are data, comments are not."""
    kept = []
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type not in (tokenize.STRING, tokenize.FSTRING_MIDDLE):
            kept.append(tok.string)
    return " ".join(kept)


def test_committed_text_is_english_outside_the_places_japanese_belongs():
    files = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    found = []
    for name in filter(None, files.split("\0")):
        if name.startswith(PLACES) or name in EXCEPTIONS:
            continue
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue  # binary, or deleted in the working tree
        if name.startswith("tests/") and name.endswith(".py"):
            text = code_outside_strings(text)
        if hit := JAPANESE.search(text):
            found.append(f"{name}: {text[max(0, hit.start() - 20):hit.end() + 20]!r}")
    assert not found, f"write these in English (AGENTS.md), or move them where Japanese belongs ({', '.join(PLACES)}): {found}"
