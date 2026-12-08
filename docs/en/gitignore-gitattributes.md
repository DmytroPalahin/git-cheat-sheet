**English** · [Français](../fr/gitignore-gitattributes.md) · [Русский](../ru/gitignore-gitattributes.md) · [Українська](../uk/gitignore-gitattributes.md)

# 🙈 .gitignore & .gitattributes: the complete guide

[← Back to the cheat sheet](../../README.md)

<!-- start:content -->

## 🚀 Quick start

The repository ships two commented templates: [`default.gitignore`](../../templates/default.gitignore) and
[`default.gitattributes`](../../templates/default.gitattributes). To use them in a project:

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
git add .gitignore .gitattributes                # stage both files
git add --renormalize .                          # apply the line-ending rules to tracked files
git commit -m "chore: add .gitignore and .gitattributes"
```

Then delete the blocks of languages and tools you do not use: a shorter file is easier to review.

## 🙈 How .gitignore works

A `.gitignore` file lists patterns of **untracked** files that Git must not offer to add. It changes nothing
for files that are already tracked.

### 📍 Where ignore rules come from

From the highest to the lowest priority:

| Source | Shared | Typical content |
| --- | --- | --- |
| `.gitignore` in the file's directory, then in each parent up to the root | ✅ committed | build outputs, dependencies, secrets of the project |
| `.git/info/exclude` | ❌ this clone only | personal scratch files in one repository |
| `core.excludesFile`, by default `~/.config/git/ignore` | ❌ all your repositories | OS and editor files |

Inside one file, the **last** matching pattern wins. A `.gitignore` in a subdirectory only applies to that
directory and below.

### 📐 Pattern syntax

| Pattern | Rule | Matches |
| --- | --- | --- |
| `# text` | a comment | — |
| `\#name`, `\!name` | escape a leading `#` or `!` | `#name`, `!name` |
| `name` | no slash: matched at any depth | `name`, `a/b/name` |
| `name/` | trailing slash: directories only | the directory `name`, not a file `name` |
| `/name` | leading slash: relative to the `.gitignore` | `name` next to the `.gitignore` only |
| `a/name` | slash inside: relative to the `.gitignore` | `a/name` only |
| `*` | any characters except `/` | `*.log` |
| `?` | one character except `/` | `file?.txt` |
| `[a-z]`, `[!a-z]` | one character in, or not in, a set | `v[0-9].txt` |
| `**/name` | in any directory | `name`, `a/b/name` |
| `name/**` | everything inside | `name/a`, `name/a/b` |
| `a/**/b` | zero or more directories in between | `a/b`, `a/x/y/b` |
| `!pattern` | negation: re-include what an earlier pattern ignored | — |

Trailing spaces are ignored unless they are escaped with a backslash.

### 🪤 Pitfalls

1. **Tracked files stay tracked.** Adding a pattern does not remove a file from the repository; run
   `git rm --cached <file>` and commit.
2. **A file inside an ignored directory cannot be re-included.** With `logs/` and `!logs/keep.txt`,
   `keep.txt` stays ignored because Git never looks inside `logs/`. Ignore the content instead:
   `logs/*` then `!logs/keep.txt`.
3. **Case sensitivity follows `core.ignoreCase`**, which is `true` on the default macOS and Windows file
   systems and `false` on Linux.
4. **Git does not track empty directories.** The convention is an empty `.gitkeep` file inside them; the
   name means nothing to Git itself.
5. **`.gitignore` does not protect secrets that are already committed.** Rotate them, then clean the
   history (see *Rewrite history* in the cheat sheet).

### 🔍 Debugging

```bash
git check-ignore -v <path>                       # the rule, file and line that ignore a path
git check-ignore -v --no-index <path>            # ... even if the path is tracked
git status --ignored                             # list ignored files with the status
git ls-files --others --ignored --exclude-standard  # every ignored file
git rm -r --cached . && git add .                # re-apply the rules to tracked files, review before committing
```

## 📦 The default .gitignore template

[`templates/default.gitignore`](../../templates/default.gitignore) is organized in blocks, each with a
`# ---- name ----` header. The table groups related blocks under their names in the file:

| Blocks | Ignores | Notes |
| --- | --- | --- |
| local configuration | `conf/**/local/**`, `conf/**/*credentials*` | local settings and credentials, Kedro style; `.gitkeep` stays |
| directories | the content of `data/`, of every `logs/` and of `creds/` | the folder structure and `.gitkeep` files stay versioned |
| github | nothing | `.github/` is commented out: workflows must be committed |
| IDE settings, vim, emacs, pycharm, vscode | JetBrains, VS Code, Eclipse, Sublime Text, Vim and Emacs files | delete a line if your team shares those settings |
| macOS, windows, linux | operating system metadata, Windows installer packages | `Icon[^[:alnum:]]` matches the macOS `Icon\r` file |
| databases | SQLite databases with their journal, write-ahead log and shared-memory files, DuckDB databases | `*.db` also matches the Windows `Thumbs.db` |
| c extensions, cmake build trees, coverage and fuzzing by-products, flex | objects, libraries, CMake build trees, coverage and fuzzing artefacts, generated scanners | |
| python / uv, packaging, pyinstaller, installer logs, unit test / coverage reports, mypy / pytest caches, pyre | bytecode, packaging, PyInstaller, coverage, type checkers | `lib/` is commented out on purpose |
| translations, django, flask, scrapy, sphinx, pybuilder, jupyter notebook, ipython, celery, sageMath, mkdocs, kedro-viz | by-products of Python frameworks and tools | `notebooks/**` is commented out: notebooks stay versioned |
| pyenv, environments | `.env`, `.env.*`, virtual environments, conda, PDM, pixi | `.env.example` stays versioned as documentation; `.python-version` is commented out |
| extensions, next.js, vercel, dependencies and build cache, test results, typescript, debug | `node_modules`, caches, framework outputs, test results, debug logs | lockfiles stay versioned |
| latex | auxiliary files of LaTeX, BibTeX, Beamer, minted and glossaries | the PDF itself is not ignored |
| temp, link checker cache, other, archives | temporary files, backups, logs, patch leftovers, `tmp/`, archives, `screen` logs, the lychee cache | |
| vendored dependencies (go, php, ruby) | `vendor/` | delete the line if the project commits its dependencies |
| private documents, generated documentation | `/references/`, `/docs/api/` | |
| airflow, data / ml tooling | Airflow's local configuration, experiments, model weights, W&B, Lightning, CatBoost, DVC cache, Spark, dbt, Databricks | keep large artefacts in DVC, Git LFS or object storage; the Hydra lines are commented out |
| java | classes, archives, Gradle and Maven by-products | |
| julia | `Manifest.toml` | `Project.toml` stays versioned |
| r | session files of R (`.Rhistory`, `.RData`, `.Rproj.user/`), `.Renviron`, `.httr-oauth` | the last two may hold tokens and passwords |
| secrets and credentials | keys, certificates, `.netrc`, `.pypirc`, cloud credentials, Google OAuth client files and tokens, Kubernetes cluster credentials, Streamlit secrets, `.envrc` | `*.key` also matches Keynote files |
| terraform / IaC | CLI configuration, state, plans, variable files, CDK, SAM and Serverless outputs | `.terraform.lock.hcl` stays versioned |
| docker / local services | compose overrides, local database volumes, Redis dumps | |
| ai assistants | local state of Claude Code and Aider, the worktrees and the agent memory of Claude Code | shared `CLAUDE.md` and `.claude/settings.json` stay versioned |
| lockfiles | nothing | a reminder that lockfiles are committed |
| .gitkeep | `!.gitkeep` | must stay the last rule |

A block keeps the rules of the tool it comes from, but some of them apply to every project: `*.db` in
*databases* also ignores the Windows `Thumbs.db`, `*.gz` in *latex* and `*.tgz` in *temp* every archive of
that format. When a file is ignored unexpectedly, `git check-ignore -v <path>` shows the line responsible:
the header of the template lists this command and two more.

### 📁 Data, logs and credentials folders

The *directories* block keeps the shape of a project without its heavy or sensitive content:

```text
data/
├── .gitkeep            versioned
├── raw/
│   ├── .gitkeep        versioned
│   └── sales.csv       ignored
└── processed/
    └── features.parquet  ignored
```

`data/**` ignores everything below `data/`, `!data/**/` re-includes the subdirectories so that Git can look
inside them, and the final `!.gitkeep` re-includes the placeholder files.

### 🔐 Secrets

The template ignores the usual secret files, but a `.gitignore` is a safety net, not a security control:

- keep real values in `.env` (ignored) and document the variables in `.env.example` (versioned);
- enable secret scanning and push protection on GitHub;
- if a secret was pushed, revoke it first, then clean the history.

## 🧬 How .gitattributes works

A `.gitattributes` file assigns **attributes** to paths. Each line is a pattern followed by attributes:

```gitattributes
*.sh      text eol=lf
*.png     binary
*.lock    -diff
docs/**   linguist-documentation
```

| Form | State |
| --- | --- |
| `text` | set |
| `-text` | unset |
| `text=auto`, `eol=lf` | set to a value |
| `!text` | unspecified, as if no earlier line had set it |

Patterns follow the `.gitignore` rules with two differences: negative patterns (`!pattern`) are not allowed,
and a pattern that matches a directory does not apply to the files inside it (use `dir/**`). When several
lines match a file, the **later** line wins for each attribute.

### 🔚 Line endings

Windows ends lines with CRLF, macOS and Linux with LF. Mixed endings produce whole-file diffs and break shell
scripts. `core.autocrlf` is a per-user setting; `.gitattributes` is committed, so it applies to everyone.

| Attribute | Effect |
| --- | --- |
| `text=auto` | Git detects text files and stores them with LF in the repository |
| `text` | always treat as text, even if the content looks unusual |
| `eol=lf` | check out with LF on every operating system |
| `eol=crlf` | check out with CRLF, e.g. for `.bat`, `.cmd`, `.ps1` |
| `-text` | never convert line endings |
| `binary` | shorthand for `-text -diff -merge` |

The template starts with `* text=auto eol=lf`: LF in the repository **and** in every working tree. To check
files out with native endings (CRLF on Windows), write `* text=auto` instead.

### 🧱 Binary files

`binary` stops Git from converting, diffing and merging a file: `git diff` only says that it changed, and a
merge keeps your version and reports a conflict. Mark every format that is not text, as the template does for
images, documents, archives, fonts, media, data and model files, databases and compiled files.

### 🔍 Diff drivers

`diff=<language>` makes the hunk headers of `git diff` name the enclosing function or class:

```text
@@ -12,7 +12,7 @@ def parse_config(path):
```

Git has built-in drivers for `bash`, `bibtex`, `cpp`, `csharp`, `css`, `elixir`, `golang`, `html`, `ini`,
`java`, `kotlin`, `markdown`, `perl`, `php`, `python`, `r`, `ruby`, `rust`, `swift`, `tex` and a few more.
`ini` needs Git 2.50 and `r` Git 2.51; an older Git shows the usual diff. `-diff` turns diffs off, which suits
minified files and source maps.

### 🔀 Merge strategies

`merge=union` keeps the lines of both sides instead of stopping with a conflict. It suits append-only files
such as a `CHANGELOG.md`, but check the order of the entries after the merge.

### 📊 GitHub Linguist

GitHub reads `.gitattributes` to compute the language bar and to render pull requests:

| Attribute | Effect on GitHub |
| --- | --- |
| `linguist-generated` | diff collapsed in pull requests, not counted in the language bar |
| `linguist-vendored` | third-party code, not counted |
| `linguist-documentation` | documentation, not counted |
| `linguist-detectable=false` | never counted |
| `linguist-language=<name>` | force the language of a file |

Linguist already treats `docs/` and the `README`, `CHANGELOG`, `CONTRIBUTING` and `LICENSE` files as
documentation, and documentation is never counted, even when it is marked `linguist-detectable`. In a
repository whose product is Markdown, like this cheat sheet, `/README*.md linguist-documentation=false` puts
the README files of the root back into the bar; the leading slash keeps a `docs/README.md` out.

### 📤 Source archives

`export-ignore` leaves a path out of `git archive` and of the source archives that GitHub offers for download
and attaches to releases: a good place for `.github/`, tests and development configuration.

### 🐘 Git LFS

Large binary files bloat the history forever. [Git LFS](https://git-lfs.com) stores them outside the
repository and keeps small pointers in Git:

```bash
git lfs install                                  # once per machine
git lfs track "*.psd"                            # writes the rule into .gitattributes
git add .gitattributes <file>.psd                # commit the rule with the file
git lfs migrate import --include="*.psd"         # move files already in the history (rewrites it)
```

## 📦 The default .gitattributes template

[`templates/default.gitattributes`](../../templates/default.gitattributes) contains:

| Block | What it does |
| --- | --- |
| line endings | `* text=auto eol=lf`: LF in the repository and on checkout, everywhere |
| windows scripts | `.bat`, `.cmd` and `.ps1` checked out with CRLF |
| shell and build files | LF forced even if the default changes; `diff=bash` for shell scripts |
| source code | `text` plus the language's diff driver; `.ts` is left out on purpose (MPEG transport streams) |
| documents | Markdown, reStructuredText, plain text, LaTeX and BibTeX |
| data and configuration | JSON, YAML, TOML, INI, XML, CSV, SQL normalized to LF |
| lock files and generated files | `linguist-generated`: collapsed in pull requests |
| minified files and source maps | `-diff`: a single huge line is not worth diffing |
| binary files | images, documents, archives, fonts, audio and video, data and models, databases, compiled files |
| github language bar | vendored code, documentation and helper scripts left out of the statistics; commented lines count Markdown and the README files |
| optional | Git LFS, nbstripout, nbdime, union merge, VBA projects, files kept in UTF-16, `export-ignore`, `export-subst`: commented out, they need extra setup or change how Git behaves |

## 🔄 Adopt the templates in an existing repository

Do it in a dedicated branch and pull request, so that the normalization commit contains nothing else:

```bash
git switch -c chore/git-attributes               # a branch for this change only
cp <path-to>/default.gitattributes .gitattributes  # add the rules
git add --renormalize .                          # restage tracked files with the new rules
git status                                       # the files whose line endings change
git commit -m "chore: normalize line endings"    # one commit, easy to review and to skip in blame
git ls-files --eol                               # check: i/lf for text, -text for binary files
```

Add the hash of that commit to `.git-blame-ignore-revs` so that `git blame` and GitHub skip it.

> [!WARNING]
> If a teammate's clone still shows line-ending changes after pulling, they can rebuild their working tree
> from the repository: commit or stash any work first, then run `git rm -r --cached . && git reset --hard`.

## ✅ Checklist

- `.gitignore` covers the build outputs, dependencies and secrets of your stack, and nothing more.
- OS and editor files live in your global ignore file, not in every project.
- `.env` is ignored and `.env.example` is versioned.
- `.gitattributes` starts with `* text=auto eol=lf` and the repository was renormalized once.
- Binary formats are marked `binary` or tracked with Git LFS.
- Lockfiles are versioned and marked `linguist-generated`.
- Surprises are explained with `git check-ignore -v <path>` and `git check-attr -a -- <path>`.

<!-- end:content -->
