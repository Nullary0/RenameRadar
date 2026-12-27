# Roadmap

RenameRadar is a small, offline tool for finding old GitHub username references. Reliability comes before new features.

## Done

- v0.1.0: offline audit, risk categories, text and JSON reports, and tests.
- v0.2.0: optional installed command, strict coverage checks, terminal colors, and cross-platform CI setup.
- v0.3.0: configurable failure thresholds without hiding findings.
- v0.4.0: beginner-friendly instructions, complete command reference, and a privacy-safe bug-report command.
- Project security policy, private reporting, and issue forms.

These are development milestones, not stable release claims.

## In progress

- Complete the cross-platform test matrix. Linux and Windows have passed; macOS is pending.
- Verify a release candidate on `beta` before promoting a tested version to `main`.

## Next

- Refine detection rules using reproducible reports of missed references and false positives.
- Improve coverage diagnostics when users encounter unsupported checkout layouts.
- Keep packaging, documentation and tests in sync with released behavior.

Priorities may change with feedback. No release dates or future features are guaranteed. Share suggestions through [Issues](https://github.com/Nullary0/RenameRadar/issues).
