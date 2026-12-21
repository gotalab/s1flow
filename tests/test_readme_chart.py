"""The README's comparison chart and the numbers under it are the gh-ruff-area bench report as committed now
(scripts/readme_chart.py writes them). Unlike the package's tests, the first test follows the bench on purpose: a
change that rebuilds that report runs the script in the same change, or the README keeps quoting old numbers. The
other tests give the script a report of their own, so a bench re-run changes none of them."""
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "readme_chart.py"
OWNED = ["README.md", "docs/images/automation-share.svg", "docs/images/automation-share-dark.svg"]
README = """# Title

<!-- readme_chart: written by scripts/readme_chart.py -->
old picture and paragraph
<!-- /readme_chart -->

## Quick start
"""


def test_the_readme_chart_is_the_bench_report_as_it_is_now():
    done = subprocess.run([sys.executable, "-S", str(SCRIPT), "--check"], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def candidate(name: str, accuracy: float | None, share: float | None, *, p50: float = 200.0, at_once: list[int] | None = None,
              usd: float = 0.2, source: str = "billed") -> dict:
    asked = share is not None
    return {"candidate": name, "variant": "base", "n": 200 if asked else 0, "excluded": [] if asked else ["missing run evidence"],
            "value": share, "metrics": {"accuracy": {"value": accuracy}},
            "calls": {"latency": {"p50_ms": p50, "concurrency": at_once or [1]} if asked else None,
                      "cost_per_10k_usd": usd if asked else None, "cost_source": source if asked else None},
            "question": {"criteria": {"linter": "", "formatter": "", "server": ""}}}


def report(*candidates: dict) -> dict:
    return {"n": 200, "at": "2026-01-02T03:04:05Z", "objective": {"label": "coverage at 95% accuracy"}, "candidates": list(candidates)}


LINE_UP = [candidate("alpha@x", 0.93, 0.91, p50=120.0, usd=1.2), candidate("beta@x", 0.915, 0.70, p50=310.0, usd=0.1),
           candidate("gamma@x", 0.80, 0.40), candidate("never-asked", None, None)]


@pytest.fixture
def chart(tmp_path, monkeypatch):
    """The script pointed at a report and a README of the test's own."""
    spec = importlib.util.spec_from_file_location("readme_chart", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    (tmp_path / "docs" / "images").mkdir(parents=True)
    for name in OWNED:
        (tmp_path / name).write_text(README if name == "README.md" else "old picture")
    (tmp_path / "comparison.json").write_text(json.dumps(report(*LINE_UP)))
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "REPORT", tmp_path / "comparison.json")
    monkeypatch.setattr(module, "README", tmp_path / "README.md")
    monkeypatch.setattr(module, "IMAGES", tmp_path / "docs" / "images")
    monkeypatch.setattr(module, "NAMES", {"alpha@x": ("Alpha", "A Corp"), "beta@x": ("Beta 2", "B Labs"), "delta@x": ("Delta", "D Inc")})
    return module


def run(chart, monkeypatch, *args: str):
    monkeypatch.setattr(sys, "argv", ["readme_chart.py", *args])
    chart.main()


def test_a_rebuilt_report_fails_the_check_until_the_script_runs(chart, monkeypatch, capsys):
    before = {name: (chart.ROOT / name).read_text() for name in OWNED}
    with pytest.raises(SystemExit) as stopped:
        run(chart, monkeypatch, "--check")
    assert all(name in str(stopped.value) for name in OWNED) and "python scripts/readme_chart.py" in str(stopped.value)
    assert before == {name: (chart.ROOT / name).read_text() for name in OWNED}  # --check writes nothing

    run(chart, monkeypatch)
    readme = chart.README.read_text()
    assert readme.startswith("# Title\n\n<!-- readme_chart") and readme.endswith("<!-- /readme_chart -->\n\n## Quick start\n")
    assert "old picture" not in readme and "cases: Alpha 91%, 93.0%, 120 ms, $1.20; Beta 2 70%, 91.5%, 310 ms, $0.10." in readme
    assert "these 2 models are within 2 points of each other" in readme and "ranges from 70% to 91%" in readme
    assert "the 2 that\nreach 90% accuracy among the 3 decision models" in readme  # the never-asked one is not counted
    picture = (chart.IMAGES / "automation-share.svg").read_text()
    assert "Alpha (A Corp) 91% automatable, 93.0% accuracy, 120 ms, $1.20; Beta 2 (B Labs) 70% automatable" in picture
    assert "Ruff issues · 3 areas · English · 200 cases" in picture and "apps/bench reports, 2026-01-02" in picture
    assert "Latency: one call at a time, from US East (Ashburn), on the day each model was measured (2026-01-02 or earlier)." in picture
    assert "gamma" not in picture.lower() and "No latency" not in picture and "list price" not in picture
    capsys.readouterr()
    run(chart, monkeypatch, "--check")  # and stays written
    assert capsys.readouterr().out == "up to date\n"

    chart.REPORT.write_text(json.dumps(report(candidate("alpha@x", 0.93, 0.5), *LINE_UP[1:])))  # the bench is re-run
    with pytest.raises(SystemExit):
        run(chart, monkeypatch, "--check")


@pytest.mark.parametrize("accuracy, drawn", [(0.899, False), (0.90, True), (0.95, True)])
def test_the_chart_takes_each_model_at_the_accuracy_floor_or_more(chart, accuracy, drawn):
    rows = chart.rows(report(*LINE_UP, candidate("delta@x", accuracy, 0.99)))
    assert [r["name"] for r in rows] == (["Delta"] if drawn else []) + ["Alpha", "Beta 2"]  # the largest share first


def test_a_model_that_reaches_the_floor_without_a_display_name_stops_the_script(chart):
    with pytest.raises(SystemExit, match="gamma@x reaches 90% accuracy: add its display name to NAMES in readme_chart.py"):
        chart.rows(report(*LINE_UP[:2], candidate("gamma@x", 0.90, 0.40)))


def test_each_row_draws_its_own_numbers(chart):
    """The labels a reader sees and the bars beside them, not only the description: Alpha's row, the first."""
    picture = chart.svg(report(*LINE_UP), dark=False)
    for line in ['<text class="n" x="28" y="138">Alpha</text>',
                 '<rect class="acc" x="184" y="120" width="266.0" height="4" rx="2"/>',  # accuracy 93% of 286
                 '<text class="a" x="476" y="126">93.0%</text>',
                 '<rect class="bar" x="184" y="128" width="260.3" height="16" rx="4"/>',  # share 91% of 286
                 '<text class="v" x="476" y="143">91%</text>',
                 '<rect class="acc" x="560" y="132" width="24.0" height="8" rx="3"/>',  # 120 ms of 400, past Beta's 310
                 '<text class="m" x="648" y="141">120 ms</text>',
                 '<rect class="acc" x="720" y="132" width="48.0" height="8" rx="3"/>',  # $1.20 of $1.50
                 '<text class="m" x="788" y="141">$1.20</text>',
                 '<text class="n" x="28" y="182">Beta 2</text>', '<text class="v" x="476" y="187">70%</text>']:
        assert line in picture, line


@pytest.mark.parametrize("timing", [{"p50_ms": 120.0, "concurrency": [1, 4]}, {"p50_ms": 120.0, "concurrency": [4]},
                                    {"p50_ms": None, "concurrency": None}, None])
def test_latency_is_drawn_only_when_the_report_holds_one_timed_one_call_at_a_time(chart, timing):
    alpha = candidate("alpha@x", 0.93, 0.91)
    alpha["calls"]["latency"] = timing
    data = report(alpha, *LINE_UP[1:])
    assert [r["p50"] for r in chart.rows(data)] == [None, 310.0]
    picture = chart.svg(data, dark=False)
    assert "No latency for Alpha: the report holds none timed one call at a time.</text>" in picture
    assert picture.count('<rect class="track" x="560"') == 1 and '<text class="m" x="648" y="141">—</text>' in picture
    assert "Alpha 91%, 93.0%, no latency, $0.20" in chart.readme_block(data)


def test_a_list_price_is_marked_as_an_estimate_and_the_mark_explained(chart):
    data = report(candidate("alpha@x", 0.93, 0.91, usd=0.288, source="list"), *LINE_UP[1:])
    assert "Alpha 91%, 93.0%, 200 ms, ~$0.29" in chart.readme_block(data)
    picture = chart.svg(data, dark=False)
    assert '<text class="m" x="788" y="141">~$0.29</text>' in picture and "~ API cost estimated from a list price" in picture


@pytest.mark.parametrize("missing", ["value", "cost"])
def test_a_model_at_the_floor_the_chart_cannot_draw_stops_the_script(chart, missing):
    alpha = candidate("alpha@x", 0.93, 0.91)
    if missing == "value":
        alpha["value"] = None  # asked, and no rule reaches the 95% target
    else:
        alpha["calls"]["cost_per_10k_usd"] = None
    with pytest.raises(SystemExit, match="alpha@x reaches 90% accuracy, and the report has no share or no API cost"):
        chart.rows(report(alpha, *LINE_UP[1:]))


def test_a_model_asked_without_reaching_the_target_still_counts_as_measured(chart):
    never_sure = candidate("gamma@x", 0.80, 0.40) | {"value": None}
    assert "among the 3 decision models" in chart.readme_block(report(*LINE_UP[:2], never_sure, LINE_UP[3]))


@pytest.mark.parametrize("timed", [True, False])
def test_a_name_is_written_as_text(chart, monkeypatch, timed):
    monkeypatch.setitem(chart.NAMES, "alpha@x", ("R&D <1>", "A & Co"))
    data = report(candidate("alpha@x", 0.93, 0.91, at_once=[1] if timed else [4]), *LINE_UP[1:])
    ElementTree.fromstring(chart.svg(data, dark=False))  # still one well-formed picture
    assert timed or "No latency for R&amp;D &lt;1&gt;:" in chart.svg(data, dark=False)
    assert '<text class="n" x="28" y="138">R&amp;D &lt;1&gt;</text>' in chart.svg(data, dark=False)
    assert "R&amp;D &lt;1&gt; (A &amp; Co) 91% automatable" in chart.svg(data, dark=False) and "R&amp;D &lt;1&gt; 91%" in chart.readme_block(data)


@pytest.mark.parametrize("accuracies, said", [((0.93, 0.915), "2 points"), ((0.92, 0.90), "2 points"), ((0.9204, 0.90), "3 points"), ((0.91, 0.91), "1 point"), ((0.91, 0.905), "1 point")])
def test_the_paragraph_never_understates_how_far_apart_the_accuracies_are(chart, accuracies, said):
    data = report(candidate("alpha@x", accuracies[0], 0.91), candidate("beta@x", accuracies[1], 0.70))
    assert f"within {said} of each other" in chart.readme_block(data)


def test_a_bar_never_runs_past_its_track(chart):
    data = report(candidate("alpha@x", 1.0, 1.0, p50=1234.0, usd=7.3), *LINE_UP[1:])
    widths = [(float(w), float(full)) for full, w in re.findall(
        r'<rect class="track" x="\d+" y="\d+" width="(\d+)"[^>]*/>\n  <rect class="(?:bar|acc)" x="\d+" y="\d+" width="([\d.]+)"', chart.svg(data, dark=False))]
    assert len(widths) == 6 and all(0 < w <= full for w, full in widths)


def test_fewer_than_two_models_at_the_floor_stop_the_script(chart):
    with pytest.raises(SystemExit, match="1 model reaches 90% accuracy: the chart compares at least two"):
        chart.rows(report(LINE_UP[0], LINE_UP[2]))


def test_free_models_still_get_a_track(chart):
    assert 'width="0.0" height="8"' in chart.svg(report(*(c | {"calls": c["calls"] | {"cost_per_10k_usd": 0.0}} for c in LINE_UP[:2])), dark=False)


def test_another_objective_than_the_one_the_words_name_stops_the_script(chart):
    data = report(*LINE_UP) | {"objective": {"label": "coverage at 90% accuracy"}}
    with pytest.raises(SystemExit, match="the report's objective is coverage at 90% accuracy"):
        chart.rows(data)


def test_the_dark_picture_differs_only_in_its_colours(chart):
    light, dark = chart.svg(report(*LINE_UP), dark=False), chart.svg(report(*LINE_UP), dark=True)
    assert chart.DARK in dark and dark.replace(chart.DARK, "") == light
