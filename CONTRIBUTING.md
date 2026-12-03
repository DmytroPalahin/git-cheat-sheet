# 🤝 Contributing

Thank you for helping to keep this cheat sheet accurate and useful. Corrections, missing commands, better
explanations and translation fixes are all welcome.

## 🧭 Ground rules

- **Accuracy first.** Every command must work with the Git version in the README badge (currently 2.56).
  Mention the minimum version for recent features: `(Git ≥ 2.46)`. Mark experimental commands as such.
- **Every language, one change.** English is the source. A change lands in `README.md`, `README.fr.md`,
  `README.ru.md` and `README.uk.md` (and in `docs/<lang>/` for the guide) in the same pull request. If you
  cannot translate, open the pull request anyway and tick *Translation needed*: a maintainer will finish it.
- **Commands are identical in every language.** Only prose and the comments after `#` are translated.
  Placeholders (`<branch>`, `<commit>`) and example values stay in English. `make i18n` enforces this.
- **Short and precise.** One command per line, one idea per comment, imperative and lowercase comments.

## 📐 Style guide

| Element | Convention |
| --- | --- |
| Placeholders | `<kebab-case>` in angle brackets: `<new-branch>`, `<commit>` |
| Comments in code blocks | aligned on column 50 when the command is shorter, else one space before `#` |
| Headings | one emoji that needs no U+FE0F variation selector, then the title |
| Warnings | GitHub alerts: `> [!TIP]`, `> [!NOTE]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]` |
| Content | between `<!-- start:content -->` and `<!-- end:content -->`: that part goes into the PDF |

Headings with an emoji such as ⚙️ or 🏷️ carry an invisible U+FE0F character that ends up in the GitHub
anchor and breaks links. Use emoji that are complete without it, such as 🔧 or 🔖.

## 🧰 Development setup

Requirements: [uv](https://docs.astral.sh/uv/), Git, GNU Make and Google Chrome or Chromium (for the PDFs).

```bash
make setup                                       # Python environment and Git hooks
make check                                       # everything CI checks: hooks, tests, translations
make pdf                                         # dist/pdf/git-cheat-sheet-{en,fr,ru,uk}.pdf
make site && make serve                          # the website on http://localhost:8000
make help                                        # every target
```

The architecture of the tooling is described in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 📝 Commit messages

Commits follow [Conventional Commits](https://www.conventionalcommits.org), optionally preceded by one emoji
of [gitmoji](https://gitmoji.dev); the `commit-msg` hook installed by `make setup` checks it.

```text
📝 docs(ru): translate the stash chapter
🐛 fix(pdf): keep code blocks on one page
✨ feat: add the worktree chapter
```

| Emoji | Type | Use it for |
| --- | --- | --- |
| ✨ | `feat` | new content: commands, chapters, languages |
| 🐛 | `fix` | wrong commands or explanations, broken builds |
| 📝 | `docs` | project documentation (this file, the architecture) |
| ♻️ | `refactor` | tooling restructured, same output |
| ⚡ | `perf` | faster or lighter builds |
| ✅ | `test` | tests only |
| 🎨 | `style` | formatting, no change of meaning |
| 👷 | `ci`, `build` | workflows, Makefile, dependencies |
| 🔧 | `chore` | configuration and housekeeping |
| 🚀 | `chore(release)` | a release commit |

Scopes: `en`, `fr`, `ru`, `uk`, `pdf`, `site`, `templates`, `tools`, `ci`, `deps`.

## 🔀 Pull requests

1. Fork, then create a branch from `main`: `git switch -c fix/<short-name>`.
2. Make the change in every language and add a line to `CHANGELOG.md` under `## [Unreleased]`.
3. Run `make check`, then open the pull request and fill in the template.
4. CI builds the PDFs and the website for every pull request: download them from the run's artifacts to
   review the result.

## 🚀 Releasing (maintainers)

1. In `CHANGELOG.md`, rename `## [Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD`, add a new empty
   `## [Unreleased]`, and update the links at the bottom.
2. Set `version = "X.Y.Z"` in `pyproject.toml`, then commit: `🚀 chore(release): X.Y.Z`.
3. Tag and push:

   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin main vX.Y.Z
   ```

4. The *Release* workflow builds the PDFs, attests their provenance and publishes a GitHub release with
   the changelog section as notes. The README download links always point to the latest release.
