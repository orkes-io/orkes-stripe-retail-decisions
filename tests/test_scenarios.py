import pytest

from stripe_decisions.scenarios import demo_cases


@pytest.mark.parametrize(("name", "fixture_id", "decision"), [
    ("small-duplicate", "S1", "APPROVE_REFUND"),
    ("large-duplicate", "S2", "HUMAN_REVIEW"),
    ("upgrade-proration", "S3", "EXPLAIN_CHARGE"),
    ("failed-renewal", "S4", "INVESTIGATE"),
    ("already-refunded", "S5", "NO_ADDITIONAL_REFUND"),
    ("unclear-complaint", "S6", "INVESTIGATE"),
    ("goodwill-credit", "S7", "HUMAN_REVIEW"),
    ("payment-and-decline", "S8", "INVESTIGATE"),
])
def test_named_case_keeps_its_fixture_and_policy_outcome(name, fixture_id, decision):
    case, = demo_cases(name, offline=True)
    assert case["scenario"] == fixture_id
    assert case["scenario_name"] == name
    assert case["expected_decision"] == decision


def test_fixture_mode_rejects_sandbox_only_case():
    with pytest.raises(ValueError, match="requires Stripe sandbox data"):
        demo_cases("refund-verification", offline=True)


def test_named_refund_case_uses_the_existing_seeded_customer_and_is_opt_in(monkeypatch):
    from stripe_decisions import scenarios

    def read_manifest():
        return {"scenarios": {sid: {"customer": f"seeded-{sid}"} for sid in scenarios.SCENARIOS}}

    monkeypatch.setattr(scenarios, "load_manifest", read_manifest)
    case, = demo_cases("refund-verification")
    assert case["case"]["customerId"] == "seeded-S9"
    assert case["case"]["caseId"] == "S9"
    assert "refund-verification" not in {case["scenario_name"] for case in demo_cases()}
    assert {case["scenario_name"] for case in demo_cases(offline=True)} == set(scenarios.scenario_names(offline=True))
