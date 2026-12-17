# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html): a **major** version breaks links, when a
chapter or a file is removed or renamed, a **minor** version adds commands, chapters or languages, a
**patch** version fixes content or tooling.

## [Unreleased]

## [2.0.0] - 2026-12-17

### Changed

- **Breaking:** the Ukrainian version is written `ua`, no longer `uk`, wherever a reader sees it: `uk` is
  the code of the language in ISO 639-1, and reads as the United Kingdom. The files are `README.ua.md` and
  `docs/ua/gitignore-gitattributes.md`, the PDF is `git-cheat-sheet-ua.pdf`, the pages of the website are
  under `/ua/`, the build takes `--lang ua` and the scope of a commit is `ua`. What a page tells a
  browser, a screen reader and a search engine stays `uk`, the tag of the language: `lang`, `hreflang`,
  `inLanguage`. A link to `README.uk.md` or to `docs/uk/` on GitHub no longer opens, and from this release
  on neither does `releases/latest/download/git-cheat-sheet-uk.pdf`: the releases up to 1.4.0 keep their
  file.
- The website still answers at the addresses it had: each page under `/uk/` sends to the same page under
  `/ua/`, with the anchor asked for, and names it as the canonical one for a search engine. The Ukrainian
  PDF is still at `downloads/git-cheat-sheet-uk.pdf` too, where the cover of each PDF up to 1.4.0 links to
  it. A language that changes its code keeps its addresses this way (`former` in `tools/languages.py`).
- The tooling runs on Python 3.14 (`.python-version`): since October 2026, 3.13 receives security fixes
  only, and 3.14 receives bug fixes until October 2027. The code is still written for 3.12 and later
  (`requires-python`), and `uv.lock` does not change; the website is the same, byte for byte. The guide
  names the Python in use and says how to move to the next one, a test checks that it and
  `docs/ARCHITECTURE.md` name the version of `.python-version`, and a commit that changes the file runs
  the tests.

### Fixed

- The notes of 1.4.0 said that the same commit gives the same PDF. That was too strong, and they are
  corrected, in this file and in the release. Nothing in a file tells the day or the hour of its build,
  and two builds most often give the same file, byte for byte, but Chrome may draw a glyph a fraction
  of a pixel away from one print to the next: of the four files of 1.4.0, built once for the release
  and once for the website, the French one differs by one glyph, a sixteenth of a pixel higher.
  `CONTRIBUTING.md`, `docs/ARCHITECTURE.md` and `tools/pdf.py` no longer promise the same bytes.

## [1.4.0] - 2026-12-11

### Added

- PDF: the contents give the page of each chapter, for a printed copy.
- PDF: links. The title of a chapter leads to its page on the website, and each chapter leads back to
  the contents. The cover leads to the cheat sheet online, to its source, to its licence, and to the PDF
  of each other language.
- PDF: a description of the file, next to its title: the project as its author, a subject and
  keywords.

### Changed

- Website: the theme is chosen with a switch of three, light, dark or system, in the place of the
  swatches of the top bar. The system is a choice like the two others, and the one of a first visit:
  picking it forgets what the browser kept, and the page follows the system again. A swatch, once
  pressed, could not be undone. The switch is drawn like the one of the languages: a sun, a moon and a
  screen, and a raised segment that slides to the choice in use, which is drawn full.
- The social preview is drawn like the website: its palette and the fonts of the system, the title and
  the sentence of the top of a page, a group of commands without a border, and the history of a page,
  where HEAD alone is orange. It was drawn like the cover of the PDFs, on a slate gradient with an
  orange glow. Tests keep its colours, its fonts, its history, its sentence and its languages those of
  the website. The image is uploaded again in the settings of the repository, and the website serves it
  for a shared link.
- The picture of the READMEs frames the website on a plain backdrop, the grey of a group of the
  website, in the place of the same gradient.
- PDF: the look of the website, on paper. The cover is the top of a page of the website, in white: its
  title, its sentence and its history, where HEAD alone is orange. The contents are a commit graph. A
  chapter stands under its number, without an emoji before a title; commands and tables are groups
  without a border, a callout a tinted group, and `git` is bold in the ink of the page. It was a slate
  cover with an orange glow, numbers in orange badges and bordered tables.
- PDF: nothing in a file tells the day or the hour of its build. The date of a file is the day of its
  commit, and what made it is the cheat sheet at its version: a browser wrote the time of the print and
  its own name. Two builds of one commit most often give the same file, byte for byte, and not always:
  Chrome may draw a glyph a fraction of a pixel away from one print to the next.

### Removed

- Website: the Paper theme. The website keeps the two themes a system has, Light and Dark. A browser
  that kept Paper follows the system.

### Fixed

- PDF: a place a link leads to has a short name. In the Russian and the Ukrainian files a name was
  longer than the 127 bytes a PDF allows, and a strict reader of PDFs warned about each of them. A
  heading was named by its anchor (`-branches`) and is now `h1`, `h2`… in the order of the file: an
  address that opened a PDF at a heading by that name opens it at its first page. The website has an
  address for each chapter.
- `make release-check` refuses to say that HEAD can be tagged while `pyproject.toml` or `CHANGELOG.md`
  has a change that is not committed, staged or not. It reads the two files in the folder, and a tag
  names a commit: with the version of a release written and not committed yet, it accepted a tag on the
  commit of the version before. A release tag cannot be moved, so the number would have been lost. A
  test now runs the target, in a repository made for it, for each answer it gives.
- `make screenshot` draws the same picture from the same website every time. Chrome took its picture as
  soon as the page was loaded, now and then while the ring of the theme in use was still appearing: 2
  drawings of the dark picture out of 40 were another file. Chrome now asks the page for less motion,
  for the social preview too, and the website then moves nothing. The pictures of the repository do not
  change.
- Website: for a reader who asked the system for less motion, nothing moves: the copy button of a
  command is there at once, and the switch of the theme does not slide. Only the drawing of the top of
  the page was stopped for them.
- The tests run before a commit that changes the `Makefile` or `.pre-commit-config.yaml` alone. The
  tests read both, and the `pytest` hook started on neither: such a commit met no test before CI. A test
  now compares the pattern of the hook with the files the tests read by name.
- The documents were read again after the switch of the themes. `CONTRIBUTING.md` no longer explains
  the picture of the READMEs with the ring of a swatch, and names pytest-cov among the tools.
  `docs/ARCHITECTURE.md` lists every place that names the languages by hand, the *Languages* badge and
  the scopes of a commit among them, and shows the documents of the root in the layout of the
  repository.

## [1.3.0] - 2026-12-10

### Added

- Website: a page for each chapter, beside the cheat sheet on one page, which stays as it is. A search
  engine indexes an address, not an anchor: a chapter can now be a result of its own. 22 pages in each
  language, at an address made of the words of the English title, `/stash/` and `/fr/stash/`. A page
  has its own title, a description that names the Git commands of the chapter, its address as the
  canonical one, and the same chapter in the other languages. Its contents lead from page to page, and
  its end to the chapter before and to the next one. In the cheat sheet the title of a chapter leads to
  its page; from there, *All on one page* opens the cheat sheet at that chapter. The sitemap lists the
  92 pages. The PDFs do not change.
- Website: a page describes itself to a search engine. A JSON-LD block, with the words of schema.org,
  says that it is a technical article about Git, in which language, since when and under which licence,
  where its PDF is, which pages are its chapters and which pages translate it. The page of a chapter
  says which cheat sheet it is a part of. The author is the project: a page still names no person.
- Website: a title and a description written for a result of a search, `Git Cheat Sheet: commands,
  workflows, recovery and a PDF` instead of `Git Cheat Sheet`. The description names the number of
  commands, which the build counts, the languages and the PDF. A shared link keeps the short title and
  the tagline.
- Website: a search engine may show the image of a page large (`max-image-preview:large`), in a feed of
  recommendations too.
- `CONTRIBUTING.md` says where a page is measured as a search engine reads it: the W3C validator, the
  Rich Results Test, PageSpeed Insights.
- Website: three themes, Light, Paper and Dark, picked with three swatches of the top bar, beside the
  languages. A page follows the system, light or dark, until a reader picks one; the browser keeps the
  choice, without a cookie, and the page applies it before it is drawn. The swatches are named in the
  language of the page, and the one in use is said to a screen reader. Shown by the script, without
  which they would do nothing, they keep their room until then: nothing of the page moves when they
  appear.
- Website: the contents are a commit graph. A line with a commit for each chapter: the chapters already
  read are filled, the one being read is `HEAD`, in orange. The top of a page draws a short history,
  two branches merged back into `main`, once; a reader who asked for less motion sees it drawn at once.

### Changed

- Website: a quieter look. The fonts of the system, a neutral palette, groups of commands and tables
  without borders, round buttons, the languages as one control. A title of the website no longer starts
  with an emoji; GitHub and the PDFs keep theirs, and the PDFs do not change. The orange of Git is kept
  for one thing at a time: the chapter being read, the last commit of a drawing.
- Website: the icon of a tab is the mark of the top bar, two commits and a branch, instead of an emoji.
- The picture of the READMEs shows the new look, in its frame of the same colours.

### Fixed

- Website, on a phone: the page no longer jumps while it loads. The contents were drawn open, then closed
  by the script at the end of the page, and every line under them moved up: PageSpeed Insights measured a
  layout shift of 0.806, where 0.1 is the limit of a good page, and gave 76 for the speed on a phone. A
  line of script right under the contents now closes them before the text is drawn, and the shift is 0.
- Website: the W3C validator accepts a page without a remark. The address of the icon of the tab had
  spaces in it, an error, and seven tags ended with a slash that closes nothing.
- Website: every text has the contrast WCAG asks for, 4.5:1, in each theme. The title of a warning had
  4.44:1 on its tint, and the title of the contents 4.47:1. The tests now compute the contrast of each
  colour of text on each surface, and of the title of each callout on its tint, theme by theme.
- Website: a link in a sentence is underlined. It was told from the text around it by its colour alone.

## [1.2.1] - 2026-12-10

### Added

- The website has a `sitemap.xml`: the page of each language and the day it last changed, for the search
  engines. `CONTRIBUTING.md` says how it is given to Google and to Bing.
- Each README shows a picture of the website above its downloads: a chapter in a wide window, another in
  a narrow one, in the dark or the light theme of the reader. `make screenshot` draws it from a build of
  the website, and refuses a page whose frames no longer open a chapter. Tests check the size of the
  images, the chapters the frames open, and that each README shows the picture with a description in its
  language.

### Fixed

- Website, on a phone: a chapter opened from the contents starts at the top of the screen. It started
  72 px lower, under the last lines of the chapter before: a heading kept the room of the top bar, which
  does not stay at the top of a phone.
- Website: a word of a command goes to the next line whole, in a command, in a code block and in the
  code of a sentence or of a table. A line ended after the hyphens of `--staged` in a table of a phone,
  or between `origin/` and `<branch>`: on a phone 375 px wide, 29 pieces of code of the English page had
  a word cut in two, and none has now. The renderer marks each word a browser could cut, and the website
  keeps it on one line. A word of more than 24 characters, an address or a path, is still cut where its
  line ends, being wider than a line of a narrow phone; in a table it stays whole, and a table wider
  than the screen scrolls in its block.
- PDF: a word of a command goes to the next line whole too. A line ended on the hyphens of
  `"commit --amend --no-`, with `edit"` under it: in each PDF of 1.2.0 a word of code is cut at a hyphen
  on 9 to 11 lines, and on none now. An address is whole as well: the two `curl` lines of the templates
  were cut after `git-cheat-`, and an address copied from a PDF came in two pieces. The PDFs keep their
  pages: lines move inside them.
- Website: the search of a browser finds a command across its options again, `git switch -c <branch>`
  for instance. Since 1.2.0 an option and a placeholder were boxes of their own, and the search of
  Chrome does not read a phrase across a box.

## [1.2.0] - 2026-12-09

### Added

- Rulesets, kept in `.github/rulesets/`: `main` only changes through a pull request whose `CI` check passed
  on a branch up to date with `main`, with signed commits, no force push and no deletion. The owner too
  goes through a pull request, and alone can merge one before its checks pass. A release tag `v*` can no
  longer be moved or deleted. `make rulesets` sends them to GitHub, and `make rulesets-check` compares what
  GitHub holds with the files.
- CI: a `CI` job gives one result for the whole run, the only check required to merge.
- `tests/test_rulesets.py` and `tests/test_workflows.py`: the required check is a job of the workflow, the
  workflow runs on every pull request, the rules of `main` and of the tags are the expected ones, and every
  action of the workflows is pinned to a commit hash.
- GitHub settings: secret scanning, push protection, Dependabot security updates, private vulnerability
  reporting (the form `SECURITY.md` points to), and the rule that refuses a run whose actions are not pinned
  to a commit hash. `make github-settings` applies them, and `CONTRIBUTING.md` lists them in a new section.
- `templates/default.gitignore` follows the maintainer's new default: a *databases* block gathers the SQLite
  and DuckDB rules and adds the rollback journals, an *r* block ignores the session files of R, and the
  template also ignores Google OAuth client files and tokens, kubeconfig files, ECDSA and PuTTY keys, Redis
  dumps, the artefacts of an MLflow server and of CatBoost, `cython_debug/`, `.pybuilder/`, and the worktrees
  and agent memory of Claude Code. Its header lists three commands that explain why a path is ignored.
- `templates/default.gitattributes` has two more optional lines, commented out: `working-tree-encoding` for
  files kept in UTF-16 and `export-subst` for the version that setuptools-scm reads in a source archive.
- A social preview, the image a shared link to the repository shows: `social-preview/social-preview.html`,
  drawn like the cover of the PDFs, and `make social`, which renders it with Chrome in a dark and a light
  theme (2560 × 1280 px). Tests check the size of the images and that the commands they show are rows of
  the cheat sheet.
- A release is published only when the checks of CI pass on the tagged commit: `release.yml` calls
  `ci.yml` before it builds the PDFs. Three tests read this from the workflows.
- Hooks: `check-json` reads the rulesets, and `pytest` runs when a commit has a file the tests read.
  `CONTRIBUTING.md` lists every hook, and how each dependency is pinned and updated.
- CI reads the messages of the commits of a pull request (`make commits`): the `commit-msg` hook only runs
  where a commit is made, and not for one made with `--no-verify` or in the web editor of GitHub.
- `make release-check VERSION=X.Y.Z` says whether HEAD can be tagged: `pyproject.toml` at that version, its
  notes in `CHANGELOG.md`, a commit of `main`. The release workflow runs it before it builds anything, and a
  test keeps `pyproject.toml` and the newest release of `CHANGELOG.md` equal: a tag is never moved.
- `make coverage`, and the coverage of `tools/` in the summary of each run of CI.
- A shared link to the website shows the social preview: the build copies the image into the site and
  each page names it, with its size, a text alternative, the language of the page and those of the others.
- `tests/test_docs.py`: in every Markdown file, a link to a file of the repository opens a file that
  exists, and a link to a heading finds it. The test needs no network.
- An issue form for the tooling, the workflows and the repository. The template of a pull request names
  the issue it closes, the checks of a change of content or of tooling, and the documents that follow.
- `SECURITY.md` says how to verify the PDF of a release (`gh attestation verify`) and how the repository
  is protected.

### Changed

- The header of each README lists the downloads in a table, one row per language: the PDF of the latest
  release, which a click downloads, and the page of the website in that language. It gave the PDFs as
  one line of links and the English page of the website only. A test compares the rows with the
  languages of `tools/languages.py`.
- A change now starts with an issue and goes through a branch and a pull request, releases included:
  `CONTRIBUTING.md` gives the commands, and describes how commits are signed.
- `CONTRIBUTING.md` is the manual of the repository: what runs before a commit, on a pull request, on a
  release and on a schedule; the commit convention, with its emoji, types and scopes; the steps of a
  release; a troubleshooting section built from the messages the tools print. `docs/ARCHITECTURE.md`
  describes the rules of the repository and the decisions behind them, and the READMEs say that a change
  starts with an issue.
- The `.gitignore` and `.gitattributes` of the repository are rebuilt from the new templates, and the guide
  describes the new blocks in the four languages.
- `pyproject.toml` is the maintainer's uv template, kept whole, with the values of this project: the same
  Ruff rules and formatting (with `ISC`, `TRY`, `G` and `ANN`: every function of `tools/` has typed arguments
  and a typed return), type checking with ty in the hooks and CI (three more rules: a name assigned in some
  branches only, a bare `list` or `dict` in an annotation, a `# ty: ignore` without its rule), strict pytest
  settings and branch coverage of `tools/`.
- Ruff, ty, pytest and zizmor run as hooks with the versions of `uv.lock`, the ones `make`, the editor and
  CI use; Ruff was pinned a second time by the `rev` of its hook. actionlint reads the `run` steps with
  the shellcheck of `uv.lock`. `make lint` runs every hook but the tests, which `make test` runs.
- Dependabot runs on the 1st and the 15th of each month instead of every Monday, and its commits share
  one prefix, `👷 build(deps)`.
- Workflows: a `run` step fails when a command of a pipe fails, uv installs the versions of `uv.lock`
  only (`UV_LOCKED`), every step has a name, and zizmor asks GitHub about the pinned actions in CI.
- `make i18n` also compares the inline code of the prose of each section (paragraphs, lists, callouts):
  a translation can no longer drop a command from a sentence. It compared the code of tables only.
- The Python code passes arguments by keyword wherever a signature allows and annotates the variables that
  hold a computed value.
- `.editorconfig` is the maintainer's template with a section for this repository: it now says that TOML
  takes four spaces and that Markdown keeps its trailing spaces, and it keeps the 4-space indents of the
  JavaScript, the 88 columns of Ruff and the 110 columns of the prose. `CONTRIBUTING.md` describes the
  Python tooling and the editor settings.

### Fixed

- The tests no longer hand the `GIT_*` variables of a hook to their own git: with `git commit -a`, or in a
  linked worktree, the `pytest` hook added two files of the tests to the commit in progress.
- `make changelog` refuses a release heading that misses the format, a date that does not exist and a
  release without any entry; the first was read as text of the section above.
- The `commit-msg` hook takes only symbols for the emoji of a subject (a word in another alphabet passed),
  and only the merge messages Git and GitHub write; its message says that 100 characters pass.
- A build is dated with its commit: the website said "Updated" on the day of each deployment, and a rebuilt
  tag did not give the date of its release. `python -m tools.build` refuses an option its target ignores.
- The hook of large files reads every tracked file: it read the files a commit adds, so none in CI, where
  a file uploaded through the web interface of GitHub passed.
- `make help` lists `i18n` (its pattern had no digit), and the link check requests the website and the page
  of the latest release again: they were excluded "until they exist".
- Website: on a phone the page no longer scrolls sideways. The top bar takes two rows, the title then
  the languages, and an address in a sentence breaks at the end of the line.
- The diagram of chapter 01 was cut in four lines in the Russian and Ukrainian PDFs: its two lines are
  shorter, and a test keeps every diagram within the width of a page. On the website a diagram keeps its
  lines and scrolls inside its block on a narrow screen.
- Website, for a phone, a keyboard and a screen reader: below 960 px the contents were hidden, they are
  now a block that opens at the top of the page; a link "Skip to the content" comes first; each copy
  button names its command and a copy is announced; the two lists of links are named in the language of
  the page.
- White text on the orange of Git had a contrast of 3.6:1. Buttons and chapter numbers take a darker
  orange (4.6:1), and the orange used as text a darker one too, on the website and in the PDFs. A test
  computes the contrast.
- The contents mark the chapter whose heading last passed under the top bar, and keep it in sight: on a
  tall window a short chapter was skipped.
- Website, on a phone: a command takes the width of the page and its description goes under it. Side by
  side, a command had 17 characters a line at 375 px and broke inside its words. At any width an option
  or a placeholder goes to the next line whole: a line no longer ends on the hyphens of `--global`.
- The copy button is a square with an icon, the same in every language: its word made it 83 px wide in
  Russian, over the end of the command. A touch screen always shows it, as tall as its command; it
  appeared under a mouse only. A copy the browser refuses can be tried again.
- Documents: statements the repository contradicted are corrected. A pull request with unsigned commits
  is not merged by "Squash and merge"; a development build carries the version of the last release;
  `make check` is the Lint and Test jobs of CI, not all of it; the example of a change follows the commit
  convention and opens the pull request from its template; the recipe for a new language lists every
  place that names the languages.
- Tests that could not fail now assert what they are named for (the language of a page, the order of the
  releases, the version of a build), and the exit codes of the three commands of the hooks have tests.

## [1.1.1] - 2026-12-04

### Added

- `templates/default.gitignore` ignores more credential and secret files (Kedro credentials in any `conf/`
  environment, `.pypirc`, Streamlit secrets, the private environment of the JetBrains HTTP client, the
  Terraform CLI configuration), Windows installer packages and a lowercase `desktop.ini`, local DuckDB
  databases and the side files of SQLite, and more tool by-products: marimo, Code Runner, LaTeX, Vite,
  Nuxt and Databricks.
- `templates/default.gitattributes` covers `makefile`, `Containerfile*`, lowercase `*.r` files and `.xlsm` and
  `.xlsb` workbooks, and has a commented block for VBA projects.

### Changed

- The `compiled files` and `keep git` blocks of `templates/default.gitignore` are named `archives` and
  `.gitkeep`; the guide's tables list the new rules.

### Fixed

- The kedro-viz rules of `templates/default.gitignore` are anchored to the repository root, so files named
  `stats.json` or `vars.json` in subfolders stay tracked.
- `celerybeat-schedule*` matches the schedule file whatever suffix the celery backend gives it.

## [1.1.0] - 2026-12-03

### Added

- Ukrainian translation of the cheat sheet and the guide (`README.uk.md`, `docs/uk/`), with its own PDF and
  website page.
- The guide explains why README files and `docs/` stay out of the GitHub language bar, even with
  `linguist-detectable`, and how to count them.

### Changed

- `templates/default.gitignore` and `templates/default.gitattributes` follow the layout of the maintainer's own
  files, block for block, with the same rules plus the lychee cache; the guide's block table uses the names
  found in the file.
- The repository's own `.gitignore` and `.gitattributes` are the templates again, plus a few lines for this
  repository; a test keeps them in step.
- The GitHub language bar counts the README files at the root, so the repository shows as Markdown.
- Language switchers on GitHub and on the website name each language without a country flag.
- The website and the PDFs no longer carry a personal name: their footers link to the GitHub project.

### Fixed

- `templates/default.gitattributes` uses Git's built-in `ini` (Git 2.50) and `r` (Git 2.51) diff drivers, and
  the guide lists them; a test checks the hunk headers of a real `git diff`.
- Comments of `templates/default.gitignore` that described another project.

## [1.0.0] - 2026-12-03

### Added

- Complete rewrite of the cheat sheet for Git 2.56: 21 chapters, from core concepts to Git internals, with
  undo and recovery recipes, revision syntax, interactive rebase, `bisect`, worktrees, sparse checkout,
  submodules, hooks, commit signing, the GitHub CLI and the Git 3.0 roadmap.
- Recent Git features: `git config get/set/unset` (2.46), `git add --resolved` and
  `git branch --delete-merged` (2.56), the experimental `git history`, `git repo` and `git last-modified`.
- Russian translation (`README.ru.md`), and a French translation rewritten from the new English source.
- A complete guide to `.gitignore` and `.gitattributes` in the three languages (`docs/<lang>/`).
- Commented, general-purpose templates: `templates/default.gitignore` and `templates/default.gitattributes`.
- Print-ready PDFs in English, French and Russian, with a cover, a table of contents, numbered chapters and
  bookmarks, attached to every GitHub release.
- A website on GitHub Pages with a language switcher, a sticky table of contents, dark mode and copy buttons.
- Tooling: a Markdown renderer with GitHub-compatible anchors, a translation-sync checker, a changelog checker,
  a commit-message hook and a test suite that checks the templates with `git check-ignore` and `git check-attr`.
- Quality gates: pre-commit hooks (markdownlint, Ruff, actionlint, zizmor, JSON schemas), GitHub Actions for
  CI, link checking, releases and Pages, Dependabot for actions, Python and pre-commit hooks.
- Project documents: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `docs/ARCHITECTURE.md`, issue
  forms, a pull request template and `CODEOWNERS`.

### Changed

- The README is now a landing page with badges, a table of contents and PDF downloads, followed by the cheat
  sheet itself.
- `git checkout` examples are complemented by `git switch` and `git restore`, with a mapping table.
- The repository's own `.gitignore` and `.gitattributes` only cover this repository; the general-purpose
  versions moved to `templates/`.

### Fixed

- The first push example used `master` while the rest of the sheet used `main`.
- Renaming an annotated tag with `git tag <new> <old>` created a tag that pointed to the old tag object; the
  sheet now uses `<old>^{}`.
- Renaming a branch on the remote no longer pushes the new branch twice.
- Remote tags are deleted with the unambiguous `refs/tags/<tag>` form.

### Removed

- Empty "Git" and "GitHub" headings, and the personal email address used in the configuration example.

## [0.0.3] - 2024-10-21

### Changed

- Emoji in every heading of the cheat sheet.

## [0.0.2] - 2024-10-20

### Removed

- Practice files left from learning Git; the repository now only holds the cheat sheet.

## [0.0.1] - 2024-10-20

### Added

- First version of the Git cheat sheet: configuration, repository setup, staging, commits, branches, merges,
  remotes, tags and a typical workflow.

[Unreleased]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.4.0...v2.0.0
[1.4.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v0.0.3...v1.0.0
[0.0.3]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v0.0.2...v0.0.3
[0.0.2]: https://github.com/DmytroPalahin/git-cheat-sheet/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/DmytroPalahin/git-cheat-sheet/releases/tag/v0.0.1
