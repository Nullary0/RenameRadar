# RenameRadar

[![Tests (dev)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml/badge.svg?branch=dev)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml) ![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB) [![License: MIT](https://img.shields.io/badge/license-MIT-3b925d)](LICENSE)

> Development preview: v0.4.0 is a development candidate on `dev`. Stable versions are tagged from `main`.

**Changed your GitHub username? Find the links and references that still use your old one.**

Some GitHub links redirect after a rename, while others break immediately or risk pointing to the next owner of your old name. RenameRadar shows you what to check first. It scans selected local Git repositories, but does not edit anything, send data to GitHub or require an API token.

## Quick start

You'll need [Python 3.11+](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads), and a local copy of the project you want to scan.

### 1. Download RenameRadar

Open PowerShell on Windows or Terminal on Linux/macOS, then enter:

```sh
git clone --branch dev https://github.com/Nullary0/RenameRadar.git
cd RenameRadar
```

This downloads the **development version** and enters its folder. For the stable branch, clone without `--branch dev` and follow that version's README. Already downloaded? Just open its folder.

### 2. Scan a project

**Windows PowerShell**

```powershell
py -3 renameradar.py --old example-old-username --new example-new-username --repo "C:\Users\you\Projects\my-app"
```

**Linux / macOS**

```sh
python3 renameradar.py --old example-old-username --new example-new-username --repo "$HOME/projects/my-app"
```

Replace the example values with your own:

- `py -3` / `python3` starts Python; `renameradar.py` runs this tool.
- `--old example-old-username`: your **previous GitHub account username**, without @ or a web address.
- `--new example-new-username`: your **current GitHub account username**. This labels the report; no account changes.
- `--repo "..."`: the **folder on your computer** containing the project you want to check (usually with a hidden .git folder). Use its actual path, not its GitHub address. Quotation marks handle spaces.

The scanner runs directly without installing any packages. It prints findings and suggestions; it never edits files.

**[Read the full beginner's guide →](docs/usage.md)** for setup, all supported commands, optional installation, errors, exit statuses and a glossary.

## Try a sample

Run this fictional example before scanning your own projects. It creates a temporary repository, runs the actual scanner and cleans up afterward.

- Windows: `py -3 examples/demo.py`
- Linux/macOS: `python3 examples/demo.py`

![Terminal report from the included demo](docs/demo.svg)

<details>
<summary>Text output (copyable)</summary>

```text
RenameRadar 0.4.0 | example-old-username -> example-new-username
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
| 0.4.0 | Beginner-friendly first run and complete command reference, local privacy-safe bug-report command. |
| 0.3.0 | Configurable failure threshold; report every finding while choosing which risks fail CI. |
| 0.2.0 | Optional installed CLI, strict coverage checks, current-checkout default, severity counts, terminal colors, and macOS CI. |
| 0.1.0 | Initial offline Git index and remote audit, safe text/JSON reports, rule categories, and synthetic tests. |

See the [full changelog](CHANGELOG.md). Development versions are not automatically stable releases.

## Scope

Reads tracked, allowlisted UTF-8 working-tree files and direct local remote URLs. It does not expose source lines or remote values. It cannot verify redirects, detect every dynamically constructed reference, or inspect remote integrations. Review all reports before sharing, since relative paths and usernames can still be sensitive.

- [Usage, rule references and limits](docs/usage.md)
- [Contributing and running tests](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

### Development workflow

`dev` contains active implementation and tests. `beta` holds tested release candidates. `main` is the stable release branch. Use semantic versions, e.g. `v0.1.0-beta.1` for prereleases and `v0.1.0` for a verified stable version. Open focused pull requests and require CI to pass before promoting a release.

Developed with AI assistance, with maintainer review and testing required for releases. MIT licensed; see LICENSE.
