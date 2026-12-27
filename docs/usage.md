# Usage and scope

**Changed your GitHub username? Find the links that redirect, the workflows that won't, and the places to look first.**

RenameRadar is a local, read-only command-line auditor. It inspects selected Git checkouts for references to an old GitHub owner. It does not look up users, call GitHub, follow URLs, edit files, request a token or test whether a redirect works. No AI service is needed to run it.

### Try it

Python 3.11+; no install required. Git is only needed to create test fixtures. An optional installed command is available via `python -m pip install .` (build tooling may be fetched, but there are no runtime dependencies). Run `renameradar --help` afterward.

```sh
python renameradar.py --old before-labs --new after-labs --repo .
python renameradar.py --old before-labs --new after-labs --repo ../shop --repo ../docs --format json
```

On Windows use `py -3` if `python` is unavailable. Point `--repo` at a checkout root, not its URL. If omitted, only the current directory is inspected as a checkout root; no recursive repository discovery or parent-directory searching is performed. `--new` labels the report, not a verified destination.

For a workflow containing `- uses: before-labs/build@v2`, a finding looks like this:

```text
".github/workflows/test.yml":7 [broken/workflow] Update the uses: owner; verify the action or workflow and preserve the intended ref.
```

### How to use the findings

| Risk | Where | What to do |
|---|---|---|
| Broken | Action and reusable-workflow uses:, old profile/gist URLs | Change the owner. GitHub does not redirect these references. |
| Identity | Markdown/text mentions, active CODEOWNERS entries | Verify the intended account. A mention can refer to someone else later; a stale CODEOWNERS entry does not automatically transfer. |
| Redirect | Repository links, Git/SSH references, direct fetch/push remotes | Use the canonical owner. Old repository paths usually redirect, but a new repository at the prior address can override the redirect. Some namespaces are permanently retired. |
| Review | GitHub API (including user routes), raw and archive links, Pages hostnames, package URLs and shortcuts, noreply addresses, explicit owner/repo literals | Check dependent code and package consumers. A working redirect does not update a string comparison or prove that a dependency still resolves. Review account email attribution: numeric-ID noreply addresses and legacy addresses differ, and signature verification may be affected. Never assume a history rewrite is necessary. |

Heuristics are case-insensitive, match complete owner segments, and emit at most one finding per category per line. A finding is a place to review, not proof of a broken service. An old username that now points to another account is especially important to check.

### Output & exit status

Text and schema-versioned JSON identify the repository by its **argument number**, with a relative path, one-based line, category, risk and safe suggestion. Remote findings use the line in .git/config. No source lines, remote names, URL values or absolute checkout paths appear in the report. Relative paths and the two account names can still be sensitive; review reports before sharing them.

- **0:** No findings in the supported, scanned scope meet the failure threshold; lower-risk findings may still be reported.
- **1:** One or more findings meet the threshold.
- **2:** Invalid invocation or fatal scan error (e.g. unsupported index or overall scan limit). In strict mode (`--strict`), this also includes potentially relevant input that could not be inspected. This takes precedence over findings. JSON reports may contain partial findings.
- The failure threshold is set by `--fail-on broken|identity|redirect|review`, in descending risk order. It includes the specified level and all levels above it. Default `review` preserves the earlier behavior (fail on every finding). Thresholds affect exit status only, not which findings are printed or returned. Use, for example, `--strict --fail-on broken` to fail on broken references or incomplete coverage.
- Strict mode does not treat intentional scope exclusions (excluded filename/type/vendor directories, tracked symlinks/submodules, binary files) as failures. Oversized files, inaccessible files, index conflicts, unsupported encodings, overly long lines and unresolved config constructs contribute to incomplete coverage. Strict mode is conservative, not a proof of comprehensive coverage.
- Use `--color auto|always|never` to control terminal colors. Auto respects `NO_COLOR`, terminal capability and redirected stdout; JSON never emits ANSI. Text lists findings by risk priority (broken, identity, redirect, review), with counts per repository and final exit status. JSON retains deterministic original order. Schema version 2 retains the earlier fields and adds top-level `strict` and `exit_status` (0.2.0), plus additive `fail_on` (0.3.0), plus per-repository `coverage_incomplete` (boolean) and `uncertain_skips` (a subset of `skipped`).
- Always check skipped counts. Exit 0 is not a promise that every file or service was inspected. Each count is a reason for reduced coverage, not a finding; excluded files, oversized files and unsupported constructs may contain additional references.

### Scope & privacy

The auditor parses the local Git index to select tracked ordinary files, then checks the **current working copy**, including unstaged edits. It never runs project code, Git hooks, credential helpers, external Git commands or filters. It reads the local Git config only to identify direct remote URLs; include/includeIf sections, URL rewrite sections and multiline config are not evaluated and are counted in skipped diagnostics. Global and system config and variable expansions are not considered. It writes no reports unless you redirect output. Use a trusted, stationary local checkout rather than one another process is altering during the scan.

Supports standard (non-bare) checkouts with checked Git index versions 2–4 (SHA-1/SHA-256); no linked worktrees, split/sparse indexes, submodules, LFS payload resolution or commit-history inspection. Never traverses tracked symlinks/junctions; skips hard-linked files. Follows an extension/name allowlist for UTF-8 source/docs and excludes common credential files. Untracked files, common vendor and generated build directories, and .env files are out of scope. Tracked, innocuously named source files may contain secrets: matching happens in process, but lines/values are not output. On Windows do not run against a concurrently changing untrusted checkout.

Per checkout: max 10,000 index entries, 16 MiB index, 1 MiB per file, 64 MiB total file input, 8,192 characters per line, 10,000 findings; max 20 checkouts. Multiline YAML, computed URLs, SSH aliases, Enterprise hostnames, UTF-16, implicit registry scopes, arbitrary emails and external service settings are not inferred. API and raw-file URLs are review candidates, not promises about redirect behavior. Check integrations outside the repo separately. RenameRadar does not rewrite commit history or repair signatures.

### Development

```sh
python -m unittest discover -s tests -v
```

Tests use fictional names and temporary repositories. Linux/Windows/macOS CI is configured. This prototype was developed with AI assistance; release maintainers should review the code, rules and license before publishing. See the repository LICENSE.

**Versioning:** 0.3.0 development milestone; release status and Git tags are determined by the maintainer.

**Rule references:** [Username changes](https://docs.github.com/en/account-and-profile/concepts/username-changes) · [Username reference](https://docs.github.com/en/account-and-profile/reference/username-reference) · [Actions and reusable workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/find-and-customize-actions) · [Git index format](https://git-scm.com/docs/gitformat-index).

The Pages hostname check is a manual review heuristic, and npm scope names or quoted owner/repo paths may be unrelated to GitHub. Verify every destination with the relevant platform. These are deliberately conservative checks, not complete YAML or package-manager parsers.
