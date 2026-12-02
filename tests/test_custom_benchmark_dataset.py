import json

import pytest

from stripe_decisions import benchmark as bm, cli, report


CASE = {"id": "T001", "message": "I see two payments for the same add-on.", "gold_intent": "DUPLICATE_CHARGE_CLAIM",
        "difficulty": "obvious", "facts_fixture": "S1", "requestedCents": 0}


def write_cases(path, *cases):
    path.write_text("".join(json.dumps(case) + "\n" for case in cases), encoding="utf-8")


@pytest.mark.parametrize(("field", "value"), [
    ("id", ""), ("message", " "), ("message", "x" * 4001), ("gold_intent", "GUESS"),
    ("difficulty", "other"), ("facts_fixture", "../S1"), ("facts_fixture", "S9"),
    ("requestedCents", True), ("requestedCents", -1), ("currency", "eur"),
])
def test_rejects_invalid_cases_without_echoing_ticket(tmp_path, field, value):
    path = tmp_path / "cases.jsonl"
    write_cases(path, {**CASE, field: value})
    with pytest.raises(ValueError, match=rf"cases\.jsonl:1:.*{field}") as exc:
        bm.load_dataset(path)
    assert CASE["message"] not in str(exc.value)


def test_duplicate_ids_are_rejected(tmp_path):
    path = tmp_path / "cases.jsonl"
    write_cases(path, CASE, CASE)
    with pytest.raises(ValueError, match=r"cases\.jsonl:2:.*duplicate id"):
        bm.load_dataset(path)


@pytest.mark.parametrize(("content", "error"), [("\n", "no cases"), ("not json\n", "invalid JSON"), ("[]\n", "object")])
def test_invalid_dataset_formats_are_rejected(tmp_path, content, error):
    path = tmp_path / "cases.jsonl"
    path.write_text(content)
    with pytest.raises(ValueError, match=error):
        bm.load_dataset(path)


def test_custom_dataset_rebuild_uses_snapshot_and_keeps_default_report(monkeypatch, tmp_path):
    monkeypatch.setattr(bm, "REPO_ROOT", tmp_path)
    result_dir = tmp_path / "results"
    monkeypatch.setattr(bm, "RESULTS_DIR", result_dir)
    source = tmp_path / "custom.jsonl"
    write_cases(source, CASE, {**CASE, "id": "T002"})
    latest = result_dir / "benchmark" / "latest.json"
    latest.parent.mkdir(parents=True)
    latest.write_text("official report")

    def classify(providers, repeats, cost, concurrency, out_dir, dataset, sample_size):
        assert dataset == [CASE]
        rows = [{"provider": provider, "rep": 1, "id": CASE["id"], "intent": CASE["gold_intent"],
                 "gold_intent": CASE["gold_intent"], "difficulty": CASE["difficulty"], "schemaValid": True,
                 "latencyMs": 100.0, "model": "test-model", "usage": {"input_tokens": 1}, "est_cost_usd": 0.0}
                for provider in ("typesafe", "anthropic")]
        write_cases(out_dir / "classifications.jsonl", *rows)
        return rows

    def evaluate(combos, out_dir):
        assert combos == {("S1", "DUPLICATE_CHARGE_CLAIM", 0)}
        entry = {"facts_fixture": "S1", "intent": "DUPLICATE_CHARGE_CLAIM", "requestedCents": 0,
                 "status": "COMPLETED", "decision": "APPROVE_REFUND", "ok": True}
        write_cases(out_dir / "policy_evaluations.jsonl", entry)
        return {next(iter(combos)): entry}

    monkeypatch.setattr(bm, "run_model_only", classify)
    monkeypatch.setattr(bm, "evaluate_policy", evaluate)
    path = bm.run_benchmark(["jev", "claude"], 1, 1, 1, 0, limit=1, dataset_path=source)
    original = json.loads(path.read_text())
    snapshot = path.parent / "dataset.jsonl"
    assert bm.load_dataset(snapshot) == [CASE]
    assert path == result_dir / "runs" / original["meta"]["run_id"] / "report.json"
    assert original["meta"]["dataset"] == "custom.jsonl"
    assert latest.read_text() == "official report"
    source.unlink()

    rebuilt = json.loads(bm.rebuild_report(original["meta"]["run_id"]).read_text())
    assert rebuilt["dataset"] == original["dataset"]
    assert rebuilt["providers"] == original["providers"]
    assert latest.read_text() == "official report"
    monkeypatch.setattr(report, "_charts", lambda *_: None)
    markdown = report.render(path)
    assert "custom.jsonl" in markdown and "117/120" not in markdown and "published copy" not in markdown
    assert original["meta"]["dataset_sha256"] in markdown
    write_cases(snapshot, {**CASE, "message": "Edited after the run"})
    with pytest.raises(ValueError, match="checksum"):
        bm.rebuild_report(original["meta"]["run_id"])


def test_cli_validates_custom_dataset_without_calling_services(tmp_path, capsys):
    path = tmp_path / "bad.jsonl"
    write_cases(path, {**CASE, "facts_fixture": "S9"})
    assert cli.main(["benchmark", "--dataset", str(path), "--validate-dataset"]) == 2
    assert "facts_fixture" in capsys.readouterr().err
    write_cases(path, CASE)
    assert cli.main(["benchmark", "--dataset", str(path), "--validate-dataset"]) == 0
    assert "1 valid case" in capsys.readouterr().out
