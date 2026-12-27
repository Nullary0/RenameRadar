# Contributing to RenameRadar

Run the test suite with Python 3.11+ and Git:

```sh
python -m unittest discover -s tests -v
python examples/demo.py
```

Keep rules small and explicit. Use synthetic account names and temporary repositories; never commit personal emails, credentials, private paths or real user reports. A new rule should include a positive case, a nearby false positive and, where possible, a reference to official documentation. Mark ambiguous matches as review, not confirmed failures.

No networking, repo changes, hooks, external runtime commands or dependencies in the scanner. Keep reports limited to paths, line numbers and fixed suggestions. Never automatically rewrite a repository.

Describe behavior changes in CHANGELOG.md and send a focused pull request with test results. Features and releases require maintainer review.

If a user reports a problem, ask for the output of the local `--bug-report` command and a small fictional reproduction. Never request private repository contents, credentials, or full paths. See [Issues](https://github.com/Nullary0/RenameRadar/issues).
