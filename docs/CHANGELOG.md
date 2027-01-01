# Change Log

## Version 0.5.4

Release Date: 2026-12-31

**Breaking Changes**

- Drops support for Python versions earlier than 3.11.
- Removes macOS testing from the CI workflows. [Issue #495](https://github.com/bebleo/smtpdfix/issues/495)

**Fixes & Maintenance**

- Simplifies Python imports to use individual names where appropriate and removes redundant imports.
- Fixes AUTH PLAIN to accept standard NUL-delimited credentials and handle aborted or malformed requests. [Issue #526](https://github.com/bebleo/smtpdfix/issues/526)
- Fixes CRAM-MD5 to reject unknown usernames and handle aborted or malformed requests. [Issue #526](https://github.com/bebleo/smtpdfix/issues/526)
- Rejects malformed AUTH LOGIN credentials without raising an exception. [Issue #526](https://github.com/bebleo/smtpdfix/issues/526)
- Corrects configuration tests to use `login_username` and `use_ssl`, and fixes certificate generation to return the key path or `None` instead of a list. [Issue #525](https://github.com/bebleo/smtpdfix/issues/525)
- Updates minimum pytest, pytest-asyncio, and pytest-timeout versions for Python 3.12 through 3.14 and expands the minimum-dependency CI matrix. [Issue #524](https://github.com/bebleo/smtpdfix/issues/524)
- Sets the package version to `0.5.4` and updates release examples for future development.
- Removes the README build badge and corrects SMTP examples and certificate and configuration documentation.
- Uses TLS 1.2 or newer for the SSL startup probe; server TLS settings depend on the SSL context.
- Declares minimum runtime and testing dependency versions in `pyproject.toml` and removes the separate minimum and latest requirements files.
- Tests minimum dependencies with uv in Ubuntu CI on all supported CPython and PyPy versions, stopping at the first failure and uploading a log.
- Adds the `mindeps` tox label for all supported interpreters, documents its use, PyPy build prerequisites and fail-fast agent reruns, and points Dependabot at the project metadata.
- Resolves minimum tox dependencies directly from `pyproject.toml` without an intermediate requirements file.
- Removes redundant latest-dependency tox environments and simplifies the `mindeps` label.
- Closes the SSL socket used to confirm the server started, which raised a `ResourceWarning` (reported by pytest as `PytestUnraisableExceptionWarning`) when `use_ssl` is enabled. [Issue #457](https://github.com/bebleo/smtpdfix/issues/457) reported by [John T. Wodder II (@jwodder)](https://github.com/jwodder)
- Adds a regression test that the SSL startup probe socket is closed. [Issue #457](https://github.com/bebleo/smtpdfix/issues/457)
- Treats warnings as errors in the test suite and sets pytest-asyncio's `asyncio_default_fixture_loop_scope` to `function` to remove its deprecation warning, ignoring only the unknown-option warning from older pytest-asyncio releases and aiosmtpd's use of the deprecated `typing.ByteString` on Python 3.15. [Issue #457](https://github.com/bebleo/smtpdfix/issues/457)
- Orders the fixtures in `test_monkeypatch` so the patch is undone before the server stops, avoiding an unclosed event loop.
- Closes the connection that confirms the server started when the SMTP factory fails. aiosmtpd's placeholder protocol left it open, leaking a transport and, from Python 3.12, blocking `stop()`.
- Stops the server in `test_missing_certs`, which previously left it running.
- Raises the Python 3.15 minimum test dependencies to pytest 8.2.0, pytest-asyncio 1.0.0, and pytest-timeout 1.3.1, the earliest versions that run without deprecation warnings on Python 3.15.
- Moves the package version definition to `pyproject.toml` and derives `smtpdfix.__version__` from installed distribution metadata.
- Moves `CODE_OF_CONDUCT.md` to `docs/`. [Issue #483](https://github.com/bebleo/smtpdfix/issues/483)
- Releases the SMTP listening socket when startup exceeds `ready_timeout` so the port can be reused immediately. [Issue #80](https://github.com/bebleo/smtpdfix/issues/80)
- Adds regression tests for startup timeouts, binding errors, and repeated attempts to start a running server. [Issue #80](https://github.com/bebleo/smtpdfix/issues/80)
- Removes the resolved startup timeout issue from the README known issues list. [Issue #80](https://github.com/bebleo/smtpdfix/issues/80)
- Adds `docs/CONTRIBUTING.md` with development setup, validation, packaging, releases, and a conventional contribution workflow.
- Clarifies the contributor guide's pull request instructions for human contributors. [PR #514](https://github.com/bebleo/smtpdfix/pull/514)
- Replaces the README development section with a link to the contributor guide.
- Adds repository-specific testing and change-scope guidance for AI agents in `AGENTS.md`.
- Enforces LF line endings for tracked text files in `.gitattributes` and documents the check in `docs/CONTRIBUTING.md`.
- Adds the `mixed-line-ending` pre-commit hook to rewrite CRLF and mixed line endings to LF.
- Adds an on-demand `pull-request` skill for AI agents and links it from `AGENTS.md`.
- Adds change-completion guidance to `AGENTS.md`: audit documentation for stale references, match validation to the outcome, report blocked actions, and reuse a single virtual environment.
- Moves package metadata and supported tool configuration to `pyproject.toml`, removes `setup.py` and `setup.cfg`, and retains flake8 exclusions in `.flake8`.
- Requires setuptools 77.0.3 or later for PEP 639 license metadata and removes the unmatched `NOTICE*` license-file pattern.
- Updates the README with `pyproject.toml` dependency and distribution build examples.
- Disables markdownlint rules MD024 and MD036 for `docs/CHANGELOG.md`. [Issue #506](https://github.com/bebleo/smtpdfix/issues/506)
- Modernizes type hints to Python 3.11+ standards by removing `from __future__ import annotations`, replacing deprecated `typing.Union` and `typing.Optional` with modern `|` and `X | None` syntax across the codebase.
- Fixes the `SMTPD_PORT` environment variable being ignored so that the fixture now binds the configured port instead of a random free one. [Issue #404](https://github.com/bebleo/smtpdfix/issues/404) reported by [chrisg89 (@chrisg89)](https://github.com/chrisg89)
- Updates `pre-commit-hooks` from v5.0.0 to v6.0.0.
- Updates `pyupgrade` from v3.19.1 to v3.22.0.
- Updates `isort` from 6.0.1 to the 10.0.0b4 beta.
- Updates `flake8` from 7.1.2 to 7.5.0.
- Updates the tox test matrix to Python 3.11 through 3.15 and PyPy 3.11, removing older interpreter versions.
- Updates the mypy and pyupgrade Python targets, minimum dependency markers, and tox dependency test matrix for Python 3.11.
- Documents the Python 3.11 minimum and updates the bug report template example.
- Updates package classifiers to Python 3.11 through 3.15.
- Adds shared `AGENTS.md` instructions and Claude/Copilot pointers for cross-tool AI compatibility, with reusable skills under `./.agents/skills/`.
- Defines the repository root and standardizes root-relative paths in AI instructions.
- Updates the development version to `0.5.4-dev` and documents the alpha, release-candidate, final-release, and changelog merge process in `AGENTS.md` and `README.md`.
- Adds Python 3.15 to CI testing in place of Python 3.14 as the latest tested version. [Issue #498](https://github.com/bebleo/smtpdfix/issues/498)
- Adds a changelog skill describing how to update `docs/CHANGELOG.md`. [PR #493](https://github.com/bebleo/smtpdfix/pull/493)
- Adds Copilot instructions requiring changelog entries for repository changes and reviews. [PR #493](https://github.com/bebleo/smtpdfix/pull/493)

## Version 0.5.3

Release Date: 2025-11-20

- Obsolete refences to `Config.SSL_Cert_Path` removed from the public API. [Issue #392](https://github.com/bebleo/smtpdfix/392) reported by [Holly Evans (@holly-evans)](https://github.com/holly-evans)
- Support for Python 3.13 and 3.14 have been added.
- Testing in tox and Github CI against PyPy 3.11 has been added; testing against PyPy 3.10 in Github CI has been dropped.
- Fixes to improve performance when using SSL [Issue #388](https://github.com/bebleo/smtpdfix/388) [Éloi Rivard](https://github.com/azmeuk)
- Updates Code of Conduct to be adapted from version 3.0 of the Contributor Convenant and revises the contact email for reporting.

## Version 0.5.2

Release Date: 2024-04-21

**Breaking Changes**

- `Config.SSL_Cert_Path` removed from the public API.
- Support for python 3.7 has been dropped.

**Fixes & Maintenance**

- Testing against python 3.8 to 3.12 added to tox and GitHub CI.
- Testing against PyPy in tox is now against versions PyPy 3.9 and PyPy 3.10.
- Stop tox installing when running on GitHub CI.
- Removes deprecated `datetime.utcnow()`. [Issue #338](https://github.com/bebleo/smtpdfix/issues/338).
- Testing against python 3.8 to 3.12 added to tox and GitHub CI.

## Version 0.5.1

Release date: 2023-07-07

- Removes redundant `smtpdfix.typing` module.
- Drop support for PyPy 3.7 from testing.
- Fixes an issue where `tests` would be installed as a package by pip. [Issue #328](https://github.com/bebleo/smtpdfix/issues/328) reported by [thedamnedrhino](https://github.com/thedamnedrhino).

## Version 0.5.0

Release date: 2023-05-02

**Includes Potentially Breaking Changes:**

Previously `smtpdfix` would load a `.env` file automatically using `python-dotenv`. This behaviour has been corrected and .env files must be loaded separately.

Previous versions used port 8025 by default, as of version 0.5.0 a random port is used instead.

- As of version 0.5.0 Smtpdfix no longer uses `python-dotenv` to load a `.env` file by default. [Issue #274](https://github.com/bebleo/smtpdfix/274) reported by [Emmanuel Belair (@e-belair)](https://github.com/e-belair)
- A random unused port is used instead of the default 8025 port. [Issue #280](https://github.com/bebleo/smtpdfix/issues/280) [Éloi Rivard](https://github.com/azmeuk)
- Replaced the deprecated key `license_file` with `license_files` as per warning during build.

## Version 0.4.2

Release date: 2023-03-25

- Pin version of `cryptography` to be 39.0.1 or later and less than 40.0.0 when installing with PyPy to address issues when running under the new version.

## Version 0.4.1

Release date: 2022-10-29

- Adds support for python 3.11.
- Corrects an error related to `aiomsmtpd` that prevented StartTLS commands from working correctly. [Issue #227](https://github.com/bebleo/smtpdfix/227)

## Version 0.4.0

Release date: 2022-09-05

- Support for python 3.6 has been dropped and python 3.7 or later is required. [Issue #113](https://github.com/bebleo/smtpdfix/issues/113)
- `generate_certs` has been removed from the public API. [Issue #95](https://github.com/bebleo/smtpdfix/issues/95)
- Corrects minor error in README.md [Issue #140](https://github.com/bebleo/smtpdfix/issues/140)
- Fixes a previously unreported bug where self-signed certificates would be rejected if no CA was generated and trusted. Now any certificate file, including the one generated internally, will be trusted.
- Drops the dependecy on the `distutils` package in preparation for its removal with python 3.12. [Issue #114](https://github.com/bebleo/smtpdfix/issues/114)
- Updates the `ready_timeout` from five seconds to ten seconds to mitigate issues where the fixture fails to start in time. See [Issue #80](https://github.com/bebleo/smtpdfix/issues/80)
- Previously the `AuthController._get_ssl_context.resolve_context` method would return `None` if the `file_` argument was `None`. This will now raise an error instead. The method has been renamed `_resolve_context` to clarify that it should not be considered part of the public API.
- Adds PyPy 3.9 to CI and `tox.ini` along with appropriate entries in the `minimum\requirements.txt` to reflect that PyPy 3.9 requires cryptography >= 37.0.0. [Issue #166](https://github.com/bebleo/smtpdfix/issues/166)
- Mark the Authenticator class as being abstract by setting the metaclass to be `abc.ABCMeta` and decorating the methods with `@abc.abstractmethod`
- On systems where the hostname does not resolve to an IP address the key and certificate will now generate. [Issue #195](https://github.com/bebleo/smtpdfix/195) reported by [Andreas Motl (@amotl)](https://github.com/amotl).

## Version 0.3.3

Release date: 2021-11-18

- Removes newline in description that causes errors when installing.
- Updates the setup architecture to be inline with more recent reccomendations to use `setup.cfg` over `setup.py`.

## Version 0.3.2

Release date: 2021-10-24

- Compatible with python 3.10.
- Overwrites `Controller._trigger_server` in `AuthController` to remove the call to wrap_socket in the case that there is a SSL context because contexts in Python 3.10.0 need to be explicitly for servers if using opportunistic SSL. Fixes [Issue #90](https://github.com/bebleo/smtpdfix/issues/90)
- Adds deprecation warning that `generate_certs` will be removed from the pulbic API as of version 0.4.0.

## Version 0.3.1

Release date: 2021-08-07

- Adds SSL handshake timeout with a default value of 5 seconds to shorten the timeout in cases where clients don't support opportunistic encryption, but the server is configured to require it. **This works only with Python 3.7 and later.**
- Modifies required version of smtpdfix to be between 1.3.1 and 1.4.2 to prevent breaking changes with ssl_handshake_timeout.
- Moves metadata from `setup()` in setup.py to setup.cfg.
- Adds `ready_timeout` to the configutration and and environment variable `SMTPD_READY_TIMEOUT` to allow for the timeout to be customized.
- Increase the default time the server will wait to be ready from one second to five seconds (the `aiosmtpd` default at the time the change was implemented) to reduce situations where the server times out.

## Version 0.3.0

Release date: 2021-03-14

- Removes redundant certificate generation script and config from source.
- Environment variables are now read only when initializing the fixture subsequent changes make no difference.
- Changing any attribute in `SMTPDFIX.config` causes the server to reset itself to the latest config.
- Messages are persisted by default when calling `reset`
- By default SSL certificates and keys are now loaded by default from a single cert.pem file.
- SSL Certificate and Key can be set separately to any filename by setting the environment variables `SMTPD_SSL_CERTIFICATE_FILE` and `SMTPD_SSL_KEY_FILE` or the `ssl_cert_files` to a tuple of `(certfile, keyfile)` in the config. Fixes [Issue #15](https://github.com/bebleo/smtpdfix/issues/15)

## Version 0.2.10

Release date: 2021-03-05

**Includes Potentially Breaking Changes:**

As of version 0.2.10 smtpdfix uses the standard aiosmtpd VRFY handler that will always return "252 Cannot VRFY user, but will accept message and attempt delivery" if an address is provided or "502 Cannot VRFY {address provided}" if not. Version 0.2.9. and earlier of smptdfix would return a 252 coded response if the username provided was verified and in all other cases a 502 error response.

- Updates requirements to aiosmtpd version 1.3.1 or above.
- `SMPTDFix` can now be initialized without providing a hostname and port which defaults to localhost: 8025.
- Better compatibility with AUTH in aiosmtpd by using `AuthResult` as return from AUTH mechanism handlers and the `Authenticator` for processing.
- Uses default aiosmtpd VRFY handling and responses.
- Adds unofficial support for PyPy3 in response to. [Issue #51](https://github.com/bebleo/smtpdfix/issues/51)
- Adds exception handling to prevent cases where unhandled exceptions cause the fixture to hang. Now returns a 421 error and closes the connection. [Issue #51](https://github.com/bebleo/smtpdfix/issues/51)

### Contributions

- [John T. Wodder II (@jwodder)](https://github.com/jwodder) Fix errors and typos in README.md [PR #49](https://github.com/bebleo/smtpdfix/pull/49)

## Version 0.2.9

Release date: 2021-02-11

- Now requires cryptography version 3.4.4 in response to security reports
- Upgrades Aiosmtpd to version 1.3.0 or greater to take advantages of updated `AUTH` handling. Versions of aiosmtpd below 1.3.0 are no longer comaptible

## Version 0.2.8 [YANKED]

Release date: 2021-02-07

- Adds an `SMTPDFix` class for use in `with` blocks.
- The fixture now automatically loads as a plugin with pytest.
- Aiosmtpd version 1.2.4 or greater now required.
- Command responses now standard with aiosmtpd with the exception of AUTH mechanisms.
- Prefers StartTLS to TLS/SSL to avoid a case where if both where specified the SMTP server would report a fault.
- Minor performance enhancements from removing the lazy object proxy and setting key size to 2048 bits instead of 4096.
- Allows for late changes to StartTLS environment variables.

## Version 0.2.7 [YANKED]

Release date: 2021-01-29

This release has been motivated by recent breaking changes to aiosmtpd.

- Certificates are now dynamically generated per session rather than stored in the package.
- Fixes aiosmtpd to version 1.2.2 or below.

## Version 0.2.6 [YANKED]

Release date: 2021-01-17

- Enables use of `mock.patch` and `monkeypatch` to set environment variables on individual tests. [Issue #22](https://github.com/bebleo/smtpdfix/issues/22)
- updates `Config` to fix bug with Boolean values where values aren't set in a .env file. [Issue #24](https://github.com/bebleo/smtpdfix/issues/24)

### Contributions

- [Jeremy Richards (@jeremysprofile)](https://github.com/jeremysprofile) Make getenv default values strings [PR #25](https://github.com/bebleo/smtpdfix/pull/25)

## Version 0.2.5 [YANKED]

Release date: 2020-12-28

- Corrects imports in README.md examples.
- Adds support for python 3.9.
- Corrects line endings on gen_certs.sh to LF and adds a .getattributes file to prevent git changing them back to CRLF.
- Bumps `aiosmtpd`version to 1.2.2
- Adds async test support using pytest-asyncio
- Adds coverage support using pytest-cov
- Allows .env files to override environment variables

## Version 0.2.4 [YANKED]

Release date: 2020-08-02

- Corrects issue with default certs not being copied.

## Version 0.2.3

Release date: 2020-08-02

> Last release as bebleo_smtpd_fixture. Future releases will use smtpdfix.

- Adds deprecation warning to the fixture announcing change of project name to smtpdfix moving forward.

## Version 0.2.2

Release date: 2020-08-01

- Adds a changelog.
- Adds support for `.env` files with `python-dotenv`.
- Enforces encryption on AUTH methods that require it.
- Corrects bug that prevented cancelling authentication with the LOGIN mechanism by sending a * and updates error message to match [RFC4954 - SMTP Service Extension for Authentication](https://www.ietf.org/rfc/rfc4954.txt).
- Corrects bug that caused the fixture hang on windows if certificates were not found in the path specified by the `SMTPD_SSL_CERTS_PATH`.
- Ensures that the session is authenticated when the `SMTPD_ENFORCE_AUTH` environment flag is set to `True` before processing DATA, MAIL, RCPT commands.

## Version 0.2.1

Release date: 2020-07-30

- Implemented CRAM-MD5 authentication
- Enabled implicit SSL
