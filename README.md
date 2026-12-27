# RenameRadar

**Find stale GitHub username references before redirects stop working.**

RenameRadar is a small, offline command-line tool that finds references to an old GitHub username in local repositories. It reports what to review and never edits your repositories.

## Quick start

The working v0.4.0 development implementation and step-by-step instructions are on [`dev`](https://github.com/Nullary0/RenameRadar/tree/dev#quick-start). Linux and Windows tests have passed; macOS testing is pending. `main` is reserved for stable releases after review and testing.

[**Try RenameRadar →**](https://github.com/Nullary0/RenameRadar/tree/dev#quick-start)

## See it in action

A real v0.4.0 run on a fictional local repository: five stale references found, manually corrected, then zero findings on a second scan. RenameRadar doesn't modify files automatically.

![Actual terminal output before and after manually correcting stale references](docs/terminal-demo.gif)

See the [development quick start](https://github.com/Nullary0/RenameRadar/tree/dev#quick-start) to reproduce an offline example.

## A personal note

This is my first public tool repository. RenameRadar started with a real problem I encountered after changing my GitHub username. I built the initial prototype and improvements in one focused development session, with AI-assisted development and testing. I chose to keep each milestone in the commit history so you can follow the progress rather than only see the finished code. That's why the early updates are so close together.

## Project links

- [Development branch and quick start](https://github.com/Nullary0/RenameRadar/tree/dev)
- [Roadmap](ROADMAP.md)
- [Contributing](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)
- [Issues](https://github.com/Nullary0/RenameRadar/issues)
- [License](LICENSE)
