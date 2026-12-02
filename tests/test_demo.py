from stripe_decisions import demo
from stripe_decisions.config import ConductorSettings


def test_demo_prints_execution_link_below_result(monkeypatch, tmp_path, capsys):
    class RecordedConductor:
        s = ConductorSettings("https://cluster.example/api", "test-id", "test-secret")

        def execute(self, name, version, inp, *, wait_seconds, correlation_id):
            assert name == "billing_rules_only"
            assert inp["factsSource"] == "fixture"
            assert inp["dryRun"] is True
            return {"workflowId": "workflow-s1"}

        def wait_for(self, workflow_id, *, timeout_s):
            assert workflow_id == "workflow-s1"
            return {"status": "COMPLETED", "output": {"decision": {"decision": "APPROVE_REFUND", "ruleId": "R07"}}}

    monkeypatch.setattr(demo, "ConductorREST", RecordedConductor)
    monkeypatch.setattr(demo, "RESULTS_DIR", tmp_path / "results")

    report = demo.run_demo("rules", "small-duplicate", offline=True)

    assert report["matched"] == report["total"] == 1
    lines = capsys.readouterr().out.splitlines()
    assert report["rows"][0]["scenarioName"] == "small-duplicate"
    assert lines[0].startswith("OK  small-duplicate ")
    assert lines[0].endswith("wf=workflow-s1 status=COMPLETED")
    assert lines[1].strip() == "Execution: https://cluster.example/execution/workflow-s1"
