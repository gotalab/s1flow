"""What the repository tells people to run is what this version has: the commands its docs name, the release its
examples and the Skill pin, and Japanese pages that translate the English ones as they are now."""

import hashlib
import re
import tomllib
from pathlib import Path

from conftest import cli, load_script

ROOT = Path(__file__).resolve().parents[1]
release = load_script("release")
DOCS = release.copied_from(ROOT)
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]

# A command as docs write one: `s1flow X`, uv run / uvx [options] s1flow X, or a code-block line starting s1flow X.
# Prose ("s1flow measures ...") is not read; neither is plain text in YAML, which mixes the two.
RUNNER = r"(?:uv run|uvx)(?: --?[\w-]+(?:[ =]\S+)?)* "
INLINE = re.compile(rf"(?:`|{RUNNER})s1flow ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
LINE = re.compile(r"^\s*(?:\$ )?s1flow ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?", re.M)
PINS = {f"v{VERSION}": release.ACTION, VERSION: release.PACKAGE}  # as scripts/release.py moves them


def named(text: str) -> list[tuple[str, str]]:
    return INLINE.findall(text) + [c for block in FENCE.findall(text) for c in LINE.findall(block)]


def choices(*command: str) -> set[str]:
    """The names `s1flow COMMAND --help` lists: the commands, or a command's sub-commands ({a,b} in its usage, not an
    option's choices: --split {train,val})."""
    shown = cli(*command, "--help").output
    if not command:
        return set(re.findall(r"^  ([a-z][a-z-]*)  ", shown.partition("Commands:")[2].partition("\n\n")[0], re.M))
    return {c for group in re.findall(r"(?<!\w )\{([a-z,-]+)\}", shown.partition("\n\n")[0]) for c in group.split(",")}


def test_the_docs_name_only_commands_the_cli_has():
    commands = choices()
    assert {"init", "run", "report", "adopt", "decide"} <= commands  # the parse found the list
    subcommands = {c: choices(c) for c in commands}
    assert subcommands["feedback"] == {"record", "import", "measure"}  # and finds a command's sub-commands
    unknown = [f"{p.relative_to(ROOT)}: s1flow {c} {sub}".rstrip() for p in DOCS for c, sub in named(p.read_text())
               if c not in commands or (sub and subcommands[c] and sub not in subcommands[c])]
    assert not unknown, f"no such command (s1flow --help lists {', '.join(sorted(commands))}): {unknown}"


# A whole command as docs write one: inline code, or a code-block line (with its `\` continuations), up to a comment.
WHOLE_INLINE = re.compile(rf"`(?:{RUNNER})?s1flow ([^`]+)`")
WHOLE_LINE = re.compile(rf"^\s*(?:\$ )?(?:{RUNNER})?s1flow (.+?)(?:\s+#.*)?$", re.M)
FLAG = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")


def commands(text: str) -> list[list[str]]:
    blocks = [b.replace("\\\n", " ") for b in FENCE.findall(text)]
    return [c.split() for c in WHOLE_INLINE.findall(text) + [c for b in blocks for c in WHOLE_LINE.findall(b)]]


def test_the_docs_pass_only_options_their_command_takes():
    """Each `--option` written in an `s1flow COMMAND [SUB]` command is one `s1flow COMMAND [SUB] --help` lists."""
    top = choices()
    helps: dict[tuple[str, ...], set[str]] = {}

    def options(*command: str) -> set[str]:
        if command not in helps:
            helps[command] = set(FLAG.findall(cli(*command, "--help").output))
        return helps[command]

    checked, unknown = 0, []
    for p in DOCS:
        for words in commands(p.read_text()):
            if not words or words[0] not in top:
                continue
            command = words[:2] if len(words) > 1 and words[1] in choices(words[0]) else words[:1]
            for flag in FLAG.findall(" ".join(words)):
                checked += 1
                if flag not in options(*command):
                    unknown.append(f"{p.relative_to(ROOT)}: s1flow {' '.join(command)} {flag}")
    assert checked > 100  # the parse found the commands
    assert not unknown, f"no such option (see s1flow COMMAND --help): {unknown}"


def anchors(page: Path) -> list[str]:
    """Each heading's anchor: its `{ #anchor }`, else the slug the site gives it."""
    out = []
    for heading in re.findall(r"^#{2,6} (.+)$", FENCE.sub("", page.read_text()), re.M):
        given = re.search(r"\{ #([\w-]+) \}\s*$", heading)
        out.append(given[1] if given else re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", heading.lower()).strip()))
    return out


def test_each_japanese_heading_keeps_the_english_anchor():
    """docs-ja/X.md writes `## 見出し { #english-anchor }`, so links and the language selector land on the same section."""
    moved = [f"docs-ja/{p.name}: {anchors(p)} != {anchors(ROOT / 'docs' / p.name)}"
             for p in sorted(ROOT.glob("docs-ja/*.md")) if anchors(p) != anchors(ROOT / "docs" / p.name)]
    assert not moved, f"give each Japanese heading its English heading's anchor, in the same order: {moved}"


# What an agent reads on every task. Text may be added, on purpose: a rule that no test or lint can catch and that
# agents get wrong. Raise the budget, or add a file, in the same pull request and say why there; any other rule
# becomes a test or a lint. PR #134's ablation found the rules written here before changed nothing agents delivered.
AGENTS_MD_BUDGET = 150  # bytes; 149 today: the check commands
INSTRUCTION_FILES = {"AGENTS.md"}


def test_agents_md_runs_what_ci_runs_and_grows_only_on_purpose():
    """AGENTS.md's code block is the commands the package checks run on every pull request; the file stays within
    AGENTS_MD_BUDGET, and no other instruction file appears unless INSTRUCTION_FILES names it."""
    ci = re.findall(r"^\s*- run: (.+?)(?:\s+#.*)?$", (ROOT / ".github/workflows/tests.yml").read_text(), re.M)
    text = (ROOT / "AGENTS.md").read_text()
    block = FENCE.search(text)
    assert block, "AGENTS.md shows the checks in a code block"
    told = re.findall(r"^(uv .+?)(?:\s+#.*)?$", block[0], re.M)
    ci = list(dict.fromkeys(ci))  # each job syncs first
    assert told == ci, f"AGENTS.md says {told}; .github/workflows/tests.yml runs {ci}"
    size = len(text.encode())
    assert size <= AGENTS_MD_BUDGET, (f"AGENTS.md is {size} bytes, over its budget of {AGENTS_MD_BUDGET}: make the new "
                                      "rule a test or lint, or raise AGENTS_MD_BUDGET here and say why in the pull request")
    known = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".cursor/rules", ".github/copilot-instructions.md",
             ".claude/skills"]
    extra = [f for f in known if (ROOT / f).exists() and f not in INSTRUCTION_FILES]
    assert not extra, f"{extra}: add it to INSTRUCTION_FILES here and say why in the pull request, or put it in AGENTS.md"


def test_the_examples_and_the_skill_pin_the_release_of_this_version():
    """What people copy pins the release of this version: the release pull request (scripts/release.py) moves these
    with the version, and merging it tags and publishes that commit."""
    pins = [(p.relative_to(ROOT), want, ref) for p in DOCS for want, pin in PINS.items() for ref in pin.findall(p.read_text())]
    assert {want for _, want, _ in pins} == set(PINS)  # both kinds are there to check
    stale = [f"{p}: {ref}" for p, want, ref in pins if ref != want]
    assert not stale, f"pyproject.toml's version is {VERSION}: pin the Action at v{VERSION} and the package at =={VERSION} in {stale}"


def source_hash(english: Path) -> str:
    """The English text with this version's pins written as <version>: a release moves the pins on both pages, and
    that changes nothing to translate."""
    return hashlib.sha256(english.read_text().replace(VERSION, "<version>").encode()).hexdigest()[:12]


def test_each_japanese_page_translates_the_english_page_as_it_is_now():
    """docs-ja/X.md translates docs/X.md, and says which text it translated (translated_from: the English file's
    hash). An English change without its translation fails here: update docs-ja/X.md, then its translated_from."""
    english = {p.name for p in ROOT.glob("docs/*.md")}
    japanese = {p.name for p in ROOT.glob("docs-ja/*.md")}
    assert english == japanese, f"docs/ and docs-ja/ should hold the same pages: only in docs/ {sorted(english - japanese)}, only in docs-ja/ {sorted(japanese - english)}"
    stale = []
    for name in sorted(english):
        stamp = re.search(r"^translated_from: (\S+)$", (ROOT / "docs-ja" / name).read_text(), re.M)
        if not stamp or stamp[1] != source_hash(ROOT / "docs" / name):
            stale.append(f"docs-ja/{name} (translated_from: {source_hash(ROOT / 'docs' / name)} once it matches docs/{name})")
    assert not stale, f"these translations are behind their English page: {stale}"
