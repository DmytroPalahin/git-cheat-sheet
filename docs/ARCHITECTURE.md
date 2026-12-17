# 🧱 Architecture

How the cheat sheet is written, checked, built and published, and why it is built this way.
For day-to-day contribution steps, see [CONTRIBUTING.md](../CONTRIBUTING.md).

## 🎯 Goals and non-goals

### Goals

- **GitHub is the primary reader.** The Markdown files must read perfectly on github.com, with no build step.
- **One source, three outputs.** The README files are the single source of truth for the GitHub page,
  the website and the PDFs. Nothing is written twice.
- **Translations cannot drift silently.** A translated file that lost a command, a table row or a
  link fails CI.
- **Reproducible, verifiable releases.** Rebuilding a tag gives the same content, version and date, and
  every released PDF carries a signed build-provenance attestation.
- **Small, boring tooling.** A handful of Python modules, two runtime dependencies, no JavaScript build.
- **A repository that defends itself.** `main` and the release tags are protected by rules kept in
  the repository, and a release waits for the same checks as a pull request.

### Non-goals

- A static-site generator with themes, plugins and search. The website is the cheat sheet on one page
  per language, and a page for each of its chapters.
- Covering every Git option. The reference manual does that; the cheat sheet picks what people need.
- Supporting Git versions older than a few years. Minimum versions are mentioned when a command is recent.

## 📁 Repository layout

```text
.
├── README.md, README.<lang>.md             content: the cheat sheet, one file per language
├── docs/
│   ├── <lang>/gitignore-gitattributes.md   content: the guide, printed as appendix A
│   ├── screenshot/                         the picture of the READMEs: its page and one PNG per theme
│   └── ARCHITECTURE.md                     this document
├── templates/
│   ├── default.gitignore                   copy-ready templates, documented by the guide
│   └── default.gitattributes
├── tools/                                  Python build and quality tooling (python -m tools.<name>)
│   ├── languages.py                        the language registry: files, code and tag, names, UI labels
│   ├── markdown.py                         Markdown → HTML: anchors, links, callouts, highlighting
│   ├── slug.py                             GitHub-compatible heading anchors
│   ├── build.py                            HTML, PDF (headless Chrome) and website
│   ├── pdf.py                              a printed PDF: the page of each chapter, its description
│   ├── chrome.py                           the browser of the PDFs and of the two pictures
│   ├── i18n.py                             structural comparison of translations
│   ├── changelog.py                        Keep a Changelog validation and release notes
│   ├── social.py                           the social preview: a screenshot of its page per theme
│   ├── screenshot.py                       the picture of the READMEs: the built website, in two windows
│   └── commit_msg.py                       commit-msg hook: Conventional Commits with optional emoji
├── theme/                                  base.css (shared), print.css, screen.css (the two themes), site.js, page.html, moved.html
├── social-preview/                         the image of a shared link: its page and one PNG per theme
├── tests/                                  pytest suite: the tools, real `git check-ignore` runs,
│                                           the workflows, the rulesets, the links of the documents
├── .github/                                workflows, rulesets, Dependabot, issue forms, PR template,
│                                           CODEOWNERS
├── Makefile                                developer entry point (`make help`)
├── CONTRIBUTING.md                         the manual of the repository: setup, checks, rules, releases
├── CHANGELOG.md                            the history of the versions: a release takes its notes from it
├── SECURITY.md, CODE_OF_CONDUCT.md         how to report a vulnerability; how to behave
├── LICENSE                                 MIT
├── pyproject.toml, uv.lock                 tooling dependencies, locked with uv; Ruff, ty and pytest settings
├── .python-version                         the Python of the environment: Python 3.14
├── .gitignore, .gitattributes              the two templates of templates/, in use here
├── .editorconfig                           how an editor writes each kind of file
├── .pre-commit-config.yaml                 every linter, run locally and in CI
└── .markdownlint-cli2.yaml, .lychee.toml   the Markdown rules; the addresses the link check leaves out
```

## 🔄 Content pipeline

```mermaid
flowchart LR
    subgraph Sources
        R["README.md<br/>README.fr.md<br/>README.ru.md<br/>README.ua.md"]
        G["docs/&lt;lang&gt;/<br/>gitignore-gitattributes.md"]
    end
    R --> X["extract content<br/>between markers"]
    G --> X
    X --> P["markdown-it-py<br/>tokens"]
    P --> A["pass 1: anchors,<br/>chapter numbers"]
    A --> L["pass 2: links,<br/>callouts"]
    L --> H["render + Pygments<br/>command tables"]
    H --> PR["print HTML<br/>theme/print.css"]
    H --> SC["screen HTML<br/>theme/screen.css"]
    PR --> C["headless Chrome<br/>--print-to-pdf"]
    C --> PDF["dist/pdf/*.pdf"]
    SC --> SITE["dist/site/<br/>en · fr · ru · ua<br/>and a page per chapter"]
    PDF --> SITE
```

1. **Extraction.** Each source has `<!-- start:content -->` and `<!-- end:content -->` markers. Only what
   is between them is printed, so the GitHub-only header (badges, language switcher, picture of the
   website, table of the PDFs and of the pages of the website, table of contents) and footer stay out of
   the PDF.
2. **Parsing.** `markdown-it-py` in CommonMark mode with tables and strikethrough, the same dialect GitHub
   uses for these files.
3. **Anchors (pass 1).** Headings get GitHub's slugs, made unique across the whole document, because the
   README and the guide are concatenated. Each part keeps a map from its own GitHub anchors to the global
   ones, so `[link](#stash)` written for GitHub still lands on the right heading in the PDF.
   Level-2 headings are numbered `01`, `02`… in the cheat sheet and `A1`, `A2`… in the appendix.
4. **Links and callouts (pass 2).** Links between the concatenated files become internal anchors; links
   to other repository files become absolute GitHub URLs, since they do not exist inside a PDF.
   GitHub alerts (`> [!TIP]`) become styled callouts with localized titles.
5. **Highlighting.** A shell block where most lines end with `# comment` is rendered as a two-column
   table, command and description, which is what makes the PDF read like a cheat sheet instead of a code
   dump. A custom Pygments lexer colors programs, options and `<placeholders>` differently; another one
   handles `.gitignore` and `.gitattributes` patterns. In a command, a code block and the code of a
   sentence, the renderer marks each word a browser could cut: what stands between two spaces and has
   more than letters and digits, `--no-edit` or `origin/<branch>`. The website and the PDFs keep a marked
   word on one line. One of more than 24 characters, an address or a path, is marked as long: the website
   may cut it, as it is wider than a line of a phone, and a PDF keeps it whole in a box of its own. The
   mark adds no character: what a reader copies, or searches for, is the command.
6. **Output.** The print page has a cover, a two-column table of contents and CSS paged-media margin boxes
   for running footers and page numbers. Headless Chrome prints it with a PDF outline (bookmarks). It
   is printed twice: Chrome cannot write in the contents the page a line leads to, so `tools/pdf.py`
   reads in the first file where each chapter starts, and the second print writes those pages. The
   same module then writes the description of the file again (author, subject, keywords, and the day
   of the commit as its date): nothing in the file tells when it was built. Two builds of one commit
   most often give the same bytes, and Chrome may still draw a glyph a fraction of a pixel away from
   one print to the next. A heading has a short name in a PDF (`h12`), since a PDF allows a name of
   127 bytes and an anchor in Cyrillic is longer. The
   screen page adds the contents beside the text (a block that opens above it below 960 px), two
   themes, copy buttons, `hreflang` alternates and the image of a shared link. Below 640 px a command
   takes the width of the page and its description goes under it. It is read without the script too:
   `theme/site.js` only adds the copy buttons and the switch of the themes, folds the contents on a
   narrow screen and marks the current chapter. The contents are first closed by a line of script right
   under them, before a phone draws the text: closed at the end of the page, they moved every line
   already drawn. The website and the PDFs have one look, in `theme/base.css`: a neutral palette,
   groups without borders, and no emoji in a title (GitHub keeps them). The website asks for the fonts
   of the system; a PDF carries its own. The orange of Git marks one thing at a time: the contents are
   drawn as a commit graph, where the chapters already read are filled and the one being read is `HEAD`.
   A PDF is the Light theme on paper: its cover is the top of a page of the website, its contents the
   same graph with the page of each chapter, and the title of a chapter leads to its page online. A theme is a palette: Light
   and Dark, each with a contrast of 4.5:1 or more for every colour of text on every surface it is
   read on, which the tests compute. A page follows the system, light or dark, until a reader picks a
   theme with the switch of the top bar: the browser keeps the choice (`localStorage`, no cookie), and a
   line of script in the head applies it before anything is drawn. The third choice of the switch is
   the system again, and keeps nothing. `base.css` and `print.css` are untouched by a theme: a PDF has
   one look, and a test keeps its colours those of Light. Next to the pages
   the build writes `sitemap.xml`, their addresses and the date they print, for the search engines. For
   them too, a page has a title and a description that fit a result, and a JSON-LD block (schema.org)
   that says what the text does not: a technical article about Git, its language, dates and licence, its
   PDF, the pages of its chapters, and its translations.
7. **A page for each chapter.** A search engine indexes an address, not an anchor: beside the whole cheat
   sheet, each chapter has a page of its own, and the appendix one page for its seven chapters. The same
   document is cut at each chapter (`Document.chapters()`), after both passes, so a chapter is rendered
   from the tokens of the whole text and cannot differ from it. On its page the title of the chapter is
   the first heading, and each heading under it goes one level up. The address is the words of the
   English title, in every language: `/stash/`, `/fr/stash/`. A link of the text to another chapter
   leads to the page of that chapter. The contents lead to the pages: the chapters before the page are
   commits already made, the page is `HEAD`, without the script; at the end stand the chapter before and
   the next one. A page names its own address as the canonical one and the same chapter in each language,
   has a description made of the Git commands of the chapter, and is in the sitemap. In the whole cheat
   sheet the title of a chapter leads to its page; from there, *All on one page* opens the cheat sheet
   at that chapter. The PDFs know nothing of these pages.
8. **The former addresses.** An address once published is kept, and GitHub Pages cannot redirect. When
   the code of a language changes, the registry keeps the former one (`former`), and the build leaves a
   small page (`theme/moved.html`) at each address the language had: `/uk/stash/` sends to `/ua/stash/`.
   A browser goes there at once, with the anchor it asked for when it runs scripts; a search engine reads
   the canonical address, the one of today; a reader without either has a link. Such a page is not in
   the sitemap. The website also keeps the PDF under its former name, `downloads/git-cheat-sheet-uk.pdf`:
   the cover of a PDF already downloaded links to it.

## 🌍 Languages and translation checks

`tools/languages.py` is the registry the tools read: the files of each language, its name, its locale,
the name of its PDF and the labels of the generated pages. English is the source; French, Russian and
Ukrainian are translations.

A language has a code and a tag. The code is what a reader sees: it names the files (`README.ua.md`,
`docs/ua/`), the PDF, the addresses of the website (`/ua/`), `--lang` and the scope of a commit. The tag
is the one of BCP 47, for a browser, a screen reader and a search engine: `<html lang>`, `hreflang`,
`inLanguage`. They are the same for English, French and Russian. Ukrainian is `ua` for a reader and `uk`
in a page: see [Design decisions](#-design-decisions).
Switchers name each language in that language, without a flag: a language is not a country.

`tools/i18n.py` reduces every file to a *skeleton* and compares it with the English one:

| Element | Compared by |
| --- | --- |
| Headings | level and leading emoji, in order |
| Code blocks | language and the code itself, with comments removed (comments are translated) |
| Tables | shape and every inline code span |
| Callouts and lists | kind, position and item count |
| Prose (paragraphs, lists, callouts) | the inline code spans of each section, in any order: a sentence may reorder them |
| External links | the multiset of URLs |

So a translator is free to rephrase prose, but cannot lose a command, a row or a link. The check runs as
a pre-commit hook and therefore in CI.

**Adding a language:** add a `Language` entry with its code, its tag, its locale and its labels, create
`README.<code>.md`
and `docs/<code>/gitignore-gitattributes.md`, then `make check site`. Other places name the languages by
hand, outside the registry, and take the new one too:

- the switcher at the top of every source, and the *Languages* badge of the READMEs;
- the table of the PDFs and of the pages of the website in the READMEs (a test names a missing row);
- in `CONTRIBUTING.md`, the ground rule *Every language, one change*, the PDFs of `make pdf` in the
  development setup, and the scopes of a commit;
- the two issue forms that list the languages (`content-error.yml` and `translation.yml`);
- the description and the topics of the repository in `make github-settings`;
- the page of the social preview (a test names a missing language);
- this document: the diagram of the content pipeline, and the first paragraph of this section.

The new README also shows the picture of the website, described in its language: a test names a README
without it.

## 🚦 Quality gates

The Lint and Test jobs of CI run locally with `make check`, through the same pre-commit configuration
and with the same versions of the tools: those of `uv.lock` for Ruff, ty, pytest, zizmor and shellcheck,
the `rev` of the configuration for the other hooks. `make site` and `make links` repeat the two other
jobs, the build and the link check:

| Area | Tools |
| --- | --- |
| Markdown | markdownlint-cli2, i18n skeleton check, pytest (links between the files of the repository), lychee (every address, on pull requests and weekly) |
| Python | Ruff (lint and format) and ty (types), with the rules of the maintainer's uv template, kept whole: typed signatures, keyword arguments and typed variables in `tools/`; pytest, with coverage on demand (`uv run pytest --cov`) |
| Editor | `.editorconfig`, the maintainer's template with a section for this repository: encoding, line endings and indentation of each kind of file |
| Templates | pytest runs real `git check-ignore` and `git check-attr` against both templates |
| Workflows | actionlint (with shellcheck on the `run` steps), zizmor, check-jsonschema (workflows and Dependabot); pytest reads what no run of CI reaches: the rulesets, the pins of the actions, the path of a release |
| Repository | a file over 1 MB among the tracked files, merge conflicts, private keys, line endings, trailing whitespace |
| History | `CHANGELOG.md` format; commit messages (Conventional Commits, optional leading emoji), by a hook on each commit and by CI on the commits of a pull request; the version of `pyproject.toml` is the newest release of `CHANGELOG.md` |

## 🚀 CI/CD

```mermaid
flowchart LR
    PRQ["pull request"] --> CI["CI: lint · test · build"]
    PUSH["push to main"] --> CI
    PUSH --> PAGES["Pages: build site → deploy"]
    TAG["tag vX.Y.Z"] --> REL["Release: jobs of CI → PDFs → attest → GitHub release"]
    REL -. starts .-> PAGES
    WEEK["weekly"] --> LINKS["Links: lychee"]
    MONTH["1st and 15th"] --> DEP["Dependabot: actions · uv · pre-commit"]
```

| Workflow | Trigger | Does |
| --- | --- | --- |
| `ci.yml` | push to `main`, pull requests, called by `release.yml` | the hooks, the commit messages of the branch, pytest with its coverage, builds the PDFs and site and uploads them as an artifact; its last job, `CI`, is the check the ruleset of `main` requires |
| `pages.yml` | content changes on `main`, started by each release | builds the website with the PDFs and deploys it to GitHub Pages |
| `release.yml` | tag `vX.Y.Z` | runs the jobs of `ci.yml` on the tagged commit; when they pass, checks that the tag is the version of `pyproject.toml`, has its notes and is on `main`, then builds the PDFs with the tag as version, attests provenance, publishes the release with the changelog section as notes |
| `links.yml` | weekly, Markdown pull requests | checks the links and anchors of the Markdown files with lychee, except the addresses `.lychee.toml` leaves out |

**Supply-chain hardening:** every action is pinned to a full commit SHA (Dependabot keeps them current
with a 7-day cooldown, and GitHub refuses a run that calls an action by tag), `permissions` default to
none and each job asks only for what it needs, checkouts do not persist credentials, the jobs that
publish do not use caches, uv installs the versions of `uv.lock` only (`UV_LOCKED`), a `run` step fails
when a command of a pipe fails, `release.yml` calls `ci.yml` as the file of the running commit (`$/`),
and zizmor audits the workflows on every commit.

**Rules of the repository:** `main` only changes through a pull request whose `CI` check passed on a
branch up to date with it, with signed commits; a release tag is never moved or deleted. Nobody pushes to
`main` directly; the owner alone can merge a pull request before its checks pass. The two
rulesets are files of `.github/rulesets/`, sent to GitHub with `make rulesets` and compared with
`make rulesets-check`; the settings GitHub keeps outside any file (secret scanning, push protection,
pinned actions, a read-only token) are applied by `make github-settings`.
[CONTRIBUTING.md](../CONTRIBUTING.md#-branch-and-tag-rules) lists both.

## 🔖 Versioning and releases

- [Semantic Versioning](https://semver.org/) applied to content: **major** for a restructuring that
  breaks links or chapter numbers, **minor** for new chapters or commands, **patch** for fixes.
- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): every change lands under `## [Unreleased]`;
  `tools/changelog.py` validates the file and extracts a version's section as release notes.
- The version printed in the documents comes from `$CHEATSHEET_VERSION` (set to the tag by the release
  workflow), otherwise from a clean checkout of a release tag; any other build is marked
  `v<last release>-dev+<commit>`, so a draft PDF is never mistaken for a release. The date comes from
  `$SOURCE_DATE_EPOCH`, set to the tagged commit's time, so rebuilding a tag gives the same text.
- A release is a pull request, then a signed tag on its merge commit. The tag starts `release.yml`,
  which runs the jobs of `ci.yml` before it publishes: a tag whose checks fail gives no release.
- `releases/latest/download/git-cheat-sheet-<lang>.pdf` is a stable link to the newest PDFs.

## 🧭 Design decisions

**README files as the source, not a `docs/` site.** Most readers arrive on the GitHub page. Keeping the
content there means no stale copy, and contributors edit the file they read.

**markdown-it-py rather than Pandoc or a site generator.** It follows CommonMark like GitHub, exposes a
token stream that two small passes can rewrite, and installs with pip. Pandoc would add a system
dependency and its own Markdown dialect.

**Headless Chrome for PDFs rather than LaTeX or WeasyPrint.** The same HTML and CSS feed the website and
the PDFs, colour emoji and Cyrillic work out of the box, and Chrome is preinstalled on GitHub runners.
The trade-off is limited paged-media support, worked around with margin boxes and `break-*` rules, and
with a second print for the pages of the contents.

**Structural translation checks rather than translation software.** Comparing skeletons catches the
errors that matter in a cheat sheet (a missing or changed command) while leaving wording to humans.

**`ua` for a reader, `uk` for a browser.** ISO 639-1 names the Ukrainian language `uk`, and a reader
takes `uk` for the United Kingdom: Ukrainian is looked for under `ua`, the code of the country. So the
files, the PDF and the addresses of the website say `ua`. A page still says `lang="uk"`: `ua` is the
tag of no language, and a browser would hyphenate, a screen reader pronounce and a search engine file
the page as if it had none. Up to 1.4.0 the code was `uk` everywhere; the website still answers at those
addresses (step 8 of the [content pipeline](#-content-pipeline)).

**uv with a lockfile.** One fast tool installs Python 3.14, the version of `.python-version`, resolves
dependencies and runs commands, and `UV_LOCKED=1` makes CI fail instead of silently resolving new versions.

**One version of each tool.** Ruff, ty, pytest, zizmor and shellcheck are development dependencies in
`uv.lock`, and the hooks start them with `uv run`. The editor, the hooks, `make` and CI cannot disagree
on a file, and one pull request of Dependabot updates them everywhere.

**One required check.** The ruleset of `main` requires a single job, `CI`, which passes when every
other job of the run passed. Jobs can be added, renamed or split without touching the ruleset, and a
test fails when the ruleset and the workflow stop naming the same job.

**Rules as files.** The rulesets are JSON files reviewed like code, not settings clicked in a browser:
their history is in git, and a command compares them with what GitHub enforces.

**Tests for what CI never runs.** A release, a ruleset and a pinned action are only exercised on a
tag or by GitHub itself, so pytest reads the files: the release waits for the checks, the required
check exists, every action names a commit.

**Tests against real Git.** The templates are tested by running `git check-ignore` and `git check-attr`
in a throwaway repository with an isolated `HOME`, so a user's global configuration cannot change the
result.
