# Contributing

Thank you for improving SpecFirst QA.

## Development

```bash
python -m pip install -e ".[dev]"
python scripts/generate_specbench.py
pytest
```

## Contribution guidelines

- Add tests for every scoring or detection change.
- Keep the core analyzer deterministic and dependency-free unless a change is justified by benchmark evidence.
- Do not add benchmark scenarios that merely repeat existing templates; prefer real, anonymised task specifications with permission to share them.
- When changing dimension weights, report the effect on SpecBench and explain the rationale.
- Never include private company requirements, credentials, or personal data in issues, tests, or benchmark examples.
