# 🤝 Contributing

Thank you for helping to keep this cheat sheet accurate and useful. Corrections, missing commands, better
explanations and translation fixes are all welcome. This file is also the manual of the repository: how
it is built, checked, protected and released.

| To | Read |
| --- | --- |
| fix or add content | [Ground rules](#-ground-rules), [Style guide](#-style-guide), [Issues and pull requests](#-issues-and-pull-requests) |
| work on the tooling | [Development setup](#-development-setup), [Automation](#-automation), [Dependencies](#-dependencies) |
| write a commit or a release | [Commit messages](#-commit-messages), [Changelog and releases](#-changelog-and-releases) |
| understand a refusal of GitHub | [Branch and tag rules](#-branch-and-tag-rules), [Security settings](#-security-settings) |
| get out of an error | [Troubleshooting](#-troubleshooting) |

## 🧭 Ground rules

- **Accuracy first.** Every command must work with the Git version in the README badge (currently 2.56).
  Mention the minimum version for recent features: `(Git ≥ 2.46)`. Mark experimental commands as such.
- **Every language, one change.** English is the source. A change lands in `README.md`, `README.fr.md`,
  `README.ru.md` and `README.ua.md` (and in `docs/<lang>/` for the guide) in the same pull request. If you
  cannot translate, open the pull request anyway and tick *Translation needed*: a maintainer will finish it.
- **Commands are identical in every language.** Only prose and the comments after `#` are translated.
  Placeholders (`<branch>`, `<commit>`) and example values stay in English. `make i18n` enforces this.
- **Short and precise.** One command per line, one idea per comment, imperative and lowercase comments.

## 📐 Style guide

| Element | Convention |
| --- | --- |
| Placeholders | `<kebab-case>` in angle brackets: `<new-branch>`, `<commit>` |
| Comments in code blocks | aligned on column 50 when the command is shorter, else two spaces before `#` |
| Headings | one emoji that needs no U+FE0F variation selector, then the title |
| Warnings | GitHub alerts: `> [!TIP]`, `> [!NOTE]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]` |
| Content | between `<!-- start:content -->` and `<!-- end:content -->`: that part goes into the PDF |

Headings with an emoji such as ⚙️ or 🏷️ carry an invisible U+FE0F character that ends up in the GitHub
anchor and breaks links. Use emoji that are complete without it, such as 🔧 or 🔖.

## 🧰 Development setup

Requirements: [uv](https://docs.astral.sh/uv/), Git, GNU Make and Google Chrome or Chromium (for the PDFs).
uv brings Python 3.14 itself when the machine does not have it.

```bash
make setup                                       # Python environment and Git hooks
make check                                       # the Lint and Test jobs of CI: the three lines below
make lint                                        # every hook on every file, except the tests
make commits                                     # the messages of the commits the branch adds to main
make test                                        # the tests; make coverage adds what they do not reach
make pdf                                         # dist/pdf/git-cheat-sheet-{en,fr,ru,ua}.pdf
make site && make serve                          # the website on http://localhost:8000
make social                                      # social-preview/social-preview-{dark,light}.png
make screenshot                                  # docs/screenshot/website-{dark,light}.png
make help                                        # every target
```

The architecture of the tooling is described in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Python tooling

The tools of `tools/` and their tests form a [uv](https://docs.astral.sh/uv/) project: `pyproject.toml` lists
the packages and holds the settings of Ruff, ty, pytest and coverage, `uv.lock` pins every version, and
`.python-version` sets the Python of the environment, Python 3.14. The code is written for 3.12 and later
(`requires-python`), and ty and Ruff check it against 3.12. `uv run` brings `.venv` in line with `uv.lock`
before it runs a command: there is no environment to activate.

```bash
uv run ruff check                                # lint: reports, modifies nothing
uv run ruff check --fix                          # ... and repairs what is safe
uv run ruff format                               # formatting
uv run ty check                                  # types
uv run pytest                                    # the tests
uv run pytest --cov                              # ... with the branch coverage of tools/
```

- `pyproject.toml` is the maintainer's uv template, the same in every Python project and in the editor.
  Every rule, setting and per-file section stays, also those for kinds of files this repository does not
  have, so a diff with the template shows only what differs here: the metadata, the packages, `tools` as
  first-party code, `print` allowed in `tools/`, the folder pytest imports from and the source of the
  coverage.
- An exception for one line is written on that line, with its reason above: `# noqa: RUF012` on the class
  attributes of the Pygments lexers.
- Every function has typed arguments and a typed return: Ruff requires it in `tools/` (the `ANN` rules).
  A variable that holds a computed value gets its type where it is assigned (`rows: list[str] = []`), and
  arguments are passed by keyword wherever the signature allows (`text.split(sep="\n")`). ty checks each of
  these types.
- pytest turns every warning into an error and refuses an unknown marker or option.

### Editor settings

[`.editorconfig`](.editorconfig) tells the editor how each kind of file is written, so that a file is already
right when it is saved and the hooks have nothing to repair:

| Files | Indentation |
| --- | --- |
| `Makefile` | a tab |
| `.py`, `.toml`, `theme/site.js` | four spaces |
| `.yml`, `.json`, `.md`, `.css`, `.html` | two spaces |

- Every text file is UTF-8 with `LF` line endings, ends with one newline and has no space at the end of a
  line. In Markdown the spaces stay: two of them are a line break.
- The file is the maintainer's template, the same in every project. Its `git-cheat-sheet` section, below
  the general ones, holds what differs here: four spaces in the JavaScript, and the line length of the
  Python code (88 columns, as Ruff) and of the prose (110).
- It sets what the Tab key inserts and what the editor does when it saves; it does not re-indent the lines
  that exist.
- GitHub, the JetBrains editors, Neovim and Xcode read it on their own; VS Code needs the
  [EditorConfig extension](https://marketplace.visualstudio.com/items?itemName=EditorConfig.EditorConfig).

```bash
uvx editorconfig "$PWD/<file>"                   # the rules that apply to a file
uvx --from editorconfig-checker ec -disable-indent-size -disable-max-line-length  # every tracked file
```

### Pre-commit hooks

`make setup` installs the hooks of [`.pre-commit-config.yaml`](.pre-commit-config.yaml): git runs them before
each commit, on the files of the commit, and the last one on its message. `make lint` and CI run them on
every file.

| Hook | What it checks | Repairs the file |
| --- | --- | :---: |
| `check-yaml`, `check-toml`, `check-json` | the syntax of the workflows, the issue forms, `dependabot.yml`, `pyproject.toml` and the rulesets | no |
| `check-merge-conflict`, `check-case-conflict` | a conflict marker left in a file; two names that differ only by case | no |
| `check-added-large-files` | a file over 1 MB, among all the tracked files: the PDFs are built by CI, never committed | no |
| `detect-private-key` | a private key in a file | no |
| `end-of-file-fixer`, `mixed-line-ending`, `trailing-whitespace` | one newline at the end of a file, `LF` line endings, no space at the end of a line (in Markdown two stay: a line break) | yes |
| `markdownlint-cli2` | the Markdown rules of `.markdownlint-cli2.yaml` | no |
| `check-github-workflows`, `check-dependabot` | the workflows and `dependabot.yml` against the schemas of GitHub | no |
| `actionlint` | the syntax and the expressions of the workflows, and the shell of their `run` steps, read by shellcheck | no |
| `ruff-check`, `ruff-format` | lint and formatting of the Python code | yes |
| `ty` | the types, when the commit has Python code, `pyproject.toml` or `uv.lock` | no |
| `pytest` | the tests, when the commit has a file they read: code, templates, theme, social preview, picture of the READMEs, workflows, rulesets, the hooks file, the `Makefile`, `.python-version`, Markdown | no |
| `zizmor` | the security of the workflows, of `dependabot.yml` and of the hooks file | no |
| `i18n` | the translations have the structure of the English files | no |
| `changelog` | `CHANGELOG.md` follows Keep a Changelog | no |
| `commit-msg` | the message of the commit ([convention](#-commit-messages)); `make commits` reads the commits of a whole branch | no |

- A hook that repairs a file stops the commit: look at the change, `git add` it and commit again.
- Ruff, ty, pytest and zizmor run with `uv run`: their versions are the ones of `uv.lock`, the same in the
  editor, in `make` and in CI. actionlint starts through `uv run` too, and so reads the `run` steps with
  the shellcheck of `uv.lock`.
- The other hooks come from their own repositories, at the `rev` written in the file. pre-commit builds
  each one in its own environment the first time, and downloads Node (markdownlint) and Go (actionlint)
  when the machine has none.
- `make lint` runs every hook on every file except `pytest`, which `make test` runs, and `commit-msg`,
  which reads one message: `make commits` reads those of the commits the branch adds to `main`.
  `make check` runs the three, as the Lint and Test jobs of CI do. In CI, zizmor also asks GitHub whether
  a pinned action has a known vulnerability.
- `git commit --no-verify` skips the hooks, and a commit made in the web editor of GitHub never meets
  them: CI runs them on the pull request, the messages of its commits included.
- One hook finds nothing in CI: `check-merge-conflict` only reads the files of a merge or a rebase in
  progress. Its option `--assume-in-merge` would make it read every file, and refuse the conflict markers
  the cheat sheet shows as an example.

### Social preview

The image a link to the repository shows when it is shared. One page,
[`social-preview/social-preview.html`](social-preview/social-preview.html), drawn like the website, gives
one PNG per theme:

```bash
make social                                      # dark and light
make social THEME=dark                           # one theme
```

- Output: `social-preview/social-preview-dark.png` and `social-preview-light.png`, 2560 × 1280 px (twice the
  1280 × 640 px GitHub recommends), under the 1 MB GitHub accepts. `make social` checks both figures, and a
  test checks them on the committed images.
- The texts are in the `<body>` of the page. Its commands are rows of `README.md`: a test fails when one of
  them is no longer in the cheat sheet.
- The page is made of what the website is made of: the palette and the fonts of `theme/screen.css`, in
  its dark theme and its light one; the title and the sentence of the top of a page; a group of commands
  without a border; the history the website draws under its title, where HEAD alone is orange. Nothing
  but the tests keeps the two alike: one fails when a colour or a font of the page is no longer the one
  of the style sheet, when a rule of the page writes a colour of its own, when the history is not the
  one of `tools/build.py`, when the sentence is not the one of the README, when a language of the
  registry is missing.
- The page asks for the fonts of the system, as the website does. On a Mac they are San Francisco: the
  committed images are drawn on one. Build both themes on the same machine.
- The image is uploaded by hand, GitHub has no API for it: **Settings > General > Social preview > Edit >
  Upload an image**. The dark theme is the one in use.
- The website serves the same dark image as `social-preview.png`, and every page names it (`og:image`): a
  shared link to the website shows it too. The build copies it, nothing is uploaded.

### Picture of the READMEs

The picture at the top of each README: the website in a wide window and in a narrow one. One page,
[`docs/screenshot/website.html`](docs/screenshot/website.html), frames the website itself and gives one PNG
per theme:

```bash
make screenshot                                  # dark and light
make screenshot THEME=dark                       # one theme
```

- Output: `docs/screenshot/website-dark.png` and `website-light.png`, 2400 × 1360 px, under 1 MB each.
  GitHub shows the dark one to a reader whose theme is dark (`<picture>` in the READMEs), and a README
  about 850 px wide.
- The page draws nothing of the website: its two frames open a build of it, which `make screenshot` makes
  first, in a temporary folder. To look at the page in a browser, run `make site`: the frames then find
  `dist/site/`.
- Each frame opens a chapter, by its anchor. A chapter renamed in `README.md` has another anchor: a test
  fails, and `make screenshot` refuses to draw a frame that would show the top of the page.
- Build the picture again when the theme or the two chapters it shows change, on the machine that builds
  the social preview: the fonts are the ones of the machine. Two runs on one commit give the same files.
- The picture is taken of a page that does not move, like the social preview. Chrome draws as soon as a
  page is loaded, and a page may still be moving then: a transition of 0.15 s was caught half way, now
  and then, and the same website gave another file. Chrome asks the page for less motion (`STILL` in
  `tools/chrome.py`), as a reader can, and the style sheet stops every transition and animation for
  such a reader: the commit graph that draws itself at the top of the page, the segment of the switch
  of the themes, the copy button of a command. A motion added to `theme/screen.css` is stopped in the
  same block: a test fails otherwise.
- The picture shows the English website in the four READMEs. Each README describes it in its language
  (`alt`), and a test fails when one of them has no picture or the description of another.

### Themes of the website

The website has two themes, Light and Dark, and a switch of three choices in the top bar: light, dark,
and the theme of the system, which a page follows until a reader picks another. A theme is a palette of
[`theme/screen.css`](theme/screen.css), nothing else. The PDFs have the colours of `base.css`, which are
the ones of Light: see [Look of the PDFs](#look-of-the-pdfs).

- To change a colour, change it in the palette of each theme. Dark stands twice, picked
  (`:root[data-theme="dark"]`) and followed from the system (`@media (prefers-color-scheme: dark)`): a test
  fails when the two differ.
- A colour of text has a contrast of 4.5:1 or more on the page and on a group, in each theme; the title of
  a callout on its tint too; a choice of the switch and the edge of a control, 3:1. The tests compute it
  from the palettes: a colour that is too pale fails with its number.
- The switch is drawn like the one of the languages, with a raised segment under the choice in use. The
  place of the segment comes from `<html>` (`data-theme`, none for the system), in the style sheet
  alone: it stands there before any script, and nothing slides when a page opens. The choice in use is
  drawn full and the others as a line, so that it is told by its shape too.
- To add a theme: its name in `SITE_THEMES` of [`tools/build.py`](tools/build.py) and its drawing in
  `THEME_ICONS`, its palette and the place of its segment (`--chosen`) in `screen.css`, its label in each
  language of [`tools/languages.py`](tools/languages.py).
- A choice of light or dark is kept by the browser (`localStorage`), and the system is picked by keeping
  nothing. The website sets no cookie, and asks for no consent.
- Look at a change in the two themes, at 375, 768 and 1280 px, then build the
  [picture of the READMEs](#picture-of-the-readmes) again.

### Look of the PDFs

A PDF is the website on paper. [`theme/base.css`](theme/base.css) holds what the two share, and
[`theme/print.css`](theme/print.css) the page: `make pdf` builds the four files into `dist/pdf`.

- **Colours.** The palette of `base.css` is the one of the Light theme of the website. To change a colour,
  change it in both: a test fails when the two differ. `print.css` writes no colour of its own.
- **Fonts.** A PDF carries its fonts, so it asks for Inter and JetBrains Mono, which CI installs, before
  the ones of the system. Without them a local build takes the fonts of the machine: San Francisco on a
  Mac.
- **Cover.** The top of a page of the website: its bar, with each language as a link to its PDF, then
  the title, the sentence, the history with `HEAD` in orange and the line of the version. Two links lead
  to the cheat sheet online and to its source. The title is set at 56 pt so that the longest one, in
  Russian, stays on one line in Inter, which is wider than the font of a Mac: look at the files CI
  built, in the artifacts of the run, after a change of the cover.
- **Contents.** A commit graph, as beside a page of the website, and the page of each chapter. Chrome
  cannot write the page a link leads to, so a PDF is printed twice: the first print lays the chapters
  out, [`tools/pdf.py`](tools/pdf.py) reads in the file where each one starts, and the second print
  writes those pages. A chapter that is then on another page stops the build.
- **Links.** The title of a chapter leads to its page on the website, and the line of its number back to
  the contents. A test follows every link of the page a PDF is printed from: a link inside the file to
  a heading it has, a link to the website to a page the build writes.
- **Names.** A heading of a PDF is named `h1`, `h2`… and not by its anchor: a PDF allows a name of 127
  bytes, and an anchor in Cyrillic is longer once a browser has written it.
- **Description.** `tools/pdf.py` writes it again after the print: the title, the project as the author,
  the sentence as the subject, the chapters as the keywords, and the day of the commit as the date. The
  browser wrote its own name and the time of the print: nothing in a file tells the day or the hour of
  its build any more. Two builds of one commit most often give the same file, byte for byte, and not
  always: Chrome may draw a glyph a fraction of a pixel away from one print to the next. Release 1.4.0
  was built twice by CI, and one glyph of the French file stood a sixteenth of a pixel higher in one
  of the two. Compare what two files say and show, not their bytes.
- `tools/pdf.py` uses no PDF library. It reads the files Chrome writes (PDF 1.4, one table of objects),
  and refuses any other with what it expected: after an update of Chrome that changes the file, the
  build stops there.

Look at the four files after a change of the theme: no test prints a PDF.

### Search engines

The website is the cheat sheet on one page per language, and a page for each chapter beside it: a search
engine indexes an address, not an anchor, and a chapter is what people search for. The build writes
`sitemap.xml` at the root of the website: every page, with the day it last changed, the date the cheat
sheet prints.

- The address of a chapter is the words of its **English** title, in every language: `/stash/`,
  `/fr/stash/`. It is promised: a test of `tests/test_build.py` lists the addresses once published
  (`PROMISED`), and fails when one is lost.
- A chapter renamed in `README.md` has another address, and the old one answers 404: GitHub Pages cannot
  redirect. It is a breaking change, as for an anchor: see [Versions](#versions). Take the old address
  out of `PROMISED` in the same pull request, which is what makes the loss a decision.
- A new chapter gets its page, its line in the sitemap and its description with nothing to do, in the four
  languages: add its address to `PROMISED`.
- A language has a code and a tag, both in [`tools/languages.py`](tools/languages.py). The code names its
  files, its PDF, its addresses and the scope of a commit; the tag (BCP 47) is what a page tells a
  browser and a search engine: `<html lang>`, `hreflang`. Ukrainian is `ua` by its code and `uk` by its
  tag: ISO 639-1 has no language `ua`, so a page never says `lang="ua"`.
- A language whose code changes keeps its addresses. Add the former code to `former` in the registry:
  the build leaves a page at each former address, `/uk/stash/`, that sends to the page of today,
  `/ua/stash/`, with the anchor asked for, and names it as the canonical one. The sitemap lists the pages
  of today alone. The website keeps the PDF under its former name too, `downloads/git-cheat-sheet-uk.pdf`:
  the cover of an older PDF links to it. The files of the repository and of a release have no such
  forwarding: a link to a renamed file answers 404, which makes the change a breaking one.

- No `robots.txt` announces it. A search engine reads that file at the root of the host,
  `dmytropalahin.github.io/robots.txt`, and this website is a folder of that host: a `robots.txt` of this
  repository would never be read.
- The address of the sitemap is given by hand, once for each search engine:
  `https://dmytropalahin.github.io/git-cheat-sheet/sitemap.xml`. For Google, in
  [Search Console](https://search.google.com/search-console/about): **Add property > URL prefix**, with the
  address of the website, then **Sitemaps > Add a new sitemap**. [Bing Webmaster
  Tools](https://www.bing.com/webmasters/about) takes the same file, and can import the property of Google.
- Both first ask for a proof that the website is yours: a file, or a `<meta>` tag, that the website must
  serve. The build writes neither yet: open an issue with the name of the file or the content of the tag.

A page also describes itself, and the build writes all of it:

- `<title>` and the description are what a result shows, 60 and 160 characters at most: the labels
  `headline` and `summary` of `tools/languages.py`. The build counts the commands the description names.
- The page of a chapter has its own: the title starts with the chapter, and the description names the
  Git commands of the chapter, as many as fit (the labels `chapter_summary` and `chapter_plain`, the
  second for a chapter without a command).
- A JSON-LD block says what a search engine cannot read in the text, with the words of
  [schema.org](https://schema.org/TechArticle): the page is a technical article about Git, in which
  language, since when, under which licence; its image, its PDF, the pages of its chapters, and the
  pages that translate it. The page of a chapter says which cheat sheet it is a part of, and at which
  position. The author is the project: a page names no person.
- `max-image-preview:large` lets a search engine show the image of the page large, in a feed of
  recommendations too.

After a change of the theme or of the build, measure the whole cheat sheet and the page of a chapter
where a search engine would:

| What | Where | Expected |
| --- | --- | --- |
| The markup | [validator.w3.org/nu](https://validator.w3.org/nu/) | no error, no warning |
| The structured data | the [Rich Results Test](https://search.google.com/test/rich-results) of Google, [validator.schema.org](https://validator.schema.org/) | an article, no error |
| Speed, accessibility, SEO | [PageSpeed Insights](https://pagespeed.web.dev/), on a phone and on a desktop | a layout shift under 0.1 |
| What people search, and where the page stands | Search Console, **Performance** | after the proof above |

Nothing of this puts a page first: a search engine ranks what others link to. It makes sure that nothing
of the page stands in the way.

## 🔀 Issues and pull requests

Every change starts with an [issue](https://github.com/DmytroPalahin/git-cheat-sheet/issues) and reaches
`main` through a pull request, whoever makes it:

```bash
gh issue create                                  # 1. the issue: what is wrong, what is proposed
git switch -c fix/a-link                         # 2. a branch from an up-to-date main: <type>/<what>
git commit -m "🐛 fix(en): repair a link"        # 3. small commits, one topic each
git push -u origin fix/a-link                    # 4. the branch on GitHub
gh pr create                                     # 5. the pull request, from its template: CI starts
gh pr merge --merge --delete-branch              # 6. once CI is green: merge, delete the branch
git switch main && git pull                      # 7. main, with the merge
```

- **New issue** on GitHub (`gh issue create --web`) offers a form for each kind of change: an error in
  the content, a command or a topic to add, a translation, the tooling and the repository. An issue says
  what is wrong today, what is proposed, and what can be checked once it is done.
- Without write access, fork the repository first (`gh repo fork --clone`) and stop at step 5: the
  maintainer merges.
- The pull request names the issue it closes (`Closes #123`); one pull request may close several related
  issues.
- Make the change in every language and add a line to `CHANGELOG.md` under `## [Unreleased]`.
- Run `make check` before the push, then fill in the template of the pull request.
- CI builds the PDFs and the website for every pull request: download them from the artifacts of the run
  to review the result.

## 🤖 Automation

The checks of the repository run in three places, each one a safety net for the one before: the hooks
before a commit, CI on a pull request, and the same jobs again before a release.

| When | What runs | Configured in |
| --- | --- | --- |
| Before each commit, on the files of the commit | the [pre-commit hooks](#pre-commit-hooks), once `make setup` has installed them | [`.pre-commit-config.yaml`](.pre-commit-config.yaml) |
| On every pull request, and on each push to `main` | **Lint**: the hooks on every file, and the messages of the commits of the pull request; **Test**: the tests, with the coverage of `tools/` in the summary of the run; **Build PDFs and website**: the four PDFs and the site, kept 14 days with the run; **CI**: one result for the whole run, [required to merge](#-branch-and-tag-rules) | [`ci.yml`](.github/workflows/ci.yml) |
| On a pull request that changes a Markdown file, and every Monday | the links and the anchors of the Markdown files, with lychee; [`.lychee.toml`](.lychee.toml) lists the few addresses it leaves out | [`links.yml`](.github/workflows/links.yml) |
| On a push to `main` that changes the content, the theme or the tools, and after a release | the website and its PDFs, published on GitHub Pages | [`pages.yml`](.github/workflows/pages.yml) |
| On a version tag (`vX.Y.Z`) | the jobs of `ci.yml` and, once they all passed, **Publish the release**: `make release-check` on the tag, then the PDFs, their provenance attestation and the notes of `CHANGELOG.md` | [`release.yml`](.github/workflows/release.yml) |
| On the 1st and the 15th of the month | Dependabot: pull requests for the GitHub Actions, the Python packages and the hooks | [`dependabot.yml`](.github/dependabot.yml) |

- The local commands repeat CI: `make lint` and `make commits` are the Lint job, `make test` the Test job
  (`make coverage` prints what CI adds to the summary), `make site` the build, and `make links` the link
  check (it needs [lychee](https://lychee.cli.rs/)).
- A link between two files of the repository, or to one of their headings, is also read by a test,
  without the network: `make test` fails on a renamed file or section before lychee requests anything.
- Every action of the workflows is pinned to a commit hash, with its version in a comment
  (`uses: actions/checkout@<hash> # v7.0.1`): a tag can be moved to other code, a commit cannot. `make test`
  checks it, and GitHub refuses a run that calls an action by tag ([Security settings](#-security-settings)).
- The workflows are checked like the code: actionlint and zizmor are two of the
  [hooks](#pre-commit-hooks), and `make test` reads what no pull request runs: a release that waits for
  the checks, and two concurrency groups that would cancel it if they were equal.
- Each workflow starts with `permissions: {}`, and each job asks for what it needs. A job that publishes
  uses no cache: nothing in a release or on the website comes from an earlier run.
- A run that fails sends an email; the **Actions** tab shows the failing step and its output. CI, Pages and
  Links can also be started by hand from that tab.
- The PDFs of a release carry a provenance attestation: for a downloaded file,
  `gh attestation verify git-cheat-sheet-en.pdf --repo DmytroPalahin/git-cheat-sheet` says whether the
  *Release* workflow of this repository built it.

## 🔒 Branch and tag rules

Two [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
of GitHub protect the repository. The files of [`.github/rulesets/`](.github/rulesets) are the reference;
GitHub holds a copy of each.

| Ruleset | Applies to | What it enforces |
| --- | --- | --- |
| [`main.json`](.github/rulesets/main.json) | `main` | a change arrives through a pull request whose **CI** check passed, on a branch up to date with `main`; its commits are [signed](#signed-commits); no force push, no deletion |
| [`release-tags.json`](.github/rulesets/release-tags.json) | the tags `v*` | a release tag is never moved or deleted |

- `git push` to `main` is refused, for the owner too: a commit made on `main` by mistake moves to a branch
  with `git switch -c <branch>`.
- **CI** is the last job of [`ci.yml`](.github/workflows/ci.yml): it passes when every other job of the run
  passed, and it is the only required check. The other jobs can be renamed or split freely; `make test`
  checks that the ruleset and the workflow still name the same job, and that the workflow runs on every
  pull request.
- **CI** must be reported by GitHub Actions (`integration_id` 15368, in the file, is its application): a
  status of the same name sent by another tool does not count.
- The branch of a pull request must hold the last commit of `main`: **CI** has then checked exactly what
  the merge gives. When `main` moved in the meantime, `gh pr update-branch` or the button **Update branch**
  merges `main` into the branch, and CI runs again.
- No approving review is required: the repository has one maintainer, and GitHub does not let the author
  of a pull request approve it. The checks take the place of the review.
- The owner can merge a pull request before its checks pass (bypass "for pull requests only"): for an
  emergency, not as a habit.
- A merge commit keeps the commits of the branch, "Squash and merge" makes one of them. "Rebase and merge"
  is switched off: GitHub cannot sign the commits it rewrites.
- GitHub deletes the branch of a merged pull request (setting **Automatically delete head branches**).
- A release tag that points to the wrong commit is not moved: the fix gets the next patch version.

To change a rule: edit the file, merge it, then send it to GitHub (`gh` and `jq` are needed).

```bash
make rulesets                                    # update each ruleset on GitHub, or create it
make rulesets-check                              # compare what GitHub holds with the files
```

GitHub writes every option of a rule in its copy, the ones a file leaves out too, with their default
value. The files therefore list them all: a line of the comparison is then a real difference.

### Signed commits

`main` only takes signed commits, which GitHub shows as **Verified**. Anyone can write a name and an email
in a commit; a signature proves that the commit comes from the holder of a key.

```bash
gpg --list-secret-keys --keyid-format=long       # 1. the key: its id follows the "/" of the line "sec"
git config --global user.signingkey <key-id>     # 2. git signs with this key
git config --global commit.gpgsign true          # 3. every commit is signed, without -S
gpg --armor --export <key-id>                    # 4. the public key, to add on GitHub
git log --format='%h %G? %s' -5                  # 5. check: G is a valid signature, N is none
```

- Steps 1 to 4 are done once per machine. Without a key yet, GitHub explains how to
  [create one](https://docs.github.com/en/authentication/managing-commit-signature-verification/generating-a-new-gpg-key);
  an SSH key can sign as well (`gpg.format ssh`). The public key goes in **Settings > SSH and GPG keys**.
- The email of the key, the `user.email` of git and a verified email of the GitHub account must be the
  same: otherwise GitHub shows **Unverified**, and the pull request cannot be merged.
- GitHub signs the commits it makes itself: the merge commit of a pull request, a "Squash and merge", the
  commits of Dependabot. Step 5 shows `E` for them, since the key of GitHub is not on the machine.
- A contributor without a key can still open a pull request. GitHub then refuses to merge it, "Squash
  and merge" included: the rule reads the commits of the branch, not only the one the merge makes. The
  maintainer signs them again on the branch, or merges with the bypass of the owner.

## 🔐 Security settings

Seven settings of GitHub complete the rulesets. They are kept on GitHub only, not in a file: this table is
their reference, and `make github-settings` applies them.

| Setting | What it does | Where, in **Settings** |
| --- | --- | --- |
| Secret scanning | GitHub reads the repository, its history included, and opens an alert for each token or key it recognises | **Advanced Security > Secret Protection** |
| Push protection | a `git push` that carries such a secret is refused; the message gives the commit, the file and the line | **Advanced Security > Secret Protection > Push protection** |
| Dependabot security updates | a pull request as soon as a dependency has a known vulnerability, without waiting for the scheduled run | **Advanced Security > Dependabot security updates** |
| Private vulnerability reporting | the form [`SECURITY.md`](SECURITY.md) sends a reporter to: the report stays private until the fix is released | **Advanced Security > Private vulnerability reporting** |
| Require actions to be pinned to a full-length commit SHA | GitHub refuses a run whose workflow calls an action by tag or by branch | **Actions > General > Actions permissions** |
| Workflow permissions: Read repository contents and packages permissions | the token of a run can only read the repository, unless a job asks for more | **Actions > General > Workflow permissions** |
| Allow GitHub Actions to create and approve pull requests: off | no workflow can open a pull request or approve one | **Actions > General > Workflow permissions** |

- All seven are free for a public repository. The security updates need **Dependabot alerts**, on as well.
- The `detect-private-key` hook only knows private keys; secret scanning and push protection know the
  tokens of many services (GitHub, cloud providers, package registries).
- A refused push never reached GitHub: remove the secret from the file, `git commit --amend --all` when it
  is in the last commit, then push again. A secret named by an alert is already public: revoke it at its
  service first, then remove it.
- The rule on pinned actions repeats on GitHub what `make test` checks before the push.
- Each workflow also declares its permissions itself (`permissions: {}` at the top of the file, then what
  each job needs): the setting of GitHub is the safety net for a workflow that would not.
- The repository stores no secret: the workflows only use the token of their run, which expires when the
  job ends.
- A pull request from a fork gets a read-only token, whatever its workflow asks for.

To read them:

```bash
gh api repos/DmytroPalahin/git-cheat-sheet --jq .security_and_analysis
gh api repos/DmytroPalahin/git-cheat-sheet/private-vulnerability-reporting
gh api repos/DmytroPalahin/git-cheat-sheet/actions/permissions
gh api repos/DmytroPalahin/git-cheat-sheet/actions/permissions/workflow
```

## 📦 Dependencies

Every dependency is pinned, and [Dependabot](.github/dependabot.yml) proposes the updates:

| Kind | Pinned in | Updated by hand with |
| --- | --- | --- |
| Python packages: markdown-it-py and Pygments, and the `dev` tools (Ruff, ty, pytest with pytest-cov, pre-commit, zizmor, shellcheck) | `pyproject.toml` (lowest versions) and `uv.lock` (exact versions and hashes) | `uv lock --upgrade` |
| GitHub Actions | the workflows: a commit hash, with the version in a comment | the hash and the comment of each `uses:` line |
| Hooks of other repositories: pre-commit-hooks, markdownlint-cli2, check-jsonschema, actionlint | the `rev` of `.pre-commit-config.yaml` | `uv run pre-commit autoupdate` |

- Dependabot runs on the 1st and the 15th of each month and opens at most one pull request per kind. A
  version is proposed once it is seven days old: a compromised release is usually withdrawn sooner.
  Security updates do not wait for these dates.
- Its commits read `👷 build(deps): …`. Merge a pull request of Dependabot once its checks are green; the
  ruleset of `main` then asks to bring the next one up to date with `main` (the button "Update branch").
- Add or remove a Python package with `uv add <package>` or `uv remove <package>` (`--dev` for a tool): uv
  writes `pyproject.toml` and `uv.lock`. Never edit `uv.lock` by hand.
- CI sets `UV_LOCKED=1`: uv installs exactly the versions of `uv.lock`, and fails when the file no longer
  matches `pyproject.toml` (`uv lock --check` says the same locally).
- `make update` runs the two commands of the table.
- Dependabot proposes no new Python. One comes out each October: move to it in a pull request of its own,
  once the packages and the tools support it, with `uv python pin <version>`. `make check` then fails
  until this guide and `docs/ARCHITECTURE.md` name the new version. uv creates `.venv` again with the new
  Python at the next `uv sync` or `uv run`, and the hooks keep working. `requires-python` and Ruff's
  `target-version` stay at 3.12, the bound of the maintainer's template: raise the two together, and only
  to use a feature of a newer Python.

## 📝 Commit messages

A commit subject is one emoji for the type of the change, then the type with its scope in brackets, then a
short summary in English, in the imperative. The form is that of
[Conventional Commits](https://www.conventionalcommits.org); the `commit-msg` hook checks it.

```text
🐛 fix(en): correct the tag rename example
```

| Emoji | Type | Use it for | Example |
| :---: | --- | --- | --- |
| ✨ | `feat` | new content (commands, chapters, languages), a new rule of a template, a new command or check | `✨ feat(templates): follow the new default .gitignore` |
| 🐛 | `fix` | a wrong command or explanation, a bug in a tool, a broken build | `🐛 fix(pdf): keep code blocks on one page` |
| ⚡ | `perf` | faster or lighter, same result | `⚡ perf(site): build each page once` |
| ♻️ | `refactor` | restructured code, same output | `♻️ refactor(markdown): type the signatures of the lexer` |
| ✅ | `test` | tests only | `✅ test(templates): cover the new rules of the .gitignore template` |
| 📝 | `docs` | the documents of the project, and the guide when it follows a change of the templates | `📝 docs(contributing): list the hooks` |
| 🎨 | `style` | formatting, no change of meaning | `🎨 style(theme): align the custom properties` |
| 👷 | `build`, `ci` | the `Makefile` and the dependencies; the workflows, the hooks and Dependabot | `👷 ci(release): publish a release only after the checks of CI` |
| 🔧 | `chore` | configuration and housekeeping | `🔧 chore(editorconfig): take the template` |
| 🚀 | `chore(release)` | a release commit | `🚀 chore(release): 1.1.1` |
| ⏪ | `revert` | a revert | `⏪ revert(en): restore the former stash example` |

| Scope | What it covers |
| --- | --- |
| `en`, `fr`, `ru`, `ua` | the cheat sheet and the guide in one language; no scope for the same change in the four |
| `guide`, `templates` | `docs/<lang>/gitignore-gitattributes.md`; the two files of `templates/` |
| `pdf`, `site`, `theme`, `social`, `screenshot` | the PDFs, the website, their style sheets and script, the social preview, the picture of the READMEs |
| `tools`, `markdown`, `i18n`, `tests` | the tools of `tools/`, or one of them by its name; the tests |
| `contributing`, `architecture`, `changelog`, `readme`, `security` | the documents of the project |
| `make`, `pre-commit`, `deps`, `pyproject` | the `Makefile`, the hooks, `uv.lock` with the `dev` tools, the settings of `pyproject.toml` |
| `git`, `editorconfig` | the `.gitignore` and `.gitattributes` of the repository; `.editorconfig` |
| `workflows`, `release`, `dependabot`, `rulesets` | the workflows, or one of them by its name; `dependabot.yml`; the rulesets |
| `github` | the issue forms, the template of a pull request, `CODEOWNERS` |

- One topic per commit: several small commits rather than one large one. The same change in the four
  languages is one topic, and goes in one commit.
- One emoji per commit, the same emoji for the same type every time. A breaking change, such as a renamed
  chapter that links point to, adds 💥 after the emoji and `!` after the type: `✨💥 feat(site)!: …`.
- The hook checks the type, the form and the length of the subject (100 characters at most), and that
  the second line is empty. The emoji and the scope are not required by it: `fix: …` from a contributor
  passes. The messages Git writes itself (`Merge …`, `Revert "…"`, `fixup! …`) pass too.
- Published history is never rewritten to change a message.

## 📓 Changelog and releases

[`CHANGELOG.md`](CHANGELOG.md) follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): every pull
request adds its lines under `## [Unreleased]`, in `Added`, `Changed`, `Fixed` or `Removed`.

```bash
make changelog                                   # the format of the file, as the hook checks it
make notes VERSION=1.1.1                         # the section of a version: the notes of its release
```

### Versions

[Semantic Versioning](https://semver.org/), applied to the content:

| Part | Changes when | Example |
| --- | --- | --- |
| major | a restructuring that breaks links, addresses of the website or chapter numbers | a chapter is removed or renamed |
| minor | new commands, chapters or languages | a chapter on worktrees |
| patch | a fix of the content or of the tooling | a corrected command |

A release writes its version in three places: the heading of `CHANGELOG.md`, `version` in `pyproject.toml`,
and `uv.lock`, which repeats it. The documents print the tag of a release build; any other build is marked
`v<last release>-dev+<commit>`, so a draft PDF is never mistaken for a release.

### Make a release

A release is a pull request like any other change, then a tag on its merge commit:

1. On a branch `chore/release-X.Y.Z`: in `CHANGELOG.md`, rename `## [Unreleased]` to
   `## [X.Y.Z] - YYYY-MM-DD`, add a new empty `## [Unreleased]`, and update the links at the bottom.
2. Set `version = "X.Y.Z"` in `pyproject.toml` and run `uv lock`, then commit the three files:
   `🚀 chore(release): X.Y.Z`.
3. Open the pull request and merge it once CI is green.
4. Tag the merge commit on `main` and push the tag:

   ```bash
   git switch main && git pull
   git log -1                                    # the merge commit of the release, and nothing after it
   make release-check VERSION=X.Y.Z              # the version and its notes, committed, on main
   git tag -s vX.Y.Z -m "Git Cheat Sheet X.Y.Z"
   git push origin vX.Y.Z
   ```

5. The *Release* workflow first runs the jobs of *CI* on the tagged commit. When they pass, it builds the
   PDFs, attests their provenance, publishes a GitHub release with the changelog section as notes, and
   starts *Pages*, so that the website prints the new version. The README download links always point to
   the latest release.

A release tag cannot be moved or deleted afterwards ([ruleset](#-branch-and-tag-rules)): run
`make release-check` before `git tag`. It says whether `pyproject.toml` is at that version, whether
`CHANGELOG.md` has its notes, and whether HEAD is a commit of `main`; the *Release* workflow runs it again
before it builds anything. It reads the two files in the folder, and a tag names HEAD: it first refuses
when one of them has a change that is not committed, staged or not. Another file of the folder does not
stop it. A tag on the wrong commit stays, and the fix gets the next patch version. The
same holds when a check of the release run fails: nothing is published, and the next version carries the
fix.

## 🩹 Troubleshooting

A check that fails prints a line that starts with `✗` or `error:`, and `make` ends with a line such as
`make: *** [lint] Error 1`.

### The content and the build

| Symptom | Cause and fix |
| --- | --- |
| `✗ 1 translation problem(s)`, under `block 12 differs` | a translation no longer has the structure of the English file: the lines `expected` and `found` show the block. Make the same change in every language, then `make i18n` |
| `links missing compared to the source`, in `make i18n` | a link of the English file is not in a translation: the links are the same in every language, only their text is translated |
| a line such as `README.md:12 MD012/no-multiple-blanks`, from markdownlint | a rule of [`.markdownlint-cli2.yaml`](.markdownlint-cli2.yaml): the line gives the file, the line number and the rule |
| `✗ CHANGELOG.md: [1.2.0] has no date (## [1.2.0] - YYYY-MM-DD)`, or another line of `make changelog` | `CHANGELOG.md` left the format: a heading is `## [X.Y.Z] - YYYY-MM-DD`, newest first, with its link at the bottom of the file |
| `error: Chrome or Chromium is needed to print PDFs` | no browser was found: install one, or name its program: `CHROME=/path/to/chrome make pdf` |
| The PDFs built locally do not look like the released ones | the fonts: CI installs Inter, JetBrains Mono and Noto Color Emoji; without them the browser takes the fonts of the system |
| `error: … a chapter is not on the page its contents give` | the pages written in the contents moved a chapter: a line of the contents is longer with its page than without it. Keep the room of the page in `.toc li a` (`theme/print.css`) |
| `UnreadableError` while `make pdf` describes a file | Chrome no longer writes a PDF the way [`tools/pdf.py`](tools/pdf.py) reads it: the message says what was expected |
| The cover prints `v1.1.1-dev+abc1234` | expected outside a release: the build is not on the commit of a tag. `CHEATSHEET_VERSION=v1.2.0 make pdf` prints another version |
| a link reported by `make links`, or by the *Links* workflow | the page moved or closed: correct the address in every language. A site that refuses automated requests goes in the `exclude` list of [`.lychee.toml`](.lychee.toml) |

### Python, the hooks and the editor

| Symptom | Cause and fix |
| --- | --- |
| The first `git commit` after `make setup` takes minutes | pre-commit builds the environment of each hook, and downloads Node and Go for two of them: once per machine |
| `Failed` and `files were modified by this hook`, on `git commit` | a hook repaired the file: look at the change (`git diff`), `git add` the file and commit again |
| `✗ '…' does not follow Conventional Commits.`, on `git commit` | the subject has another form than `<type>(<scope>): <subject>` ([Commit messages](#-commit-messages)). Git kept the text: `git commit --edit --file=.git/COMMIT_EDITMSG` opens it again |
| `✗ abc1234: '…' does not follow Conventional Commits.`, in the Lint job or from `make commits` | a commit of the branch has a subject out of the convention: correct it with `git commit --amend` (the last one) or `git rebase -i origin/main` (an older one), then `git push --force-with-lease` |
| Ruff lists a problem | `uv run ruff check --fix` repairs what is safe, `uv run ruff format` the formatting; the rest is corrected by hand |
| `actionlint … Failed`, on `git commit` | a mistake in a workflow: each message gives the file, the line and the column, and ends with its rule in brackets (`[expression]`, `[job-needs]`, `[shellcheck]`). A code such as `SC2086` is a rule of shellcheck: `https://www.shellcheck.net/wiki/SC2086` explains it |
| `zizmor … Failed`, on `git commit` | a security finding in a workflow, `dependabot.yml` or `.pre-commit-config.yaml`: the message gives the rule in brackets, the line, and a link to the page of the rule. Fix it, or accept it with `# zizmor: ignore[<rule>]` and the reason, on the line it points to |
| ``error: The lockfile at `uv.lock` needs to be updated``, in CI | `pyproject.toml` changed without `uv.lock`: run `uv lock` and commit both files |
| The Tab key inserts the wrong indentation | the editor does not read [`.editorconfig`](.editorconfig): in VS Code, install the EditorConfig extension ([Editor settings](#editor-settings)) |
| `ModuleNotFoundError`, or import errors that make no sense | the environment is out of date or damaged: `uv sync`; if that is not enough, [rebuild it](#rebuilding-the-environment) |

### GitHub

| Symptom | Cause and fix |
| --- | --- |
| `git push` is refused: `GH013: Repository rule violations found for refs/heads/main` | `main` only changes through a pull request ([Branch and tag rules](#-branch-and-tag-rules)). `git switch -c <branch>` takes the commits along; push that branch and open the pull request |
| `git push` is refused, and the message names a secret with its `commit` and its `path` | push protection found a token or a key in the commits ([Security settings](#-security-settings)); nothing reached GitHub. Remove it from the file, then `git commit --amend --all` when it is in the last commit, and push again |
| A pull request waits on `CI`: "Expected — Waiting for status to be reported" | no job named `CI` reported: `ci.yml` did not run on the pull request (a `paths` filter under `pull_request`), or the job was renamed. `uv run pytest -k rulesets` names the problem |
| `make test` fails: `… is pinned to 'v8', not to a commit hash` | an action was added or updated by tag: write its commit hash and keep the version in a comment. `gh api repos/<owner>/<action>/commits/<tag> --jq .sha` gives the hash |
| A pull request cannot be merged: "This branch is out-of-date with the base branch" | `main` received a commit after the branch was created: `gh pr update-branch`, or the button **Update branch**, then wait for `CI` again. With several pull requests of Dependabot open, merge one, update the next, and so on |
| A pull request cannot be merged: "Commits must have verified signatures" | a commit of the branch is not signed, or GitHub does not know its key ([Signed commits](#signed-commits)): sign the commits again (`git rebase --exec 'git commit --amend --no-edit -S' main`, then `git push --force-with-lease`). "Squash and merge" does not help, the rule reads the commits of the branch; the owner can merge with the bypass |
| `make release-check` answers `✗ pyproject.toml or CHANGELOG.md has changes that are not committed` | the target reads the two files in the folder, and a tag names HEAD: the version it would accept is not in a commit yet. Commit them on the branch of the release, merge it, then run the target again on `main` |
| After a tag, **Publish the release** is skipped | a job of CI failed on the tagged commit, and nothing was published. The tag stays: correct `main` through a pull request and release the next patch version |
| **Publish the release** failed: the tag is on GitHub, without a release | after a network error, **Re-run failed jobs** is enough. A mistake in the workflow cannot be corrected for that tag, whose run reads the workflow of its own commit: release the next patch version |
| The website still prints the former version after a release | the *Pages* run that the release starts failed or is still running: see the **Actions** tab, or start it again with `gh workflow run pages.yml --ref main` |
| The link check no longer runs on Mondays | GitHub pauses a scheduled workflow after 60 days without activity in the repository: switch it on again in the **Actions** tab, or with `gh workflow enable links.yml` |
| A shared link of the repository still shows the former preview | the site keeps its own copy for days; some offer a tool that reads the page again (the Post Inspector of LinkedIn, `@WebpageBot` on Telegram) |

### Rebuilding the environment

`.venv/` holds nothing of yours: uv creates it again from `uv.lock`, with the same versions.

```bash
rm -rf .venv                                     # 1. delete the environment
uv sync                                          # 2. create it again from uv.lock
```

The hooks keep working: `make setup` installed them for `.venv/bin/python`, which `uv sync` puts back.

In a folder synced by a cloud service (iCloud Drive, Dropbox, OneDrive), the thousands of files of `.venv`
are synced too, and that can damage it. Keep the environment outside and leave a link named `.venv` in the
repository; uv, the hooks and every `make` command follow the link:

```bash
rm -rf .venv                                     # 1. delete the environment in the repository
uv venv ~/.venvs/git-cheat-sheet                 # 2. create a new one outside the synced folder
ln -s ~/.venvs/git-cheat-sheet .venv             # 3. leave a link to it in the repository
uv sync                                          # 4. install the packages into it
```

With iCloud Drive, a folder whose name ends in `.nosync` is not synced: `uv venv .venv.nosync`, then
`ln -s .venv.nosync .venv`, keeps the environment in the folder of the repository (`.gitignore` lists both
names).
