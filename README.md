# RenameRadar

[![Tests (dev)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml/badge.svg?branch=dev)](https://github.com/Nullary0/RenameRadar/actions/workflows/test.yml) ![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB) [![License: MIT](https://img.shields.io/badge/license-MIT-3b925d)](LICENSE)

> Development preview: v0.3.0 is a development candidate on `dev`. Stable releases will be tagged from `main`.

**Find stale GitHub username references in your local repositories. Before redirects fail.**

After a username change, some links redirect but others break immediately or risk pointing to the next owner of your old name. RenameRadar prioritizes the references you need to review.

No token. No network. No GitHub API calls. No edits. Python standard library only.

## Quick start

Requirements: Python 3.11+ and a local Git checkout. Download or clone this project and run:

```sh
python renameradar.py --old before-labs --new after-labs --repo /path/to/checkout
```

On Windows, use `py -3` if needed. Omit `--repo` to scan the current checkout root.

Optional install from the project directory (no runtime dependencies):

```sh
python -m pip install .
renameradar --old before-labs --new after-labs --repo /path/to/checkout
```

**Try a real, temporary sample repository** (Git required to generate the sample):

```sh
python examples/demo.py
```

![Actual terminal report from the included demo](docs/demo.svg)

<details>
<summary>Text output (copyable)</summary>

```text
RenameRadar 0.3.0 | before-labs -> after-labs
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

## Scan several repositories or use JSON

```sh
python renameradar.py --old before-labs --new after-labs --repo ../shop --repo ../docs --format json
```

| Category | Examples |
|---|---|
| Broken | Action and reusable-workflow references, profile and gist URLs |
| Identity | CODEOWNERS and old mentions |
| Redirect | Repository links, Git/SSH references, fetch and push remotes |
| Review | API, download, Pages, package, noreply and exact repository literals |

## Choose what fails your audit

```sh
renameradar --old before-labs --new after-labs --fail-on broken --strict --format json
```

Choose `--fail-on broken|identity|redirect|review`. Only findings at the selected risk level or higher return 1, but all findings are still reported. The default `review` fails on every finding. Use `broken` when you only want non-redirecting workflow, profile and gist references to fail the check.

Use `--color always` for ANSI output or `--color never` for plain text. Auto mode detects a terminal, honors `NO_COLOR`, and falls back to plain text on legacy Windows. JSON stays plain. CI covers Linux, Windows and macOS.

Exit status: **0** no findings at or above the selected threshold; **1** at least one finding at or above it; **2** invalid invocation or fatal scan error. With `--strict`, uncertain skipped input also returns 2, even if findings exist. Intentional exclusions and binary files are not treated as errors. Review coverage diagnostics and skip counts in either mode.


## Version history

| Version | Changes |
|---|---|
| 0.3.0 | Configurable failure threshold; report every finding while choosing which risks fail CI. |
| 0.2.0 | Optional installed CLI, strict coverage checks, current-checkout default, severity counts, terminal colors, and macOS CI. |
| 0.1.0 | Initial offline Git index and remote audit, safe text/JSON reports, rule categories, and synthetic tests. |

See the [full changelog](CHANGELOG.md). Development versions are not automatically stable releases.

## Scope

Reads tracked, allowlisted UTF-8 working-tree files and direct local remote URLs. It does not expose source lines or remote values. It cannot verify redirects, detect every dynamically constructed reference, or inspect remote integrations. Review the report before sharing, since relative paths and usernames can still be sensitive.

- [Usage, rule references and limits](docs/usage.md)
- [Contributing and running tests](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

### Development workflow

`dev` contains active implementation and tests. `beta` holds tested release candidates. `main` is the stable release branch. Use semantic versions, e.g. `v0.1.0-beta.1` for prereleases and `v0.1.0` for a verified stable version. Open focused pull requests and require CI to pass before promoting a release.

Developed with AI assistance, with maintainer review and testing required for releases. MIT licensed; see LICENSE.
