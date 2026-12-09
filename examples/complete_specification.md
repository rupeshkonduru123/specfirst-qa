# Churn Dashboard Specification

Goal: build a churn dashboard so that analysts can identify inactive customers without manual spreadsheet work.

Users: analysts only; unauthorised users must not access customer records.

Inputs: a CSV file with customer_id, signup_date, last_login, plan, and region fields. The schema and an example file must be validated before processing.

Outputs: a dashboard report showing churn count and churn rate by month, plan, and region, with a documented CSV export format and an example response.

Domain rules: only customers inactive for 90 days count as churned. When last_login is missing, exclude the customer from the churn numerator and count the record in a data-quality warning. Never count a customer twice in the same month.

Constraints: implement in Python within two weeks, protect customer privacy, and keep dashboard latency below two seconds for 100,000 customers.

Edge cases: handle empty files, invalid dates, duplicate customer_id values, missing fields, null values, and timeout failures without producing partial output.

Acceptance criteria: done when automated tests verify the example dataset, churn calculations are measured against a hand-checked expected result, invalid inputs pass failure tests, and the export matches the documented format.

Scope: phase 1 only. Out of scope are predictive churn modelling, email campaigns, and unrelated dashboard redesigns. Do not change unrelated modules.
