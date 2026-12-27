# RenameRadar — GitHub Username Rename Checker

[![Tests (main)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml) ![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB) [![License: MIT](https://img.shields.io/badge/license-MIT-3b925d)](LICENSE)

> **Development source 1.2.1 (unreleased)** targets Linux and Windows (Python 3.11 and 3.13 are the release CI matrix). macOS remains experimental and unverified; the [earlier CI run](https://github.com/Nullary0/RenameRadar/actions/runs/52050407603) was cancelled on macOS.

**Free, offline GitHub username rename checker.** Changed your username? Scan your local repositories for stale GitHub links, GitHub Actions references, CODEOWNERS entries and Git remotes before they cause problems.

Some GitHub links redirect after a rename, while others break immediately or risk pointing to the next owner of your old name. RenameRadar shows you what to check first. It scans selected local Git repositories, but does not edit anything, send data to GitHub or require an API token.

## Quick start

### Scan in your browser (no installation)

**[Open RenameRadar in your browser →](https://nullary0.github.io/RenameRadar/)**

1. Try the fictional sample to see how the results work.
2. Enter your previous and current GitHub usernames, then select your project folder.
3. Run the scan, review the prioritized findings and download a JSON report if needed.

The browser edition works with selected files only. It never uploads or edits them and cannot inspect the Git index, configured remotes or history. The CLI below includes Git-index and configured remote checks; neither edition scans Git history. [Browser guide and limits](docs/browser-guide.md).

### Scan with the CLI (full local Git audit)

You'll need [Python 3.11+](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads), and a local copy of the project you want to scan.

#### 1. Download RenameRadar

Open PowerShell on Windows or Terminal on Linux, then enter:

```sh
git clone https://github.com/Nullary0/RenameRadar.git
cd RenameRadar
```

This downloads the latest tested source on `main` and enters its folder. Already downloaded? Open the release folder. For tagged versions, see [Releases](https://github.com/Nullary0/RenameRadar/releases). To try development changes, clone with `--branch dev` and follow that branch's README.

#### 2. Scan a project

**Windows PowerShell**

```powershell
py -3 renameradar.py --old example-old-username --new example-new-username --repo "C:\Users\you\Projects\my-app"
```

**Linux**

```sh
python3 renameradar.py --old example-old-username --new example-new-username --repo "$HOME/projects/my-app"
```

Replace the example values with your own:

- `py -3` / `python3` starts Python; `renameradar.py` runs this tool.
- `--old example-old-username`: your **previous GitHub account username**, without @ or a web address.
- `--new example-new-username`: your **current GitHub account username**. This labels the report; no account changes.
- `--repo "..."`: the **folder on your computer** containing the project you want to check (usually with a hidden .git folder). Use its actual path, not its GitHub address. Quotation marks handle spaces.

These Linux commands may also work on macOS, but macOS support is not verified. The scanner runs directly without installing any packages. To download the whole release archive instead, see the [tagged releases](https://github.com/Nullary0/RenameRadar/releases). It prints findings and suggestions; it never edits files.

**[Read the full beginner's guide →](docs/usage.md)** for setup, all supported commands, optional installation, errors, exit statuses and a glossary.

## What to check after changing your GitHub username

- **Old profile and repository links:** GitHub redirects many repository URLs, but old profile links do not redirect, and repository redirects can stop working if a namespace is reused.
- **GitHub Actions and CODEOWNERS:** check workflow owner references and ownership entries, not just Markdown links.
- **Local Git remotes:** inspect the configured fetch and push URLs, and update them only after verifying the intended destination.

Read [GitHub's username change guidance](https://docs.github.com/en/account-and-profile/concepts/username-changes) for platform behavior. RenameRadar helps find references to review; it does not check whether a proposed username is available, contact GitHub, or repair repositories automatically.

## See it in action

A real v0.4.0 run on a fictional local repository: five stale references found, manually corrected, then zero findings on a second scan. RenameRadar doesn't modify files automatically. The same audit behavior is retained in v1.1.0 and later.

![Actual v0.4.0 terminal output before and after manually correcting stale references](docs/terminal-demo.gif)

## A personal note

This is my first public tool repository. RenameRadar started with a real problem I encountered after changing my GitHub username. I built the initial prototype and improvements in one focused development session, with AI-assisted development and testing. I chose to keep each milestone in the commit history so you can follow the progress rather than only see the finished code. That's why the early updates are so close together.

## Try a sample

Run this fictional example before scanning your own projects. It creates a temporary repository, runs the actual scanner and cleans up afterward.

- Windows: `py -3 examples/demo.py`
- Linux (macOS unverified): `python3 examples/demo.py`

![Terminal report from the included demo](docs/demo.svg)

<details>
<summary>Text output (copyable)</summary>

```text
RenameRadar 1.2.1 | example-old-username -> example-new-username
Repo 1: 3 text files scanned; 5 findings.
  broken: 2 | identity: 1 | redirect: 2 | review: 0
  ".github/workflows/test.yml":5 [broken/workflow] Update the uses: owner; verify the action or workflow and preserve the intended ref.
  "README.md":1 [broken/profile] Update the profile URL; the old profile does not redirect.
  ".github/CODEOWNERS":1 [identity/codeowners] Update the owner entry and confirm the new account has write access.
  "README.md":2 [redirect/repository] Update the repository owner; redirects can be superseded.
  ".git/config":7 [redirect/remote] Review and update this fetch/push URL before the old namespace is reused.
Failure threshold: review or higher
Exit status: 1
```

</details>

The demo's displayed scanner status is 1 because it intentionally includes old references; the demo wrapper exits 0 when the example succeeds.

For example, `".github/workflows/test.yml":5 [broken/workflow]` means check line **5** of `.github/workflows/test.yml`. It references an old account whose GitHub Actions reference won't automatically redirect. Verify the intended new reference before editing the file yourself.

The scan's status is **0** when no findings meet the selected risk threshold (by default, no findings), **1** when they do, and **2** when the scan has an error or strict coverage checks fail. Read coverage warnings; no findings does not guarantee every integration works.

For more commands, including JSON, color settings, multiple projects, finding thresholds and strict checks, see the [complete guide](docs/usage.md). Run `python3 renameradar.py --help` (Windows: `py -3 renameradar.py --help`) for options.

## Found a bug?

- Windows: `py -3 renameradar.py --bug-report`
- Linux/macOS: `python3 renameradar.py --bug-report`

This prints the tool version, Python version, OS family and the [RenameRadar Issues page](https://github.com/Nullary0/RenameRadar/issues). It does not scan files, read credentials, or send a report. Review the output, open an issue yourself, and describe expected versus actual behavior. Do not share private paths, usernames, source contents or tokens.

## Version history

| Version | Changes |
|---|---|
| 1.2.1 (unreleased) | Detects two documented GitHub repository-reference forms missed by earlier scanners. |
| 1.2.0 (development) | Expands browser coverage to nested composite-action manifests under `.github/actions/`, retaining all other hidden-path and privacy exclusions. |
| 1.1.2 (development) | Preserves keyboard focus when more browser findings are revealed. |
| 1.1.1 (development) | Stops abandoned browser scans and prevents overlapping reads. |
| 1.1.0 | Browser-local scanner and report downloads; existing CLI audit behavior retained. |
| 1.0.0 | Linux and Windows release baseline; CLI/JSON schema 2 retained; macOS experimental and pending verification. |
| 0.4.0 | Beginner-friendly first run and complete command reference, local privacy-safe bug-report command. |
| 0.3.0 | Configurable failure threshold; report every finding while choosing which risks fail CI. |
| 0.2.0 | Optional installed CLI, strict coverage checks, current-checkout default, severity counts, terminal colors, and experimental macOS CI setup. |
| 0.1.0 | Initial offline Git index and remote audit, safe text/JSON reports, rule categories, and synthetic tests. |

See the [full changelog](CHANGELOG.md). Development versions are not automatically stable releases.

## Scope

The browser edition processes selected files, with no server upload and no Git metadata access. The CLI reads tracked, allowlisted UTF-8 working-tree files and direct local remote URLs. It does not expose source lines or remote values. It cannot verify redirects, detect every dynamically constructed reference, or inspect remote integrations. Review all reports before sharing, since relative paths and usernames can still be sensitive.

- [Browser guide](docs/browser-guide.md)
- [Usage, rule references and limits](docs/usage.md)
- [Contributing and running tests](CONTRIBUTING.md)
- [Roadmap](ROADMAP.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

### Development workflow

`dev` contains active implementation and tests. `beta` holds release candidates. `main` is the stable release branch. Use semantic versions, e.g. `v0.1.0-beta.1` for prereleases and `v0.1.0` for a verified stable version. Open focused pull requests and require supported-platform CI to pass before promoting a release. Experimental macOS testing uses a separate manual workflow; closing [historical issue #1](https://github.com/Nullary0/RenameRadar/issues/1) did not establish a passing macOS run.

Developed with AI assistance. MIT licensed; see LICENSE.
