"""Write the README's comparison chart, and the paragraph under it, from the gh-ruff-area bench report.

    python scripts/readme_chart.py [--check]

Reads apps/bench/reports/gh-ruff-area/comparison.json. Writes docs/images/automation-share.svg and
automation-share-dark.svg, and the README's block between its two `readme_chart` comments (the picture with its
alt text, and the paragraph that quotes the numbers). Change the wording here, not in the README. --check writes
nothing and fails when a file is behind (tests/test_readme_chart.py runs it), so a new bench report cannot leave the README
on old numbers. Standard library only: no model calls, no rescoring.

The chart shows every model at MIN_ACCURACY or more over all cases, so its point is models that answer about as
many cases right. A model that reaches it needs its display name in NAMES.
"""
import argparse
from html import escape
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "apps" / "bench" / "reports" / "gh-ruff-area" / "comparison.json"
README = ROOT / "README.md"
IMAGES = ROOT / "docs" / "images"
MIN_ACCURACY = 0.90
BARS, FULL = 184, 286  # where the share bars start and how long a full one is; the longest name ends before them
TIMED_AT = [1]  # latency is shown only when every call was timed alone, as the latency sample of `s1flow run` is
BLOCK = re.compile(r"(?<=<!-- readme_chart: written by scripts/readme_chart\.py -->\n).*?(?=<!-- /readme_chart -->)", re.S)

NAMES = {  # line-up name: (display name, maker)
    "clef-2@openrouter": ("Clef 2", "Cloudflare"),
    "d1.2-ultra": ("d1.2-ultra", "Liquid"),
    "d1.3-ultra": ("d1.3-ultra", "Liquid"),
    "decider-1.3@vercel": ("Decider 1.3", "Perplexity"),
    "decider@openrouter": ("Decider 1.2", "Perplexity"),
    "decision-1.1@openrouter": ("Microsoft Decision 1.1", "Microsoft"),
    "drex-max-1.2@vercel": ("Drex Max 1.2", "Nace AI"),
    "drex-max@openrouter": ("Drex Max", "Nace AI"),
    "mammoth@openrouter": ("mammoth-1", "Baseten"),
    "mo@vercel": ("Mo", "Modaic"),
    "reflex@openrouter": ("Reflex", "Morph"),
}

LIGHT = """\
    text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: #1f2328; }
    .bg { fill: #ffffff; }
    .h { font-size: 20px; font-weight: 700; }
    .ps { font-size: 13px; fill: #6e7781; }
    .n { font-size: 14px; font-weight: 600; }
    .v { font-size: 18px; font-weight: 700; }
    .m { font-size: 14px; font-weight: 600; }
    .a { font-size: 12px; fill: #6e7781; }
    .lg { font-size: 13px; fill: #57606a; }
    .f { font-size: 12px; fill: #6e7781; }
    .track { fill: #eff2f5; }
    .acc { fill: #8c959f; }
    .bar { fill: #0969da; }
    .rule { stroke: #d8dee4; }
"""
DARK = """\
    @media all {
      text { fill: #e6edf3; }
      .bg { fill: #0d1117; }
      .ps, .a, .f { fill: #8b949e; } .lg { fill: #9198a1; }
      .track { fill: #1c2128; } .acc { fill: #768390; }
      .bar { fill: #4493f8; }
      .rule { stroke: #30363d; }
    }
"""
PARAGRAPH = """\
Routing Ruff's issues to the area they concern, these {shown} models are within {spread} of each other on
accuracy, yet the share of issues each can route on its own at a 95% accuracy target ranges from {low} to {high}.
That share needs a confidence with every answer, so the uncertain issues can go to a person while the rest are
acted on. Latency and cost differ too, and do not follow the share. The numbers are a snapshot of the {shown} that
reach {floor} accuracy among the {measured} decision models in the [reports](apps/bench/reports), each task scored
by its own objective, not a ranking of providers; latency depends on where you call from. Your own cases may tell
a different story, which is exactly why you measure them.
"""


def rows(data: dict[str, Any]) -> list[dict[str, Any]]:
    """The models at MIN_ACCURACY or more, the largest share first: name, maker, share, accuracy, latency, cost."""
    if data["objective"]["label"] != "coverage at 95% accuracy":
        sys.exit(f"the chart's words say coverage at 95% accuracy, and the report's objective is {data['objective']['label']}")
    out = []
    for c in measured(data):
        if c["metrics"]["accuracy"]["value"] < MIN_ACCURACY:
            continue
        if c["candidate"] not in NAMES:
            sys.exit(f"{c['candidate']} reaches {MIN_ACCURACY:.0%} accuracy: add its display name to NAMES in {Path(__file__).name}")
        name, maker = NAMES[c["candidate"]]
        calls, timing = c["calls"], c["calls"].get("latency") or {}
        usd = calls["cost_per_10k_usd"]
        if c["value"] is None or usd is None:
            sys.exit(f"{c['candidate']} reaches {MIN_ACCURACY:.0%} accuracy, and the report has no share or no API cost for it: the chart cannot draw it")
        out.append({
            "name": name, "maker": maker, "share": c["value"], "accuracy": c["metrics"]["accuracy"]["value"],
            "p50": timing.get("p50_ms") if timing.get("concurrency") == TIMED_AT else None,
            "usd": usd, "billed": calls["cost_source"] == "billed",
            "cost": ("" if calls["cost_source"] == "billed" else "~") + f"${usd:.2f}",
        })
    if len(out) < 2:
        sys.exit(f"{len(out)} model reaches {MIN_ACCURACY:.0%} accuracy: the chart compares at least two")
    return sorted(out, key=lambda r: (-r["share"], -r["accuracy"], r["name"]))


def measured(data: dict[str, Any]) -> list[dict[str, Any]]:
    """The candidates the report scored: asked the cases, with nothing that rules their numbers out."""
    return [c for c in data["candidates"] if c["n"] and not c["excluded"]]


def nice_ceiling(value: float, step: float) -> float:
    """The full length of a bar's track: the largest value rounded up to a step, and one step when every value is 0."""
    return max(math.ceil(value / step), 1) * step


def latency(row: dict[str, Any]) -> str:
    return "no latency" if row["p50"] is None else f"{row['p50']:.0f} ms"


def svg(data: dict[str, Any], dark: bool) -> str:
    shown = rows(data)
    areas, cases, day = len(areas_asked(data)), data["n"], data["at"][:10]
    ms_full = nice_ceiling(max(r["p50"] or 0 for r in shown), 100)
    usd_full = nice_ceiling(max(r["usd"] for r in shown), 0.5)
    untimed = [escape(r["name"]) for r in shown if r["p50"] is None]
    pitch, top = 44, 120
    last = top + pitch * (len(shown) - 1)
    described = "; ".join(
        f"{r['name']} ({r['maker']}) {r['share']:.0%} automatable, {r['accuracy']:.1%} accuracy, {latency(r)}, {r['cost']}" for r in shown)
    notes = [f"Latency: one call at a time, from US East (Ashburn), on the day each model was measured ({day} or earlier)."]
    if untimed:
        notes.append(f"No latency for {' and '.join(untimed)}: the report holds none timed one call at a time.")
    if not all(r["billed"] for r in shown):
        notes.append("~ API cost estimated from a list price; the others are what the provider billed.")
    height = last + 76 + 18 * len(notes)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img" aria-labelledby="t d">',
        '  <title id="t">Similar accuracy, very different share you can automate</title>',
        '  <desc id="d">For each model: a thick bar for the share of cases it can handle automatically at a 95% accuracy '
        "target, a thin bar for accuracy over all cases, then median latency and API cost per 10,000 cases. "
        f"Ruff issues ({areas} areas · English, {cases} cases), every model at {MIN_ACCURACY:.0%} accuracy or more: {escape(described)}. {' '.join(notes)}</desc>",
        "  <style>", LIGHT + (DARK if dark else "") + "  </style>",
        f'  <rect class="bg" width="860" height="{height}" rx="16"/>',
        '  <text class="h" x="28" y="44">Similar accuracy. Very different automation.</text>',
        f'  <text class="ps" x="28" y="70">Ruff issues · {areas} areas · English · {cases} cases · every model at {MIN_ACCURACY:.0%} accuracy or more</text>',
        f'  <text class="lg" x="{BARS}" y="96">automatable at 95% · thin line: accuracy</text>',
        '  <text class="lg" x="560" y="96">p50 latency</text>',
        '  <text class="lg" x="720" y="96">API cost per 10k</text>',
        f'  <line class="rule" x1="540" x2="540" y1="84" y2="{last + 42}"/>',
    ]
    for i, r in enumerate(shown):
        y = top + pitch * i
        out += [
            f'  <text class="n" x="28" y="{y + 18}">{escape(r["name"])}</text>',
            f'  <rect class="acc" x="{BARS}" y="{y}" width="{FULL * r["accuracy"]:.1f}" height="4" rx="2"/>',
            f'  <text class="a" x="476" y="{y + 6}">{r["accuracy"]:.1%}</text>',
            f'  <rect class="track" x="{BARS}" y="{y + 8}" width="{FULL}" height="16" rx="4"/>',
            f'  <rect class="bar" x="{BARS}" y="{y + 8}" width="{FULL * r["share"]:.1f}" height="16" rx="4"/>',
            f'  <text class="v" x="476" y="{y + 23}">{r["share"]:.0%}</text>',
        ]
        if r["p50"] is None:
            out.append(f'  <text class="m" x="648" y="{y + 21}">—</text>')
        else:
            out += [
                f'  <rect class="track" x="560" y="{y + 12}" width="80" height="8" rx="3"/>',
                f'  <rect class="acc" x="560" y="{y + 12}" width="{80 * r["p50"] / ms_full:.1f}" height="8" rx="3"/>',
                f'  <text class="m" x="648" y="{y + 21}">{latency(r)}</text>',
            ]
        out += [
            f'  <rect class="track" x="720" y="{y + 12}" width="60" height="8" rx="3"/>',
            f'  <rect class="acc" x="720" y="{y + 12}" width="{60 * r["usd"] / usd_full:.1f}" height="8" rx="3"/>',
            f'  <text class="m" x="788" y="{y + 21}">{r["cost"]}</text>',
        ]
    out += [
        f'  <text class="f" x="28" y="{last + 58}">apps/bench reports, {day} · development cases · a dated snapshot, not a ranking of providers</text>',
        *(f'  <text class="f" x="28" y="{last + 76 + 18 * i}">{note}</text>' for i, note in enumerate(notes)),
        "</svg>", "",
    ]
    return "\n".join(out)


def areas_asked(data: dict[str, Any]) -> dict[str, str]:
    """The areas the question lets a model choose from."""
    return next(c["question"]["criteria"] for c in data["candidates"] if c["variant"] == "base")


def readme_block(data: dict[str, Any]) -> str:
    shown = rows(data)
    listed = "; ".join(f"{escape(r['name'])} {r['share']:.0%}, {r['accuracy']:.1%}, {latency(r)}, {r['cost']}" for r in shown)
    accuracies = [r["accuracy"] for r in shown]
    points = math.ceil((max(accuracies) - min(accuracies)) * 100 - 1e-9)  # rounded up: "within" must hold
    picture = (
        "<picture>\n"
        '  <source media="(prefers-color-scheme: dark)" srcset="docs/images/automation-share-dark.svg">\n'
        f'  <img alt="Ruff issues, {data["n"]} cases, every model at {MIN_ACCURACY:.0%} accuracy or more. Share each model can '
        "route on its own at a 95% accuracy target, accuracy over all cases, median latency and API cost per 10,000 "
        f'cases: {listed}." src="docs/images/automation-share.svg">\n'
        "</picture>\n\n")
    return picture + PARAGRAPH.format(
        shown=len(shown), measured=len(measured(data)), floor=f"{MIN_ACCURACY:.0%}",
        spread="1 point" if points <= 1 else f"{points} points",
        low=f"{min(r['share'] for r in shown):.0%}", high=f"{max(r['share'] for r in shown):.0%}")


def outputs() -> dict[Path, str]:
    """Each file this script owns, as the report says it should read now."""
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    readme = README.read_text(encoding="utf-8")
    if not BLOCK.search(readme):
        sys.exit("README.md has no readme_chart block (the two comments around the chart and its paragraph)")
    return {
        IMAGES / "automation-share.svg": svg(data, dark=False),
        IMAGES / "automation-share-dark.svg": svg(data, dark=True),
        README: BLOCK.sub(lambda _: readme_block(data), readme, count=1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="write nothing; fail when a file is behind the report")
    args = parser.parse_args()
    behind = []
    for path, text in outputs().items():
        if path.read_text(encoding="utf-8") != text:
            behind.append(str(path.relative_to(ROOT)))
            if not args.check:
                path.write_text(text, encoding="utf-8")
    if args.check and behind:
        sys.exit(f"behind apps/bench/reports/gh-ruff-area: {', '.join(behind)}. Run: python scripts/readme_chart.py")
    print("\n".join(f"wrote {p}" for p in behind) or "up to date")


if __name__ == "__main__":
    main()
