# Contributing

Thanks for your interest in contributing to SMTPDFix. This guide describes a typical contribution from local setup through opening a pull request. Repository-specific checks are based on the project configuration; the GitHub workflow below is conventional and does not establish additional project policies.

## Prepare your workspace

You need Python 3.11 or later and Git. A common workflow is to fork the repository on GitHub, clone your fork, and add the project repository as `upstream`:

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/smtpdfix.git
cd smtpdfix
git remote add upstream https://github.com/bebleo/smtpdfix.git
```

Create a topic branch from the branch you intend to contribute to, replacing `my-contribution` with a descriptive name. Branch naming and commit-message formats are not prescribed here.

```bash
git switch -c my-contribution
```

Create and activate a virtual environment, then install the development dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

In Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1`.

## Make and verify your changes

Add or update tests for behavior changes. The tests exercise SMTPDFix itself, so they explicitly load the `smtpd` pytest plugin in `tests/conftest.py`. Disable automatic plugin loading when running tests to avoid loading it twice:

```bash
pytest -p no:smtpd
```

Run the full tox matrix before submitting when practical:

```bash
tox
```

The configured tox environments cover supported CPython and PyPy versions, selected minimum and latest dependency sets, coverage, lint, and typing. CI requires 100% test coverage. You can run the main checks directly:

```bash
pytest -p no:smtpd --cov --no-cov-on-fail --cov-fail-under=100
isort --check .
flake8 .
mypy
```

Install and run pre-commit if you want the configured hooks to check changes automatically:

```bash
python -m pip install pre-commit
pre-commit install
pre-commit run --all-files
```

To build source and wheel distributions, install the `build` frontend and run:

```bash
python -m pip install build
python -m build .
```

## Releases

While development is in progress, the package version should use the development suffix, for example `0.5.4-dev`. Before publishing a release, update `__version__` in `smtpdfix/__init__.py` to the appropriate release version:

- Alpha: `0.5.4a1`
- Release candidate: `0.5.4rc1`
- Final release: `0.5.4`

For the first alpha, update the most recent changelog section to the alpha version and set the release date. Create a new changelog section for each subsequent alpha. When a release candidate is published, merge the entries from the alpha sections into the release-candidate section. When the final release is published, merge the entries from the release-candidate sections into the final release section. Set the changelog release date to the actual date for every released alpha, release candidate, or final release.

## Prepare a pull request

Before opening a pull request:

1. Review the diff and remove unrelated changes.
2. Update `docs/CHANGELOG.md` for every repository modification, following the changelog skill and the existing unreleased-section format.
3. Run the checks relevant to your change and confirm they pass.
4. Commit the changes and push your topic branch to your fork.
5. Open a pull request against the appropriate project branch. Describe the change, its motivation, and the checks you ran; link related issues when applicable.

Review and respond to feedback, update the branch as needed, and confirm the required CI checks pass before the project maintainers merge the pull request.
