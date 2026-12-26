---
name: changelog
description: Add entries to ./docs/CHANGELOG.md for every modification made to the repository. Use when making, reviewing, or preparing any change (code, tests, docs, CI, dependencies, packaging).
---

# Updating the changelog

Every modification needs an entry in `./docs/CHANGELOG.md`.

## Structure of the file

- Title `# Change Log`, followed by version sections, newest first.
- Each section is `## Version X.Y.Z`, a blank line, `Release Date: YYYY-MM-DD`, a blank line, then a bullet list.
- Larger releases may group bullets under bold headings such as `**Breaking Changes**` and `**Fixes & Maintenance**`.
- Bullets are full sentences ending with a period, with code in backticks, followed by an issue/PR link and, where relevant, credit to the reporter or contributor:
  `- Fixes an issue. [Issue #123](https://github.com/bebleo/smtpdfix/issues/123) reported by [Name (@user)](https://github.com/user)`

## Steps

1. Read the top of `./docs/CHANGELOG.md` and the `__version__` in `./smtpdfix/__init__.py`.
2. If the newest section's version equals a version that is already released (its `Release Date` is a real date and matches `__version__`), add a new section above it for the next version using `Release Date: Unreleased`. Otherwise add to the existing unreleased section.
3. Add one bullet per modification (dependency bumps, CI/tooling, docs and tests included), matching the style above. Mention removals or behaviour changes under `**Breaking Changes**`, and use `**Fixes & Maintenance**` when the section has both kinds of entries.
4. Link the related issue or pull request when known; use `https://github.com/bebleo/smtpdfix/issues/N` URLs.
5. Don't duplicate existing bullets or alter released sections.
6. When reviewing a change, verify an entry exists and is accurate; request one if missing.
