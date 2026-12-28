# Changelog

## Unreleased

- Improves CLI coverage diagnostics for unsupported checkout layouts. A folder without a `.git` directory now reports `missing-git-directory`; text reports provide fixed next-step guidance for common metadata, index and scan-limit errors. Exit codes, JSON schema 2 and privacy boundaries are unchanged.

## 1.2.1 (unreleased)

- Fixes false negatives for the documented GitHub SSH-over-HTTPS-port clone URL (`ssh://git@ssh.github.com:443/OWNER/REPO.git`) and `redirect.github.com` repository reference URLs. Both browser and CLI use existing repository/remote risk categories with no report-format or privacy changes.

## 1.2.0 (development)

- Adds browser scan coverage for nested GitHub composite-action manifests at `.github/actions/<name>/action.yml` and `action.yaml`, including deeper non-hidden directories. Other hidden files, secret names, ignored directories and existing scan limits stay excluded. CLI behavior and both report formats are unchanged. See [issue #5](https://github.com/Nullary0/RenameRadar/issues/5).

## 1.1.2 (development)

- Keeps keyboard focus on the first newly revealed browser finding when choosing Show more findings. CLI behavior and both report formats are unchanged.

## 1.1.1 (development)

- Stops abandoned browser scans when the selection or usernames change, and prevents overlapping file reads. The browser report format and CLI scan behavior are unchanged.
- Corrects installation instructions to use the main branch or actual published releases instead of an uncreated tag.

## 1.1.0

- Adds a browser-local, dependency-free scanner with folder/file selection, a fictional sample, four risk groups and JSON report downloads. Selected files are not uploaded or edited.
- Browser scan covers a subset of CLI rules; Git index, remotes, history and live checks are outside its scope. The browser report format is separate from the CLI JSON schema.
- Adds Node engine tests and Chromium user-interface checks; the CLI scanner, options, exit statuses and schema 2 are unchanged. Linux and Windows remain the CLI release targets; macOS CLI testing is experimental.

## 1.0.0

- Stable baseline targeting Linux and Windows. Release checks cover Python 3.11 and 3.13; macOS is experimental, unverified and tracked in [issue #1](https://github.com/Nullary0/RenameRadar/issues/1).
- Preserves the v0.4.0 scanner, CLI options, exit statuses and JSON schema 2 contract; no scanning logic or runtime dependencies changed.
- Separates optional macOS workflow from the supported-platform release gate; includes the community documentation and updated release quick start.

## 0.4.0

- New local `--bug-report` command, with safe version, Python, OS-family metadata and a fixed project issue link; no scan, network, secrets or automatic submission.
- Step-by-step instructions for Windows PowerShell, Linux and macOS, with a self-explanatory fictional example and complete option reference.
- Added beginner glossary, troubleshooting, optional virtual environment installation guidance and refreshed demo.

## 0.3.0

- Configurable failure threshold (`--fail-on broken|identity|redirect|review`); all findings remain visible and default behavior is unchanged.
- Text reports show the chosen threshold and exit status; schema 2 JSON adds the `fail_on` field.
- Strict coverage errors and invalid invocations continue to take precedence over threshold matches.

## 0.2.0

- Default to the current checkout when no repository path is supplied.
- Strict coverage mode for CI; distinguish intentional exclusions from potentially relevant skipped input.
- Risk-prioritized text output with severity counts and exit status; JSON schema 2 exposes coverage and exit status explicitly.
- Color-coded terminal output with plain/auto/always modes, and macOS CI coverage.
- Optional installable CLI with no runtime dependencies; retain direct script invocation.
- Do not echo malformed command-line arguments in parser errors.

## 0.1.0

Initial development milestone.

- Offline CLI to scan explicitly selected standard Git checkouts.
- Separate broken-reference, identity, redirect and review findings.
- Git index v2–v4 parsing, SHA-1 and SHA-256 support, bounded tracked-file reading, direct local remote inspection.
- Text and deterministic JSON output; three exit statuses; no network or repository modifications.
- Synthetic example, tests, privacy and limitations documentation, Linux and Windows CI configuration.

Release status and tags are determined by the maintainer.
