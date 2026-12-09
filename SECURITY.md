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

## Verifying a release

The PDFs of a release are built by the *Release* workflow from the tagged commit, and each one carries a
signed build-provenance attestation. For a downloaded file:

```bash
gh attestation verify git-cheat-sheet-en.pdf --repo DmytroPalahin/git-cheat-sheet
```

## How the repository is protected

- `main` only changes through a pull request whose checks passed, with signed commits; a release tag is
  never moved or deleted. Nobody pushes to `main` directly; the owner alone can merge a pull request
  before its checks pass.
- Every GitHub Action is pinned to a commit hash, the token of a workflow run is read-only unless a job
  asks for more, and a release is published only after the checks passed on the tagged commit.
- Secret scanning and push protection are on, and Dependabot proposes the security updates.

[CONTRIBUTING.md](CONTRIBUTING.md#-branch-and-tag-rules) describes the rules and the
[settings](CONTRIBUTING.md#-security-settings).
