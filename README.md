# SpecFirst QA

[![CI](https://github.com/rupeshkonduru123/specfirst-qa/actions/workflows/ci.yml/badge.svg)](https://github.com/rupeshkonduru123/specfirst-qa/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Specification-quality assurance for agentic AI development.**

SpecFirst QA measures whether a task is specified well enough for an AI agent to execute *before* the agent starts building. It scores completeness, detects ambiguity and contradictions, ranks clarification questions by value of information, generates acceptance tests, and produces an agent-ready brief without inventing missing requirements.

> In simple words: it stops an AI agent from efficiently building the wrong thing because the request was vague.

![SpecFirst QA demo: a vague request scores 8.6/100, SpecFirst QA asks clarification questions, and the clarified specification scores 100/100](assets/specfirst-demo.svg)

## Why this problem matters

Anthropic analysed approximately **400,000 Claude Code sessions from about 235,000 people** and found that people make most planning decisions while Claude makes most execution decisions. Greater domain expertise was associated with more successful sessions. This is platform/session research, not a conventional people survey. Source: [Agentic coding and persistent returns to expertise](https://www.anthropic.com/research/claude-code-expertise).

That division of labour creates a measurable engineering problem: if the human-supplied goal, domain rules, constraints, edge cases, and acceptance criteria are incomplete, the agent must guess. SpecFirst QA makes that readiness visible before execution.

## What is original here?

SpecFirst QA is not a prompt rewriter. Its contribution is the combination of:

1. **Specification Completeness Score** — nine weighted dimensions: goal, users, inputs, outputs, domain rules, constraints, edge cases, acceptance criteria, and scope.
2. **Ambiguity and contradiction detection** — vague terms and conflicting requirements reduce readiness.
3. **Value-of-information clarification ranking** — questions are ordered by expected risk reduction, not presented as an undifferentiated checklist.
4. **Acceptance-test generation** — missing verification is converted into concrete test obligations.
5. **SpecBench** — 240 paired scenarios from 60 base tasks in vague, incomplete, contradictory, and complete forms.

## Quick start

```bash
git clone https://github.com/rupeshkonduru123/specfirst-qa.git
cd specfirst-qa
python -m pip install -e .
specfirst --file examples/vague_request.md
specfirst --file examples/complete_specification.md
```

Example output for a vague request:

```text
Score: 8.6/100 (F)
Readiness: not ready
Predicted failure risk: 97.5%

Ask first:
1. What business or domain rules, formulas, thresholds, and permissions must never be violated?
2. How will we verify success? Provide measurable acceptance criteria and at least one example.
```

Generate an agent-ready brief:

```bash
specfirst --file examples/vague_request.md --brief > agent-brief.md
```

Use it as a quality gate:

```bash
specfirst --file task.md --min-score 70
```

The command exits with status `2` when the specification is below the threshold. Multiple files can be checked by repeating `--file`.

## Use as a GitHub Action

```yaml
- uses: actions/checkout@v5
- uses: rupeshkonduru123/specfirst-qa@v0.1.1
  with:
    file: docs/task-specification.md
    min-score: "70"
```

## Use with pre-commit

```yaml
repos:
  - repo: https://github.com/rupeshkonduru123/specfirst-qa
    rev: v0.1.1
    hooks:
      - id: specfirst-qa
        files: ^docs/specs/.*\.md$
```

## Python API

```python
from specfirst_qa import analyze_specification, render_brief

text = "Build a churn dashboard for analysts from a CSV file."
report = analyze_specification(text)

print(report.score)
print(report.readiness)
for question in report.clarifications:
    print(question.question)

print(render_brief(text, report))
```

## SpecBench

SpecBench contains **240 scenarios**: 60 base tasks, each in four controlled forms.

| Specification quality | Mean score |
| --- | ---: |
| Vague | 1.66 |
| Incomplete | 43.38 |
| Contradictory | 76.00 |
| Complete | 100.00 |

Run it with:

```bash
python scripts/generate_specbench.py
python scripts/run_benchmark.py
```

These are internal paired-template results. They verify that the implementation separates controlled readiness levels; they do **not** by themselves prove external validity or improved agent success. The research plan in [`docs/methodology.md`](docs/methodology.md) defines the external controlled experiment required for that claim.

## Research and adoption plan

- [`docs/methodology.md`](docs/methodology.md) — scoring model, research question, and evaluation design.
- [`docs/specbench.md`](docs/specbench.md) — SpecBench dataset card, intended use, and limitations.
- [`docs/paper_outline.md`](docs/paper_outline.md) — peer-reviewed paper structure and evidence requirements.
- [`docs/adoption_and_survey_plan.md`](docs/adoption_and_survey_plan.md) — adoption metrics and user-impact survey design.

## Limitations

- The current analyzer is deterministic and lexical; it can miss semantic completeness or be gamed by keyword stuffing.
- Failure risk is a transparent heuristic, not yet a calibrated probability.
- SpecBench v0.1 uses controlled templates and needs external, independently labelled task specifications.
- A high score means the specification is more complete, not that the underlying product decision is correct.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Real, anonymised specification examples and external benchmark tasks are especially valuable.

## Citation

See [`CITATION.cff`](CITATION.cff).

## License

MIT. See [`LICENSE`](LICENSE).
