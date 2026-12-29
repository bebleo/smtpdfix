# Repository Instructions

Start here for AI coding-agent instructions in this repository.

## Repository Paths

The repository root is the top-level directory containing this file, `./AGENTS.md`. In AI instructions, prefix paths relative to that root with `./` (for example, `./docs/CHANGELOG.md`).

## Changelog

- Every modification (code, tests, docs, CI, dependencies, packaging) must add an entry to `./docs/CHANGELOG.md`.
- Use the `changelog` skill at `./.agents/skills/changelog/SKILL.md` and follow the existing entry structure.
- When reviewing changes, check that a changelog entry is present and accurate, and flag it if missing.

## Development

- Read `./docs/CONTRIBUTING.md` for the verified development setup and validation commands.
- Python 3.11 is the minimum supported version. `./tox.ini` defines compatibility, dependency, coverage, lint, and typing environments.
- Run this repository's tests with `pytest -p no:smtpd`: `./tests/conftest.py` explicitly registers the pytest plugin under test, so automatic plugin loading must be disabled.
- Preserve the configured 100% coverage threshold when changing behavior; add focused tests for new or changed behavior.
- Keep changes scoped to the request and follow existing code and test patterns.

## Releases

- While development is in progress, use a development version such as `0.5.4-dev`.
- Before a release, update `__version__` in `./smtpdfix/__init__.py` to match the release type:
  - alpha: `0.5.4a1`;
  - release candidate: `0.5.4rc1`;
  - final release: `0.5.4`.
- For the first alpha, modify the most recent changelog section to use the alpha version and set its real release date. Each subsequent alpha gets a new changelog section.
- When releasing a release candidate, merge the entries from all alpha sections into the release-candidate section. When releasing the final version, merge the entries from all release-candidate sections into the final release section.
- Set the changelog release date to the actual release date for each released alpha, release candidate, or final release.

## Skills

AI-specific reusable instructions live in `./.agents/skills/<skill-name>/SKILL.md`.

Read the relevant skill before making a matching change. Tools that use repository-specific skills should discover them in `./.agents/skills/`; compatibility entry points may link back to this location.
