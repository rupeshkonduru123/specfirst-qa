# Methodology

## Research question

Can the quality of a natural-language task specification be measured before an AI agent executes it, and can the highest-value missing information be identified so that clarification reduces failure and rework?

## Original contribution

SpecFirst QA combines four components:

1. **Specification Completeness Score** — a weighted nine-dimension model covering goal, users, inputs, outputs, domain rules, constraints, edge cases, acceptance criteria, and scope.
2. **Defect detection** — ambiguous terms and explicit contradictions reduce the score.
3. **Value-of-information clarification ranking** — missing information is ranked by expected risk reduction, with additional weight for domain rules and acceptance criteria because late discovery commonly causes rework.
4. **SpecBench** — 240 paired scenarios derived from 60 base tasks in vague, incomplete, contradictory, and complete forms.

The framework is not a prompt rewriter. It does not invent requirements. It measures what is present, identifies what is missing, and preserves unresolved questions for the human decision-maker.

## Scoring model

Each dimension receives coverage of 0, 0.45, 0.75, or 1.0 based on independent textual evidence. Dimension points equal weight multiplied by coverage. Ambiguity and contradiction penalties are then applied and the final score is bounded to 0–100.

| Dimension | Weight |
| --- | ---: |
| Goal and outcome | 15 |
| Users and context | 8 |
| Inputs and data | 12 |
| Outputs and behaviour | 12 |
| Domain rules | 15 |
| Constraints | 10 |
| Edge cases and failure behaviour | 10 |
| Acceptance criteria | 13 |
| Scope boundaries | 5 |

## Failure-risk heuristic

Failure risk is a transparent logistic heuristic based on score, ambiguity count, contradiction count, and high-risk domain terms. It is **not yet a calibrated probability**. Calibration against external agent-task outcomes is a required research step before making predictive claims.

## Evaluation plan

The next study should compare four conditions on the same tasks:

1. Raw request given directly to an AI agent.
2. Generic LLM rewrite of the request.
3. Static checklist clarification.
4. SpecFirst QA clarification and agent-ready brief.

Primary outcomes: verified task success, rework rounds, clarification turns, elapsed time, token/cost use, and human-rated requirement fidelity. Results should be reported by task domain and initial specification quality, with confidence intervals and ablations for each SpecFirst QA component.
