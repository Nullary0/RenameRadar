# Usage and scope

**Changed your GitHub username? Find the links that redirect, the workflows that won't, and the places to look first.**

RenameRadar is a local, read-only command-line auditor. It inspects selected Git checkouts for references to an old GitHub owner. It does not look up users, call GitHub, follow URLs, edit files, request a token or test whether a redirect works. No AI service is needed to run it.

For a no-install, selected-file scan, use the [browser edition](https://nullary0.github.io/RenameRadar/) and its [guide](browser-guide.md). The following instructions cover the CLI.

## Before you begin

Development source 1.2.1 (unreleased) targets Linux and Windows; the release CI matrix covers Python 3.11 and 3.13. macOS remains experimental and unverified; both macOS jobs in the [earlier run](https://github.com/Nullary0/RenameRadar/actions/runs/52050407603) were cancelled. macOS command examples are for volunteer testing, not verified support.

First follow the [README quick start](../README.md) to download RenameRadar and run the synthetic demo. 

**Windows PowerShell:** open PowerShell from the Start menu; enter the commands below separately. If `py -3` is unavailable and `python --version` shows Python 3.11+, use `python` instead.

```powershell
py -3 --version
git --version
git clone https://github.com/Nullary0/RenameRadar.git
cd RenameRadar
py -3 examples/demo.py
```

**Linux/macOS:** open Terminal and run:

```sh
python3 --version
git --version
git clone https://github.com/Nullary0/RenameRadar.git
cd RenameRadar
python3 examples/demo.py
```

These commands download the latest source on `main`. For a published, tagged release, use the [Releases page](https://github.com/Nullary0/RenameRadar/releases). To try the latest development changes use `git clone --branch dev https://github.com/Nullary0/RenameRadar.git` instead and follow that branch's README. If already downloaded, skip cloning and use `cd` to enter your existing RenameRadar folder. Both demo commands create a fictional temporary Git repository and clean it up. The example report displays exit status 1 because it intentionally finds old references, but the successful demo wrapper itself exits 0.

Then run the scan command matching your OS from the README. Replace the three example values with your real previous GitHub username, current username, and local project folder. Use the actual path to a directory with a hidden .git folder, not a GitHub URL. You do not need to install RenameRadar to scan. Requirements: Python 3.11+, Git for downloading or generating the demo, and at least one standard local Git checkout to audit.

### Command reference

Run commands from the RenameRadar folder. On Windows PowerShell use `py -3 renameradar.py`; on Linux/macOS use `python3 renameradar.py`. The table lists every supported flag (a flag is a named option starting with `--`).

| Flag | Required? | Example and meaning |
|---|---|---|
| `--old USERNAME` | For scanning | `--old example-old-username`: previous GitHub account username to search for. Use letters, digits or interior hyphens, 1–39 characters, no @ or URL. |
| `--new USERNAME` | For scanning | `--new example-new-username`: different, current GitHub username. It labels the report, not a verified destination; no account changes. |
| `--repo PATH` | No | `--repo "../my-project"`: path to a local, existing Git checkout root. Repeat for up to 20 selected checkouts. Omit to inspect only the current directory (no parent searching or recursively discovering repos). |
| `--format text\|json` | No | Default text for reading; JSON for machine processing or scripting. |
| `--color auto\|always\|never` | No | Default auto detects ANSI-capable terminals; always forces ANSI in scan text; never disables it. JSON and bug-report output stay plain. Auto honors NO_COLOR and avoids unsupported legacy Windows consoles. |
| `--strict` | No | Treat potentially relevant skipped input as an error (exit 2). See scope below. |
| `--fail-on broken\|identity\|redirect\|review` | No | Default review returns exit 1 for every finding. Choose a higher threshold to fail only on that risk or above; all findings stay visible. |
| `--bug-report` | No | Generate local diagnostic metadata without scan flags, no repository inspection or upload. Accepts text or JSON. |
| `--version` | No | Show RenameRadar version; no scan flags needed. |
| `--help` | No | Show CLI usage; no scan flags needed. |

### Optional installation

Installation is optional; the direct script commands in the README require no packages or virtual environment. If you prefer a shorter executable command, use a virtual environment in the RenameRadar directory. The installation can fetch Python **build tooling**; the installed scanner has no runtime dependencies.

Windows PowerShell (no activation or execution-policy change required):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\renameradar.exe --version
.\.venv\Scripts\renameradar.exe --old example-old-username --new example-new-username --repo "C:\path\to\your-project"
```

Linux / macOS:

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install .
./.venv/bin/renameradar --version
./.venv/bin/renameradar --old example-old-username --new example-new-username --repo "/path/to/your-project"
```

The version and scan examples only read project data; package installation writes to the selected virtual environment. If the virtual environment is activated or installed scripts are otherwise on your PATH, simply run `renameradar` instead of its full path.

### Copyable examples

From the downloaded RenameRadar directory (replace the fictional values with your own):

```sh
python3 renameradar.py --old example-old-username --new example-new-username --repo "../my-project" --repo "../other-project"
python3 renameradar.py --old example-old-username --new example-new-username --repo "../my-project" --strict --fail-on broken
python3 renameradar.py --old example-old-username --new example-new-username --repo "../my-project" --format json > audit.json
python3 renameradar.py --bug-report --format json
```

In PowerShell replace `python3` with `py -3`. Redirecting output with `> audit.json` creates or replaces that local file; review it before sharing because it contains usernames and relative file paths.

### Troubleshooting

| Symptom | What to do |
|---|---|
| Python command not found | Install Python 3.11+ from python.org, reopen the terminal and run `py -3 --version` on Windows or `python3 --version` on Linux/macOS. |
| Git command not found while cloning or running demo | Install Git and reopen the terminal. Run `git --version`. The scanner itself does not launch Git. |
| Can't open file renameradar.py | Enter the downloaded RenameRadar folder using `cd RenameRadar` (or its full local path). Run `py -3 renameradar.py --version` on Windows or `python3 renameradar.py --version` on Linux/macOS to check. |
| Invalid arguments | Run `--help`. A scan needs both different usernames; give the names alone, no @ or URL. Quote repository paths containing spaces. |
| `missing-git-directory` | Select the top-level project folder that contains the hidden `.git` directory, rather than a subfolder, download archive, bare repository or GitHub address. You may need to clone the repository first. |
| `requires-standard-checkout` | Select a standard local clone. Linked worktrees and other layouts with a `.git` pointer or link are outside scope; RenameRadar does not follow the pointer. |
| `missing-index` | The Git index is missing. Empty repositories without an index are outside scope. Select a clone with tracked files instead. |
| `unsupported-index-extension` / `unsupported-index-or-limit` | A split or sparse index, an unsupported index version or an index beyond scan limits cannot be audited completely. Use a standard supported clone; there is no need to change your existing checkout. |
| I see findings but my shell says exit 1 | This is expected: the scanner found references at or above the threshold. It has not broken. Read the finding and its suggested action. |
| I see coverage warnings or exit 2 | Some input could not be inspected. Review the specific skipped/error reason. Do not interpret that report as complete. See limitations below. |
| I still have a problem | Run `--bug-report` to gather safe metadata; review and copy it into a [GitHub issue](https://github.com/Nullary0/RenameRadar/issues). Include a small fictional example or reproduction if you can. Do not share private paths, usernames, tokens, or source. |

### Small glossary

- **GitHub username:** the account identifier shown at github.com/your-username. This is not a repository name.
- **Repository (repo):** a project tracked with Git. Its GitHub address typically uses both an owner/username and repository name.
- **Local checkout:** the copy of the repository on your computer, usually containing the hidden `.git` directory.
- **Path:** the folder or file's location on your device. Quote paths that contain spaces.
- **Flag (option):** a command-line setting such as `--repo` that changes how the tool runs.
- **Exit status:** a number returned by a command upon finishing, used by shells and automation to decide whether it succeeded or needs attention. In PowerShell, check `$LASTEXITCODE` immediately after the command. In Linux/macOS, use `echo $?` immediately afterward.
- **CI:** an automated check that runs your tests or tools on code changes. A failure threshold lets you choose when the check should fail.

For a workflow containing `- uses: example-old-username/build@v2`, a finding could look like this:

```text
".github/workflows/test.yml":7 [broken/workflow] Update the uses: owner; verify the action or workflow and preserve the intended ref.
```

Open the file named before the colon and examine line 7. Brackets tell you its risk and category. Verify the intended new account/reference before making changes yourself.

### How to use the findings

| Risk | Where | What to do |
|---|---|---|
| Broken | Action and reusable-workflow uses:, old profile/gist URLs | Change the owner. GitHub does not redirect these references. |
| Identity | Markdown/text mentions, active CODEOWNERS entries | Verify the intended account. A mention can refer to someone else later; a stale CODEOWNERS entry does not automatically transfer. |
| Redirect | Repository links, Git/SSH references, direct fetch/push remotes | Use the canonical owner. Old repository paths usually redirect, but a new repository at the prior address can override the redirect. Some namespaces are permanently retired. |
| Review | GitHub API (including user routes), raw and archive links, Pages hostnames, package URLs and shortcuts, noreply addresses, explicit owner/repo literals | Check dependent code and package consumers. A working redirect does not update a string comparison or prove that a dependency still resolves. Review account email attribution: numeric-ID noreply addresses and legacy addresses differ, and signature verification may be affected. Never assume a history rewrite is necessary. |

Heuristics are case-insensitive, match complete owner segments, and emit at most one finding per category per line. Repository references include the documented [SSH-over-port-443 clone URL](https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port) and [redirect.github.com links](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/autolinked-references-and-urls) in development v1.2.1; direct SSH fetch/push URLs are also recognized in local configuration. A finding is a place to review, not proof of a broken service. An old username that now points to another account is especially important to check.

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

Tests use fictional names and temporary repositories. Linux and Windows CI is the release gate; experimental macOS checks use a separate manually triggered workflow. A cancelled runner is not a pass. This tool was developed with AI assistance. See the repository LICENSE.

**Versioning:** Development source 1.2.1 (unreleased); audit JSON schema 2 and its existing exit codes are unchanged.

**Rule references:** [Username changes](https://docs.github.com/en/account-and-profile/concepts/username-changes) · [Username reference](https://docs.github.com/en/account-and-profile/reference/username-reference) · [Actions and reusable workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/find-and-customize-actions) · [Git index format](https://git-scm.com/docs/gitformat-index).

The Pages hostname check is a manual review heuristic, and npm scope names or quoted owner/repo paths may be unrelated to GitHub. Verify every destination with the relevant platform. These are deliberately conservative checks, not complete YAML or package-manager parsers.
