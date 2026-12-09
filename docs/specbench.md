# SpecBench Dataset Card

## Summary

SpecBench v0.1 contains 240 specification scenarios derived from 60 base tasks. Each base task appears in four controlled forms:

- **Vague** — a short request with ambiguous quality terms.
- **Incomplete** — goal, users, inputs, and outputs are present, but domain rules, edge cases, and acceptance criteria are missing.
- **Contradictory** — a complete specification with explicit conflicting requirements.
- **Complete** — all nine SpecFirst QA dimensions are represented.

## Fields

| Field | Description |
| --- | --- |
| `id` | Unique scenario identifier |
| `base_task_id` | Identifier shared by the four paired variants |
| `domain` | Task domain |
| `quality` | `vague`, `incomplete`, `contradictory`, or `complete` |
| `specification` | Natural-language task specification |
| `expected_missing` | Dimensions expected to need clarification |
| `expected_contradiction` | Whether an explicit contradiction is present |

## Intended use

- Regression testing specification-quality analyzers.
- Comparing clarification-ranking methods.
- Studying score separation across controlled readiness levels.
- Developing external validation tasks with the same paired structure.

## Limitations

SpecBench v0.1 is template-generated and intentionally controlled. Strong performance on it does not establish external validity, calibrated failure prediction, or improved AI-agent task success. Those claims require independently sourced specifications, executable or human-verified task outcomes, and comparison against credible baselines.

## Reproducibility

```bash
python scripts/generate_specbench.py
python scripts/run_benchmark.py
```

## License

MIT, consistent with the repository license.
