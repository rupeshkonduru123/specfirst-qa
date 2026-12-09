# PyPI Publishing Checklist

SpecFirst QA uses PyPI Trusted Publishing, so no PyPI password or API token is stored in GitHub.

## One-time PyPI setup

1. Create or sign in to a PyPI account and enable two-factor authentication.
2. Open **Account settings → Publishing**.
3. Add a new **pending publisher** using GitHub with these exact values:

| Field | Value |
| --- | --- |
| PyPI project name | `specfirst-qa` |
| Owner | `rupeshkonduru123` |
| Repository name | `specfirst-qa` |
| Workflow filename | `publish-pypi.yml` |
| Environment name | `pypi` |

4. In GitHub repository settings, create an environment named `pypi` if it does not already exist.
5. Add `.github/workflows/publish-pypi.yml` to the repository.
6. Run **Actions → Publish to PyPI → Run workflow** for the first `0.1.1` upload.

After the first successful upload, users can install with:

```bash
pip install specfirst-qa
```

Future GitHub releases will trigger the same workflow automatically. Each release must use a new version number because PyPI does not allow replacing files for an existing version.
