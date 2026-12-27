# Roadmap

RenameRadar is a small, offline tool for finding old GitHub username references. Reliability comes before new features.

## Done

- v0.1.0: offline audit, risk categories, text and JSON reports, and tests.
- v0.2.0: optional installed command, strict coverage checks, terminal colors, and cross-platform CI setup.
- v0.3.0: configurable failure thresholds without hiding findings.
- v0.4.0: beginner-friendly instructions, complete command reference, and a privacy-safe bug-report command.
- Project security policy, private reporting, and issue forms.
- [v1.0.0](https://github.com/Nullary0/RenameRadar/releases/tag/v1.0.0): first stable release for Linux and Windows; all supported-platform CI checks passed.

- v1.1.0: no-install browser-local scanning for selected files, privacy-minimized JSON reports and a dedicated browser test workflow.

The 0.x releases are historical development milestones.

## In progress

- v1.2.0 (unreleased): allow nested composite-action manifests under `.github/actions/` while preserving privacy exclusions ([issue #5](https://github.com/Nullary0/RenameRadar/issues/5)).
- v1.1.2 (development): retain keyboard focus on newly revealed browser findings.
- v1.1.1 (development): stop abandoned browser scans and prevent overlapping reads.

- Collect feedback on browser rules and folder-selection support.
- macOS remains experimental and unverified. Follow [issue #1](https://github.com/Nullary0/RenameRadar/issues/1) for volunteer testing and a separate manual CI workflow.

## Next

- Refine detection rules using reproducible reports of missed references and false positives.
- Improve coverage diagnostics when users encounter unsupported checkout layouts.
- Keep packaging, documentation and tests in sync with released behavior.

Priorities may change with feedback. No release dates or future features are guaranteed. Share suggestions through [Issues](https://github.com/Nullary0/RenameRadar/issues).
