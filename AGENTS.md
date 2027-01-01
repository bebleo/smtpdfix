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
- For minimum-dependency tests, run `tox run -m mindeps` first; its environments stop at the first test failure. When fixing failures, rerun only the affected environment with `tox run -e ENV -- --lf --lfnf=none` until its failed tests pass. Do not recreate the tox environment or clear its pytest cache between retries. Retry installation or collection errors as needed, and run the complete `mindeps` label again to confirm all fixes.
- Preserve the configured 100% coverage threshold when changing behavior; add focused tests for new or changed behavior.
- Keep changes scoped to the request and follow existing code and test patterns.
- Create one `.venv` as described in `./docs/CONTRIBUTING.md` and reuse it; system Python is externally managed (PEP 668). Run installs as separate commands, not inside long chained commands.

## Completing a Change

- Before finishing, search live documentation and AI instructions (`./README.md`, `./docs/`, `./AGENTS.md`, `./.agents/skills/`) for references made stale by the change (behavior, files, commands, versions) and update them.
- Choose validation that matches the outcome requested (for example, build both the source and wheel distributions when packaging changes) and run `git diff --check`.
- Do not commit or report success while a check is failing. Report skipped, failed, or blocked checks and actions accurately.
- If an action is denied, do not retry or work around it; continue only independent work and report what was blocked.
- Edit files with the editing tools and preserve each file's existing line endings.

## Releases

- While development is in progress, use a development version such as `0.5.5-dev`.
- Before a release, update `project.version` in `./pyproject.toml` to match the release type:
  - alpha: `0.5.5a1`;
  - release candidate: `0.5.5rc1`;
  - final release: `0.5.5`.
- Packaging normalizes `0.5.5-dev` to `0.5.5.dev0` in distribution metadata, so `smtpdfix.__version__` reports the normalized form.
- For the first alpha, modify the most recent changelog section to use the alpha version and set its real release date. Each subsequent alpha gets a new changelog section.
- When releasing a release candidate, merge the entries from all alpha sections into the release-candidate section. When releasing the final version, merge the entries from all release-candidate sections into the final release section.
- Set the changelog release date to the actual release date for each released alpha, release candidate, or final release.

## Skills

AI-specific reusable instructions live in `./.agents/skills/<skill-name>/SKILL.md`.

Read the relevant skill before making a matching change. Tools that use repository-specific skills should discover them in `./.agents/skills/`; compatibility entry points may link back to this location.

Use the `pull-request` skill (`./.agents/skills/pull-request/SKILL.md`) only when asked to open or update a pull request.
