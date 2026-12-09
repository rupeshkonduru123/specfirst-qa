"""Generate SpecBench, a labelled specification-quality benchmark.

Each base task appears in four controlled forms: vague, incomplete,
contradictory, and complete.  The paired design lets researchers measure
whether a specification-quality method separates readiness levels while
holding the underlying task constant.
"""

from __future__ import annotations

import json
from pathlib import Path


TASKS = [
    ("analytics", "build a churn dashboard", "analysts", "a CSV file with customer_id, signup_date, and last_login fields", "a dashboard report showing churn by month", "only customers inactive for 90 days count as churned"),
    ("analytics", "create a sales forecast", "sales managers", "a database table with date, region, product, and revenue fields", "a CSV report with forecast revenue by region", "when revenue is missing, exclude the row and count it in a warning"),
    ("data engineering", "build a data-quality pipeline", "data engineers", "JSON records from an API with id, email, and updated_at fields", "a report listing invalid and duplicate records", "only records with a valid email and unique id may pass"),
    ("data engineering", "automate invoice ingestion", "finance operators", "PDF invoice files and a supplier database table", "a CSV export with invoice number, supplier, tax, and total", "if tax is missing, calculate it only when the supplier rule defines a rate"),
    ("web", "build a booking page", "customers", "service, date, time, and contact fields from a web form", "a confirmation page and email response", "only one customer may book the same service time slot"),
    ("web", "create an admin user manager", "admins", "user records from a database table", "a table display with role, status, and last login", "only admins may change roles and every change must be audited"),
    ("ml", "build a fraud scoring service", "risk analysts", "transaction JSON with amount, merchant, device, and timestamp fields", "an API response with fraud score and reason codes", "transactions above the threshold must be sent for manual review"),
    ("ml", "create a document classifier", "operations users", "labelled text documents in a CSV file", "a report with predicted label, confidence, and accuracy", "documents below the confidence threshold must be routed to a human"),
    ("healthcare", "build an appointment reminder", "patients", "appointment data from a database table", "an email and SMS reminder response", "never include diagnosis details in a reminder"),
    ("education", "create a quiz generator", "students", "a topic and difficulty level as input fields", "a quiz report with questions, answers, and explanations", "only questions matching the selected difficulty may be included"),
    ("finance", "build an expense approval workflow", "employees and managers", "expense records with amount, category, receipt file, and submitter", "an approval report with status and reason", "expenses above the policy threshold require manager approval"),
    ("security", "create a login audit report", "security operators", "authentication logs from a database table", "a report showing failed logins by user and IP address", "only accounts with five failures in ten minutes are flagged"),
    ("support", "build a ticket triage tool", "support agents", "ticket text, priority, customer tier, and created_at fields", "a ranked queue display with category and urgency", "enterprise tickets with production impact must be ranked first"),
    ("retail", "create an inventory alert", "store managers", "inventory data with SKU, store, quantity, and reorder_level fields", "an email report of products below reorder level", "only products below reorder level for two consecutive days trigger an alert"),
    ("hr", "build an onboarding checklist", "new employees and managers", "employee role, start date, department, and manager fields", "a checklist display with owner and due date for each task", "only tasks required for the employee role may be shown"),
    ("logistics", "create a delivery route planner", "dispatch operators", "orders with address, weight, time window, and priority fields", "a route report with stop order and estimated arrival", "a route must never exceed vehicle weight capacity"),
    ("marketing", "build a campaign performance report", "marketing analysts", "campaign data with impressions, clicks, cost, and conversions", "a dashboard showing conversion rate and cost per conversion", "when impressions are zero, conversion rate must be reported as unavailable"),
    ("iot", "create a sensor anomaly detector", "facility operators", "sensor JSON with device_id, temperature, humidity, and timestamp", "an alert report with device, anomaly score, and reason", "only readings outside the calibrated threshold for three intervals trigger an alert"),
    ("legal", "build a contract clause extractor", "legal reviewers", "contract PDF files and a clause taxonomy", "a CSV report with clause type, page, and extracted text", "never infer a clause that is not present in the source document"),
    ("product", "create a feature-flag dashboard", "product managers", "feature flag data from an API with name, owner, rollout, and status", "a dashboard display grouped by owner and status", "only flags inactive for 90 days are marked stale"),
]

# Expand the 20 seed tasks into 60 by varying the delivery context.  The
# underlying domain rule stays constant, which is intentional for paired
# evaluation; the context changes users and constraints.
CONTEXTS = [
    ("internal pilot", "Python", "within two weeks"),
    ("customer-facing release", "TypeScript", "within one month"),
    ("regulated production release", "Python", "within six weeks"),
]


def vague(task: str) -> str:
    return f"Please {task}. Make it simple, fast, robust, and user-friendly as soon as possible."


def incomplete(task: str, users: str, inputs: str, outputs: str) -> str:
    return (
        f"Goal: {task} for {users}. Input data: {inputs}. "
        f"Output: {outputs}. Please implement it."
    )


def complete(task: str, users: str, inputs: str, outputs: str, rule: str, context: str, stack: str, deadline: str) -> str:
    return f"""Goal: {task} so that {users} can complete the workflow without manual rework.
Users: {users}; unauthorised users must not access protected records.
Inputs: {inputs}. Example input must be validated against the stated schema and fields.
Outputs: {outputs}. The output format must be documented with an example response.
Domain rules: {rule}. When a rule is violated, reject the record and explain why.
Constraints: implement in {stack} for the {context}, {deadline}; include security and privacy controls and keep latency below two seconds for a representative request.
Edge cases: handle empty, missing, invalid, duplicate, null, and timeout cases without partial output; retry external failures once and then report an error.
Acceptance criteria: done when tests verify the example, accuracy or correctness is measured, invalid inputs pass the failure tests, and the output matches the documented format.
Scope: phase 1 only; out of scope are unrelated redesigns and features not listed here. Do not change unrelated modules.
"""


def contradictory(base: str) -> str:
    return base + "\nAdditional requirement: it must update in real-time, but processing must run as a daily batch. No login is allowed, but only authenticated users may use it."


def main() -> None:
    rows = []
    task_id = 0
    for domain, task, users, inputs, outputs, rule in TASKS:
        for context, stack, deadline in CONTEXTS:
            task_id += 1
            complete_text = complete(task, users, inputs, outputs, rule, context, stack, deadline)
            variants = [
                ("vague", vague(task), ["domain_rules", "acceptance", "edge_cases"], False),
                ("incomplete", incomplete(task, users, inputs, outputs), ["domain_rules", "edge_cases", "acceptance"], False),
                ("contradictory", contradictory(complete_text), [], True),
                ("complete", complete_text, [], False),
            ]
            for quality, specification, expected_missing, expected_contradiction in variants:
                rows.append(
                    {
                        "id": f"specbench-{task_id:03d}-{quality}",
                        "base_task_id": task_id,
                        "domain": domain,
                        "quality": quality,
                        "specification": specification,
                        "expected_missing": expected_missing,
                        "expected_contradiction": expected_contradiction,
                    }
                )

    output = Path(__file__).resolve().parents[1] / "benchmarks" / "specbench.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} scenarios to {output}")


if __name__ == "__main__":
    main()
