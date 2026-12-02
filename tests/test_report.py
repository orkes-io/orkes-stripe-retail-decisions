import json
from pathlib import Path

import pytest

from stripe_decisions.benchmark import mcnemar_exact
from stripe_decisions import report


ROOT = Path(__file__).resolve().parents[1]


def test_mcnemar_preserves_small_p_values():
    assert mcnemar_exact(20, 0) == pytest.approx(2 ** -19, rel=1e-9)


@pytest.mark.parametrize(("p", "expected"), [(0.0, "Below 0.05 on this dataset"),
                                            (None, "No discordant cases")])
def test_report_distinguishes_zero_p_value_from_no_test(monkeypatch, tmp_path, p, expected):
    data = json.loads((ROOT / "results/benchmark/latest.json").read_text())
    data["comparison"]["mcnemar_exact_p_two_sided"] = p
    path = tmp_path / "report.json"
    path.write_text(json.dumps(data))
    monkeypatch.setattr(report, "_charts", lambda *_: None)
    assert expected in report.render(path)


def test_category_chart_omits_categories_absent_from_dataset(monkeypatch, tmp_path):
    pytest.importorskip("matplotlib")
    from matplotlib.axes import Axes

    data = json.loads((ROOT / "results/benchmark/latest.json").read_text())
    data["dataset"]["by_difficulty"] = {"obvious": 3, "contradictory": 1}
    captured = []
    original = Axes.set_xticks

    def record_xticks(self, ticks, labels=None, **kwargs):
        if labels and any("(n=" in label and "cases)" in label for label in labels):
            captured.append(labels)
        return original(self, ticks, labels, **kwargs)

    monkeypatch.setattr(Axes, "set_xticks", record_xticks)
    report._charts(data, tmp_path / "example")
    assert captured == [["obvious\n(n=3 cases)", "contradictory\n(n=1 cases)"]] * 2
    assert (tmp_path / "example-categories.png").is_file()
