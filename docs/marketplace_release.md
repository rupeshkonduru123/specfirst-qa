# GitHub Marketplace Release Checklist

## Listing

- **Action name:** SpecFirst QA
- **Description:** Score an AI-agent task specification before execution
- **Primary category:** Code quality
- **Secondary category:** Continuous integration
- **Tag:** `v0.1.1`
- **Release title:** SpecFirst QA v0.1.1

If either category label differs in GitHub's current dropdown, choose the closest available equivalent.

## Release notes

SpecFirst QA checks whether an AI-agent task specification is ready to execute before an agent starts writing code or producing an analysis.

It provides:

- A nine-dimension Specification Completeness Score
- Ambiguity and contradiction detection
- Value-of-information clarification ranking
- Acceptance-test and agent-brief generation
- A minimum-score quality gate for GitHub Actions and pre-commit
- SpecBench: 240 controlled specification scenarios

Example:

```yaml
- uses: actions/checkout@v5
- uses: rupeshkonduru123/specfirst-qa@v0.1.1
  with:
    file: docs/task-specification.md
    min-score: "70"
```

## Publication steps

1. Open `action.yml` in the repository.
2. Click **Draft a release** in the Marketplace banner.
3. Select **Publish this Action to the GitHub Marketplace**.
4. Accept the GitHub Marketplace Developer Agreement if prompted.
5. Confirm GitHub shows **Everything looks good!**
6. Choose the categories above.
7. Enter tag `v0.1.1` and title `SpecFirst QA v0.1.1`.
8. Paste the release notes above.
9. Click **Publish release** and complete two-factor authentication if prompted.
