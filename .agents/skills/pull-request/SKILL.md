---
name: pull-request
description: Prepare and open or update a pull request for this repository. Use only when asked to create, open, or update a pull request.
---

# Delivering a pull request

1. Confirm the base branch (normally `main`) and that the work is on a topic branch, not `main`.
2. Check for a pull request template (`.github/PULL_REQUEST_TEMPLATE.md` or `.github/PULL_REQUEST_TEMPLATE/`) and follow its structure.
3. Confirm `./docs/CHANGELOG.md` has accurate entries, and that documentation affected by the change was audited (see `./AGENTS.md`).
4. Review only the diff against the base branch for scope creep and unrelated changes.
5. Run the checks from `./docs/CONTRIBUTING.md` that match the change, plus `git diff --check`. Do not proceed past a failing check.
6. Commit, push, and open or update the pull request only when asked to. Use separate commits for separate concerns.
7. Report the pull request URL and any skipped, failed, or blocked checks and actions. Do not retry denied actions.
