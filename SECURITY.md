# Security Policy

## Scope

This repository is documentation, but some of it runs on other people's machines and pipelines:

- **commands** that people copy into their terminal;
- **templates** (`templates/default.gitignore`, `templates/default.gitattributes`) that people copy into
  their projects: a rule that lets secrets get committed is a security issue;
- **GitHub Actions workflows** and **build tooling** (`tools/`, `Makefile`).

A command that can destroy data without a warning, a template that fails to ignore a common secret file, or a
weakness in a workflow are all worth reporting.

## Supported versions

Only the latest release and the `main` branch are maintained.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private reporting instead:
[Report a vulnerability](https://github.com/DmytroPalahin/git-cheat-sheet/security/advisories/new).

You will get an answer within a week. Once the fix is released, you will be credited in the advisory and in
the changelog, unless you prefer otherwise.
