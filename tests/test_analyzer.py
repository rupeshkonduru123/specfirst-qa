import pytest

from specfirst_qa import analyze_specification, render_brief


COMPLETE = """
Goal: build a churn dashboard so that analysts can identify inactive customers.
Users: analysts only; unauthorised users must not access customer records.
Inputs: a CSV file with customer_id, signup_date, and last_login fields and schema.
Outputs: a dashboard report showing churn by month in a documented format with an example.
Domain rules: only customers inactive for 90 days count as churned; when last_login is missing, exclude the customer and count a warning.
Constraints: implement in Python within two weeks, protect privacy, and keep latency below two seconds.
Edge cases: handle empty, invalid, duplicate, missing, null, and timeout cases without partial output.
Acceptance criteria: done when tests verify the example, correctness is measured, and invalid inputs pass failure tests.
Scope: phase 1 only; out of scope are unrelated redesigns. Do not change unrelated modules.
"""


def test_complete_spec_scores_high():
    report = analyze_specification(COMPLETE)
    assert report.score >= 85
    assert report.readiness == "ready"
    assert report.failure_risk < 0.25


def test_vague_spec_scores_low_and_asks_questions():
    report = analyze_specification("Build a simple fast dashboard ASAP and make it user-friendly.")
    assert report.score < 45
    assert report.failure_risk > 0.6
    assert report.clarifications
    assert "simple" in report.ambiguous_terms


def test_clarifications_are_ranked_by_value_of_information():
    report = analyze_specification("Build a dashboard for analysts using a CSV file.", max_clarifications=9)
    values = [item.value_of_information for item in report.clarifications]
    assert values == sorted(values, reverse=True)


def test_domain_rules_and_acceptance_are_high_value_questions():
    report = analyze_specification("Build a report for managers from database data.", max_clarifications=9)
    asked = {item.dimension for item in report.clarifications[:3]}
    assert "domain_rules" in asked
    assert "acceptance" in asked


def test_contradictions_are_detected_and_penalised():
    text = COMPLETE + " It must update in real-time as a daily batch. No login, but authenticated users only."
    report = analyze_specification(text)
    assert len(report.contradictions) >= 2
    assert report.score < analyze_specification(COMPLETE).score


def test_empty_specification_is_rejected():
    with pytest.raises(ValueError):
        analyze_specification("   ")


def test_report_is_json_serialisable():
    report = analyze_specification(COMPLETE)
    data = report.to_dict()
    assert data["score"] == report.score
    assert len(data["dimensions"]) == 9


def test_brief_contains_questions_and_acceptance_tests():
    text = "Build a dashboard."
    brief = render_brief(text, analyze_specification(text))
    assert "# Agent Task Brief" in brief
    assert "Clarify before execution" in brief
    assert "Acceptance tests" in brief


def test_high_risk_domain_increases_failure_risk():
    base = "Build a report for managers from database data."
    risky = base + " Include payment, password, personal data, and production deletion."
    assert analyze_specification(risky).failure_risk > analyze_specification(base).failure_risk


def test_score_is_bounded():
    report = analyze_specification("simple fast good better best robust scalable secure modern smart etc ASAP")
    assert 0 <= report.score <= 100
