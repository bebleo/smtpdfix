# Repository Instructions

Start here for AI coding-agent instructions in this repository.

## Repository Paths

The repository root is the top-level directory containing this file, `./AGENTS.md`. In AI instructions, prefix paths relative to that root with `./` (for example, `./docs/CHANGELOG.md`).

## Changelog

- Every modification (code, tests, docs, CI, dependencies, packaging) must add an entry to `./docs/CHANGELOG.md`.
- Use the `changelog` skill at `./.agents/skills/changelog/SKILL.md` and follow the existing entry structure.
- When reviewing changes, check that a changelog entry is present and accurate, and flag it if missing.

## Skills

AI-specific reusable instructions live in `./.agents/skills/<skill-name>/SKILL.md`.

Read the relevant skill before making a matching change. Tools that use repository-specific skills should discover them in `./.agents/skills/`; compatibility entry points may link back to this location.
