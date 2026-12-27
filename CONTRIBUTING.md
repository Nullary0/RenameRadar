# Contributing to RenameRadar

Thanks for considering a contribution. Small, focused fixes, documentation improvements and well-described bug reports are welcome. Read the [code of conduct](CODE_OF_CONDUCT.md) first.

## 1. Find something to improve

Check [open issues](https://github.com/Nullary0/RenameRadar/issues) and the [roadmap](ROADMAP.md). For bigger changes, discuss the idea in an issue before writing code. For regular bugs, use the diagnostic command and a fictional reproduction described in the development branch's README. Do not upload real repository contents, private paths, usernames, or credentials. Report vulnerabilities through [SECURITY.md](SECURITY.md), not public issues.

## 2. Get the code

Fork the repository. Open a terminal, clone your fork, then create a change branch from upstream `dev`. Replace YOUR-USERNAME with your GitHub username:

```sh
git clone https://github.com/YOUR-USERNAME/RenameRadar.git
cd RenameRadar
git remote add upstream https://github.com/Nullary0/RenameRadar.git
git fetch upstream dev
git switch -c my-change upstream/dev
```

You need Python 3.11+ and Git. No runtime third-party packages are required. Follow the [development quick start](https://github.com/Nullary0/RenameRadar/tree/dev#quick-start) to try the scanner, or run the tests below.

## 3. Make and test the change

Keep it small and readable. Prefer existing standard-library patterns. Add targeted tests for behavior changes, and use fictional account names and temporary repositories. Preserve the tool's offline, read-only design; no network calls, credential handling, repository modification, or automatic fixes. If output or options change, update the usage guide and changelog.

Linux/macOS:

```sh
python3 -m unittest discover -s tests -v
python3 examples/demo.py
```

Windows PowerShell:

```powershell
py -3 -m unittest discover -s tests -v
py -3 examples/demo.py
```

## 4. Submit a pull request

Commit your changes and push your branch to your fork. Open a pull request against `dev` and describe what changed, why it is useful and how you tested it. Link a relevant issue if one exists. Mention limitations and any tests you could not run. Do not include private data in logs, screenshots or attachments.

`dev` is active development, `beta` contains release candidates, and `main` is the stable-release branch. Maintainers handle promotion and version tags after review and testing.
