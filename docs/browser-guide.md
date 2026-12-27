# RenameRadar · Browser edition (v1.2 development)

Find references to an old GitHub username in a working folder without installing the CLI. This is a no-install companion to the stable CLI, with a deliberately smaller scope.

## Try it in under a minute

1. Open the [browser edition](https://nullary0.github.io/RenameRadar/). For offline use, open the [repository on `main`](https://github.com/Nullary0/RenameRadar/tree/main), choose **Code → Download ZIP**, and extract it. Open `docs/index.html` and keep the four app files under `docs/` together. The older v1.0.0 tagged release does not include the browser scanner.
2. Choose **Try fictional sample**. The four results show a broken action reference, a documentation mention, a repository link and a raw-content link that needs review.
3. For real work, replace the example names with the **previous username** and the **new username**, without the @ sign. Select your repository's root with **Choose folder** and **Run local scan**. If your browser has no folder picker, select individual files instead. Results show the relative file location and line number.
4. Start with **Broken**, then **Identity**. These are potential problems, not confirmed failures. Open the file in your editor and verify the suggestion before changing anything. **Download JSON** saves the entire report, not only the active filter.

**Privacy:** No upload, sign-in, persistent browser storage, analytics or network calls. Scanning is read-only. Report files contain relative paths, GitHub handles, rule names, line numbers and generic advice, not matched source lines. Paths themselves might be private: review before sharing.

## Scope and limits

Browser rules cover action references in workflow/action YAML, CODEOWNERS handles, documentation mentions and explicit GitHub repository, profile, Gist, raw, API and Pages URLs. The four risk groups are priority hints: broken links/references, changed ownership, likely redirect and manual review. The browser does not replace the CLI: it has no access to the Git index, configured remotes, history or unselected files. It does not check live URLs, branch ownership, package references or dynamic expressions. Pass a root folder for path-aware rules; a browser cannot expose parent folders for individually selected files. Development v1.2.1 also recognizes the documented [SSH-over-port-443 clone URL](https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port) in files and [redirect.github.com repository references](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/autolinked-references-and-urls).

Recognized text extensions only. Since development v1.2.0, hidden entries are excluded except immediate `.github/workflows/*.yml` and `.github/workflows/*.yaml`, `.github/CODEOWNERS`, and `.github/actions/<name>/action.yml` or `action.yaml` (deeper action directories are supported). No other hidden path component is allowed. Other `.github` files, backup manifests, known secret names, binary/non-UTF-8 files and common build/vendor directories are still skipped. The published browser edition on `main` may lag this development version. These rules cannot identify every file containing private data. No need to include credentials. Per-scan limits: 1 MiB per file, 64 MiB total, 10,000 selected entries, 32,768 characters per line and 2,000 findings. Skips and truncation are shown. Changing the selected files or usernames stops the previous scan after any in-flight file read; start again when the scan controls become available. A result of zero findings does not prove a rename is complete.

## Development

No runtime dependencies; static hosting requires only the four app files under `docs/`. `node --test web-tests/scanner.test.cjs` runs the fixture suite. Optional development-only UI test: install Python Playwright and its Chromium runtime, then run `python web-tests/smoke.py`. Set `CHROMIUM_BIN` to an installed Chromium executable if needed. The smoke test only opens a local loopback server and synthetic fixtures. It also checks direct offline opening and checks desktop and mobile viewport layouts. Set `RR_SCREENSHOTS_DIR` to an existing directory to also save desktop/mobile screenshots. Chromium was verified; Firefox, Safari and native mobile devices were not tested.
