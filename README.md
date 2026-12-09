<div align="center">

**English** · [Français](README.fr.md) · [Русский](README.ru.md) · [Українська](README.uk.md)

# 📋 Git Cheat Sheet

**A modern, field-tested Git reference — from the first commit to history surgery.**

[![CI](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/DmytroPalahin/git-cheat-sheet?sort=semver&display_name=tag&color=F05032)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-FE5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org)
[![Keep a Changelog](https://img.shields.io/badge/changelog-Keep%20a%20Changelog-E05735)](CHANGELOG.md)

[![Git 2.56](https://img.shields.io/badge/verified%20with-Git%202.56-F05032?logo=git&logoColor=white)](https://git-scm.com/docs)
[![Languages](https://img.shields.io/badge/languages-EN%20·%20FR%20·%20RU%20·%20UK-0A66C2)](#-git-cheat-sheet)
[![PDF](https://img.shields.io/badge/PDF-download-B30B00?logo=adobeacrobatreader&logoColor=white)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![Website](https://img.shields.io/badge/website-GitHub%20Pages-222?logo=github&logoColor=white)](https://dmytropalahin.github.io/git-cheat-sheet/)

<p>
  <a href="https://dmytropalahin.github.io/git-cheat-sheet/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot/website-dark.png">
      <img src="docs/screenshot/website-light.png" alt="The website of the cheat sheet in a wide window and in a narrow one: the contents, a chapter and its commands, each with its description">
    </picture>
  </a>
</p>

📥 **Download a PDF, or read on the website:**

| Language | 📄 PDF | 🌐 Website |
| :--- | :--- | :--- |
| English | [`git-cheat-sheet-en.pdf`][pdf-en] | [dmytropalahin.github.io/git-cheat-sheet/][site-en] |
| Français | [`git-cheat-sheet-fr.pdf`][pdf-fr] | [dmytropalahin.github.io/git-cheat-sheet/fr/][site-fr] |
| Русский | [`git-cheat-sheet-ru.pdf`][pdf-ru] | [dmytropalahin.github.io/git-cheat-sheet/ru/][site-ru] |
| Українська | [`git-cheat-sheet-uk.pdf`][pdf-uk] | [dmytropalahin.github.io/git-cheat-sheet/uk/][site-uk] |

[pdf-en]: https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest/download/git-cheat-sheet-en.pdf
[pdf-fr]: https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest/download/git-cheat-sheet-fr.pdf
[pdf-ru]: https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest/download/git-cheat-sheet-ru.pdf
[pdf-uk]: https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest/download/git-cheat-sheet-uk.pdf
[site-en]: https://dmytropalahin.github.io/git-cheat-sheet/
[site-fr]: https://dmytropalahin.github.io/git-cheat-sheet/fr/
[site-ru]: https://dmytropalahin.github.io/git-cheat-sheet/ru/
[site-uk]: https://dmytropalahin.github.io/git-cheat-sheet/uk/

</div>

---

## 📖 Contents

1. [Core concepts](#-core-concepts)
2. [Setup & configuration](#-setup--configuration)
3. [Create or clone a repository](#-create-or-clone-a-repository)
4. [Stage & commit](#-stage--commit)
5. [Compare changes](#-compare-changes)
6. [Browse history](#-browse-history)
7. [Referring to commits](#-referring-to-commits)
8. [Branches](#-branches)
9. [Merge, rebase & cherry-pick](#-merge-rebase--cherry-pick)
10. [Remotes & synchronization](#-remotes--synchronization)
11. [Undo & recover](#-undo--recover)
12. [Stash](#-stash)
13. [Tags & releases](#-tags--releases)
14. [Rewrite history](#-rewrite-history)
15. [Find bugs](#-find-bugs)
16. [Power tools](#-power-tools)
17. [.gitignore & .gitattributes](#-gitignore--gitattributes)
18. [GitHub & GitHub CLI](#-github--github-cli)
19. [Workflows & best practices](#-workflows--best-practices)
20. [Under the hood](#-under-the-hood)
21. [Resources](#-resources)

> [!TIP]
> Placeholders are written as `<branch>`, `<commit>`, `<file>`: replace them, brackets included.
> Every command was checked against **Git 2.56**; features that need a recent Git say so.

<!-- start:content -->

## 🧠 Core concepts

Git is a **distributed version control system**: every clone holds the full history, so almost every command
works offline and is fast. **GitHub**, GitLab and Bitbucket host a shared copy (a *remote*) and add
collaboration on top: pull requests, reviews, CI, issues.

A change travels through four places:

```text
 working tree ──git add──▶ index (staging) ──git commit──▶ local repository ──git push──▶ remote
      ◀──git restore──         ◀──git restore --staged──         ◀────────git fetch / git pull────────
```

| Term | Meaning |
| --- | --- |
| **Working tree** | The files you edit on disk. |
| **Index** (staging area) | The snapshot you are preparing for the next commit. |
| **Commit** | An immutable snapshot with author, date, message and parent(s), named by its hash. |
| **Branch** | A movable pointer to a commit; it moves forward with each new commit. |
| **HEAD** | What you have checked out: usually a branch, sometimes a bare commit (*detached HEAD*). |
| **Remote** | Another copy of the repository, usually called `origin`. |
| **Remote-tracking branch** | Your local, read-only record of a remote branch, e.g. `origin/main`. |
| **Upstream** | The remote branch a local branch is linked to, used by `git pull` and `git push`. |
| **Fast-forward** | Integrating by simply moving a branch pointer ahead, without a merge commit. |

## 🔧 Setup & configuration

### 🆘 Get help

```bash
git --version                                    # installed Git version
git help <command>                               # full manual page of a command
git <command> -h                                 # short usage summary
git help -g                                      # list the conceptual guides
```

### 🆔 Identity

```bash
git config --global user.name "Your Name"        # name recorded in your commits
git config --global user.email "you@example.com" # email recorded in your commits
```

### 📁 Configuration levels

| Level | Option | File | Applies to |
| --- | --- | --- | --- |
| System | `--system` | `/etc/gitconfig` | every user of the machine |
| Global | `--global` | `~/.gitconfig` or `~/.config/git/config` | all your repositories |
| Local | `--local` (default) | `.git/config` | one repository |

The most specific level wins: local overrides global, global overrides system.

```bash
git config list --show-origin --show-scope       # every setting and the file it comes from
git config get user.email                        # read a value (Git ≥ 2.46)
git config set --global core.editor "code --wait"  # write a value (Git ≥ 2.46)
git config unset --global core.editor            # remove a value (Git ≥ 2.46)
git config edit --global                         # open the global config in your editor
```

> [!NOTE]
> Before Git 2.46 the same operations were `git config --list`, `git config --get`, `git config <key> <value>`
> and `git config --unset`. They still work.

### ✨ Recommended defaults

```bash
git config --global init.defaultBranch main      # new repositories start on main
git config --global pull.rebase true             # git pull rebases instead of creating merge commits
git config --global push.autoSetupRemote true    # the first git push creates the upstream branch
git config --global push.followTags true         # push annotated tags together with their commits
git config --global fetch.prune true             # forget remote branches deleted on the server
git config --global rebase.autoStash true        # stash and restore local changes around a rebase
git config --global rebase.updateRefs true       # move stacked branches during a rebase
git config --global merge.conflictStyle zdiff3   # show the common ancestor inside conflicts
git config --global diff.algorithm histogram     # more readable diffs
git config --global rerere.enabled true          # reuse recorded conflict resolutions
git config --global branch.sort -committerdate   # most recently updated branches first
git config --global tag.sort version:refname     # v1.10 sorts after v1.9
git config --global help.autocorrect prompt      # offer to run the corrected command on a typo
git config --global commit.verbose true          # show the diff while you write the message
```

### 🔑 Authentication

```bash
ssh-keygen -t ed25519 -C "you@example.com"       # create an SSH key pair
ssh -T git@github.com                            # test the SSH connection to GitHub
git config --global credential.helper osxkeychain  # macOS: store HTTPS credentials in the Keychain
git config --global credential.helper manager    # Windows/Linux: Git Credential Manager
gh auth login                                    # GitHub CLI: sign in and configure Git
```

### 🔐 Sign your commits

```bash
git config --global gpg.format ssh               # sign with your SSH key instead of GPG
git config --global user.signingKey ~/.ssh/id_ed25519.pub  # the key used to sign
git config --global commit.gpgSign true          # sign every commit
git config --global tag.gpgSign true             # sign every annotated tag
git log --show-signature -1                      # check the signature of the last commit
```

Add the same public key to GitHub as a **signing key** to get the *Verified* badge. Local verification needs
`gpg.ssh.allowedSignersFile`.

### ⚡ Aliases

```bash
git config --global alias.st "status -sb"        # git st
git config --global alias.lg "log --graph --oneline --decorate --all"  # git lg
git config --global alias.last "log -1 HEAD --stat"  # git last
git config --global alias.unstage "restore --staged"  # git unstage <file>
git config --global alias.amend "commit --amend --no-edit"  # git amend
git config --global alias.undo "reset --soft HEAD~1"  # git undo
```

## 🏁 Create or clone a repository

```bash
git init                                         # turn the current directory into a repository
git init -b main <directory>                     # new repository whose first branch is main
git clone <url>                                  # copy a remote repository with its full history
git clone <url> <directory>                      # ... into a directory with another name
git clone --branch <branch> <url>                # check out a given branch (or tag) after cloning
git clone --depth 1 <url>                        # shallow clone: the latest snapshot only
git clone --filter=blob:none <url>               # partial clone: history now, file contents on demand
git clone --recurse-submodules <url>             # clone together with all submodules
```

### 🚀 Publish a new local project

```bash
git init -b main                                 # create the repository
git add .                                        # stage every file
git commit -m "feat: initial commit"             # first commit
git remote add origin git@github.com:<user>/<repo>.git  # link the empty GitHub repository
git push -u origin main                          # push and set the upstream
```

Or, with the GitHub CLI, create the GitHub repository and push in one step:
`gh repo create <name> --private --source=. --push`.

> [!TIP]
> **HTTPS** URLs (`https://github.com/<user>/<repo>.git`) work everywhere with a token or a credential manager.
> **SSH** URLs (`git@github.com:<user>/<repo>.git`) use your SSH key and never ask for a password.

## 📸 Stage & commit

```bash
git status                                       # changed, staged and untracked files, current branch
git status -sb                                   # short format with branch and ahead/behind counts
git add <file>                                   # stage a file
git add .                                        # stage all changes in the current directory
git add -A                                       # stage all changes in the repository, deletions included
git add -u                                       # stage modified and deleted tracked files only
git add -p                                       # choose the hunks to stage interactively
git add -N <file>                                # intent to add: a new file shows up in git diff
git add -f <file>                                # stage a file even though it is ignored
git commit -m "<message>"                        # commit the staged snapshot
git commit                                       # write the message in your editor
git commit -am "<message>"                       # stage tracked files and commit in one step
git commit --amend                               # rewrite the last commit (message and/or content)
git commit --amend --no-edit                     # add the staged changes to the last commit
git commit --allow-empty -m "<message>"          # commit without changes, e.g. to trigger CI
```

### 🚚 Remove and move files

```bash
git rm <file>                                    # delete a file and stage the deletion
git rm --cached <file>                           # stop tracking a file but keep it on disk
git rm -r --cached <directory>                   # ... the same for a directory
git mv <old-path> <new-path>                     # rename or move a file and stage the change
```

### 📝 Write good commit messages

```text
feat(auth): add sign-in with SSH keys

Explain what changed and why, not how. Wrap the body at 72 characters
and keep the subject under about 50, in the imperative mood.

Closes #42
```

[Conventional Commits](https://www.conventionalcommits.org) give the subject a machine-readable shape,
`<type>(<scope>): <description>`, which drives changelogs and semantic versions:

| Type | Use it for | Gitmoji (optional) |
| --- | --- | --- |
| `feat` | a new feature | ✨ |
| `fix` | a bug fix | 🐛 |
| `docs` | documentation only | 📝 |
| `style` | formatting, no change of logic | 🎨 |
| `refactor` | restructured code, same behavior | ♻️ |
| `perf` | faster or lighter, same behavior | ⚡ |
| `test` | tests only | ✅ |
| `build` / `ci` | build system, pipelines, dependencies | 👷 |
| `chore` | maintenance and housekeeping | 🔧 |
| `revert` | reverting a previous commit | ⏪ |

A `!` after the type (`feat!:`) or a `BREAKING CHANGE:` footer marks a breaking change.

## 🔍 Compare changes

```bash
git diff                                         # working tree vs index: what is not staged yet
git diff --staged                                # index vs last commit: what will be committed
git diff HEAD                                    # working tree vs last commit: everything
git diff <commit> <commit>                       # between two commits
git diff <branch-a>..<branch-b>                  # between the tips of two branches
git diff <branch-a>...<branch-b>                 # what branch-b changed since it forked from branch-a
git diff -- <file>                               # limit the diff to a path
git diff --stat                                  # summary: files and number of changed lines
git diff --name-only                             # names of the changed files only
git diff --word-diff                             # highlight changed words instead of lines
git diff --check                                 # flag whitespace errors and conflict markers
git difftool                                     # open the diff in a graphical tool
```

## 📜 Browse history

```bash
git log                                          # history of the current branch
git log --oneline                                # one line per commit
git log --oneline --graph --all                  # graph of every branch
git log -n 5                                     # the last 5 commits
git log --stat                                   # files changed by each commit
git log -p -- <file>                             # history of a file, with diffs
git log --follow -- <file>                       # history of a file across renames
git log --author="<name>"                        # commits by an author
git log --since="2 weeks ago" --until="yesterday"  # commits in a time window
git log --grep="<text>"                          # commits whose message contains the text
git log -S "<string>"                            # commits that added or removed the string (pickaxe)
git log -G "<regex>"                             # commits whose diff matches the regex
git log -L <start>,<end>:<file>                  # history of a range of lines
git log -L :<function>:<file>                    # history of a function
git log main..<branch>                           # commits on the branch that are not on main
git log --first-parent main                      # the main line only: each merge is one step
git log --pretty=format:"%h %an %ar %s"          # custom format: hash, author, date, subject
git show <commit>                                # metadata and diff of a commit
git show <commit>:<file>                         # a file as it was in that commit
git shortlog -sn                                 # number of commits per author
git describe --tags                              # nearest tag, e.g. v1.2.0-3-gabc1234
```

### 🔎 Who changed what

```bash
git blame <file>                                 # last commit that touched each line
git blame -L 10,30 <file>                        # only lines 10 to 30
git blame -w -C -C -C <file>                     # ignore whitespace, follow moved and copied code
git blame --ignore-revs-file .git-blame-ignore-revs <file>  # skip formatting-only commits
git last-modified                                # last commit for each file (experimental)
```

> [!TIP]
> GitHub also reads `.git-blame-ignore-revs` from the repository root, so mass reformatting commits
> stop hiding the real authors in the web blame view.

## 🎯 Referring to commits

| Syntax | Means |
| --- | --- |
| `HEAD` | the commit you have checked out |
| `HEAD~1`, `HEAD~3` | the parent, the great-grandparent (first parents) |
| `HEAD^2` | the second parent of a merge commit |
| `<branch>@{upstream}`, `@{u}` | the upstream of a branch, of the current one |
| `@{-1}` | the branch you were on before |
| `HEAD@{2}` | where HEAD was two moves ago (from the reflog) |
| `main@{yesterday}` | where main was yesterday in this clone |
| `A..B` | commits reachable from B but not from A |
| `A...B` | commits on either side but not on both |
| `<tag>^{}` | the commit an annotated tag points to |
| `:/<text>` | the newest commit whose message matches the text |
| `<commit>:<path>` | a file or directory as stored in a commit |

## 🌿 Branches

```bash
git branch                                       # list local branches
git branch -a                                    # local and remote-tracking branches
git branch -vv                                   # last commit, upstream and ahead/behind of each branch
git branch --show-current                        # name of the current branch
git branch <branch>                              # create a branch (without switching)
git switch <branch>                              # switch to a branch
git switch -c <branch>                           # create a branch and switch to it
git switch -c <branch> origin/<branch>           # local branch from a remote branch
git switch -                                     # back to the previous branch
git switch --detach <commit>                     # look at a commit (detached HEAD)
git branch -m <new-name>                         # rename the current branch
git branch -m <old-name> <new-name>              # rename another branch
git branch -d <branch>                           # delete a merged branch
git branch -D <branch>                           # force-delete a branch, unmerged commits included
git branch --merged main                         # branches already merged into main
git branch --no-merged main                      # branches with work not yet in main
git branch -u origin/<branch>                    # set the upstream of the current branch
git branch --delete-merged 'origin/*' --dry-run  # local branches whose work is already on their upstream (Git ≥ 2.56)
```

> [!NOTE]
> `git switch <branch>` also creates a local branch when exactly one remote has a branch with that name.

### 🧭 From `checkout` to `switch` and `restore`

`git checkout` does two unrelated jobs, so Git 2.23 split it into two clearer commands:

| Classic | Modern |
| --- | --- |
| `git checkout <branch>` | `git switch <branch>` |
| `git checkout -b <branch>` | `git switch -c <branch>` |
| `git checkout <commit>` | `git switch --detach <commit>` |
| `git checkout -- <file>` | `git restore <file>` |
| `git checkout <commit> -- <file>` | `git restore --source=<commit> <file>` |
| `git reset HEAD <file>` | `git restore --staged <file>` |

### 🔄 Rename a branch locally and on the remote

```bash
git branch -m <old-name> <new-name>              # rename locally
git push -u origin <new-name>                    # publish the new name and track it
git push origin --delete <old-name>              # delete the old name on the remote
```

> [!TIP]
> On GitHub, renaming the branch in *Settings → Branches* also retargets open pull requests and redirects
> the old name.

## 🔀 Merge, rebase & cherry-pick

```bash
git merge <branch>                               # merge a branch into the current one
git merge --ff-only <branch>                     # merge only if it is a fast-forward
git merge --no-ff <branch>                       # always create a merge commit
git merge --squash <branch>                      # stage the branch's changes as one new commit
git merge --abort                                # give up a merge that has conflicts
git rebase main                                  # replay the current branch on top of main
git rebase -i HEAD~5                             # edit, reorder, squash the last 5 commits
git rebase -i --autosquash main                  # apply fixup! and squash! commits automatically
git rebase --onto <new-base> <old-base> <branch>  # move a range of commits to a new base
git rebase --continue                            # go on after solving a conflict
git rebase --skip                                # drop the commit that conflicts
git rebase --abort                               # cancel and return to the original state
git cherry-pick <commit>                         # copy one commit onto the current branch
git cherry-pick -x <commit>                      # ... and record the original hash in the message
git cherry-pick <first>^..<last>                 # copy a range of commits, both ends included
git cherry-pick --no-commit <commit>             # apply the changes without committing
```

### 💥 Resolve conflicts

```text
<<<<<<< HEAD
your version (ours)
||||||| base
the common ancestor (shown with merge.conflictStyle zdiff3)
=======
the incoming version (theirs)
>>>>>>> feature
```

```bash
git status                                       # list the conflicted files (both modified)
git diff                                         # show the conflicting hunks
git mergetool                                    # resolve in the configured graphical tool
git restore --ours <file>                        # keep our version of a file
git restore --theirs <file>                      # keep their version of a file
git add <file>                                   # mark a file as resolved
git add --resolved .                             # stage resolved files, refuse leftover markers (Git ≥ 2.56)
git merge --continue                             # finish the merge (or: git rebase --continue)
```

> [!IMPORTANT]
> During a **rebase** the sides are swapped: *ours* is the branch you rebase **onto**, *theirs* is **your**
> commit being replayed.

### 🆚 Merge or rebase?

| | Merge | Rebase |
| --- | --- | --- |
| History | true and branched, with merge commits | linear and easy to read |
| Existing commits | unchanged | rewritten (new hashes) |
| Conflicts | solved once | may be solved commit by commit |
| Safe on shared branches | ✅ yes | ❌ only on commits nobody else has |

> [!CAUTION]
> **Golden rule:** never rebase commits that others already pulled. Rebase your own branch, then merge it.

## 📡 Remotes & synchronization

```bash
git remote -v                                    # list remotes with their URLs
git remote add <name> <url>                      # add a remote
git remote rename <old> <new>                    # rename a remote
git remote remove <name>                         # remove a remote
git remote set-url origin <url>                  # change a URL, e.g. after renaming the repository
git remote show origin                           # branches, tracking and stale refs of a remote
git fetch                                        # download new commits and branches, change nothing local
git fetch --all --prune                          # every remote, and forget deleted branches
git pull                                         # fetch, then integrate into the current branch
git pull --rebase                                # fetch, then rebase local commits on top
git pull --ff-only                               # refuse anything but a fast-forward
git push                                         # upload the current branch to its upstream
git push -u origin <branch>                      # first push: create the remote branch and track it
git push origin HEAD                             # push the current branch under the same name
git push --force-with-lease                      # force-push only if nobody else pushed in between
git push --force-with-lease --force-if-includes  # ... also safe with background fetches
git push origin --delete <branch>                # delete a remote branch
git push --dry-run                               # show what would be pushed
git ls-remote origin                             # list the references on the remote
```

> [!WARNING]
> Prefer `--force-with-lease` to `--force`: plain `--force` silently overwrites commits that teammates
> pushed in the meantime.

### 🔁 Keep a fork up to date

```bash
git remote add upstream <original-repo-url>      # once: link the original repository
git fetch upstream                               # download its changes
git switch main                                  # go to your main branch
git merge --ff-only upstream/main                # catch up without a merge commit
git push origin main                             # update your fork on GitHub
```

The GitHub CLI does the same in one command: `gh repo sync <user>/<fork>`.

## ⏪ Undo & recover

| I want to… | Command |
| --- | --- |
| Discard unstaged changes in a file | `git restore <file>` |
| Discard all unstaged changes | `git restore .` |
| Unstage a file but keep its changes | `git restore --staged <file>` |
| Get a file back from another commit | `git restore --source=<commit> <file>` |
| Change the last commit message | `git commit --amend -m "<message>"` |
| Add a forgotten file to the last commit | `git add <file>` then `git commit --amend --no-edit` |
| Undo the last commit, keep changes staged | `git reset --soft HEAD~1` |
| Undo the last commit, keep changes unstaged | `git reset HEAD~1` |
| Throw away the last commit and its changes | `git reset --hard HEAD~1` |
| Undo a commit that is already pushed | `git revert <commit>` |
| Undo a pushed merge commit | `git revert -m 1 <merge-commit>` |
| Undo a merge, rebase or reset just done | `git reset --hard ORIG_HEAD` |
| Recover a deleted branch or lost commit | `git reflog`, then `git branch <name> <hash>` |
| Stop tracking a file that is now ignored | `git rm --cached <file>` |
| Delete untracked files | `git clean -n`, then `git clean -fd` |

### 🧱 `reset`, `revert` and `restore`

| Command | What it changes | Safe on pushed commits |
| --- | --- | --- |
| `git restore` | files in the working tree or the index | ✅ (does not touch commits) |
| `git revert` | adds a new commit that undoes an old one | ✅ |
| `git reset` | moves the branch to another commit | ❌ rewrites history |

| `git reset` mode | Branch | Index | Working tree |
| --- | --- | --- | --- |
| `--soft` | moved | kept | kept |
| `--mixed` (default) | moved | reset | kept |
| `--hard` | moved | reset | **reset: uncommitted work is lost** |

### 🆘 Recover lost work

```bash
git reflog                                       # every position of HEAD, the safety net
git reflog show <branch>                         # every position of a branch
git branch <name> <hash>                         # bring a lost commit back as a branch
git reset --hard HEAD@{1}                        # return to where HEAD was one move ago
git fsck --lost-found                            # find dangling commits that no ref points to
```

> [!NOTE]
> Reflog entries are kept for 90 days by default (30 days for commits no longer reachable) and exist only
> in your clone. Uncommitted changes that were never staged cannot be recovered.

### 🧹 Clean the working tree

```bash
git clean -n                                     # dry run: what would be deleted
git clean -fd                                    # delete untracked files and directories
git clean -fdx                                   # ... ignored files too: builds, caches, .env!
git clean -i                                     # choose interactively
```

### 🩹 Committed on the wrong branch

```bash
git switch <right-branch>                        # go to the branch that should have the commit
git cherry-pick <commit>                         # copy the commit there
git switch <wrong-branch>                        # go back
git reset --hard HEAD~1                          # remove the commit from the wrong branch
```

## 📦 Stash

```bash
git stash                                        # shelve staged and unstaged changes of tracked files
git stash push -m "<message>"                    # ... with a description
git stash -u                                     # include untracked files
git stash -a                                     # include untracked and ignored files
git stash -p                                     # choose the hunks to stash
git stash --staged                               # stash only what is staged
git stash push -- <path>                         # stash only some paths
git stash list                                   # list the stashes
git stash show -p stash@{1}                      # diff of a stash
git stash apply                                  # re-apply the latest stash and keep it
git stash pop                                    # re-apply the latest stash and drop it
git stash pop --index                            # ... and restore what was staged
git stash drop stash@{1}                         # delete one stash
git stash clear                                  # delete every stash
git stash branch <branch>                        # new branch at the stash's base, stash applied
git stash export --to-ref refs/stashes/backup    # store all stashes in one ref, e.g. to push them
```

## 🔖 Tags & releases

```bash
git tag                                          # list tags
git tag -l "v1.*"                                # list tags matching a pattern
git tag --sort=-v:refname                        # newest version first
git tag <tag>                                    # lightweight tag on HEAD
git tag -a <tag> -m "<message>"                  # annotated tag: author, date, message
git tag -a <tag> <commit> -m "<message>"         # tag an older commit
git tag -s <tag> -m "<message>"                  # signed annotated tag
git show <tag>                                   # tag details and the tagged commit
git describe --tags --abbrev=0                   # latest tag reachable from HEAD
git switch --detach <tag>                        # look at the code of a release
git push origin <tag>                            # push one tag
git push --follow-tags                           # push commits and their annotated tags
git push origin --tags                           # push every tag, lightweight ones included
git tag -d <tag>                                 # delete a local tag
git push origin --delete refs/tags/<tag>         # delete a remote tag
```

> [!TIP]
> Use **annotated** tags for releases: they have an author, a date and a message, `git describe` uses them,
> and `push.followTags` pushes them automatically. Name versions with [Semantic Versioning](https://semver.org):
> `vMAJOR.MINOR.PATCH`.

### 🔄 Rename a tag locally and on the remote

```bash
git tag -a <new-tag> <old-tag>^{} -m "<message>"  # new annotated tag on the same commit
git tag -d <old-tag>                             # delete the old tag locally
git push origin <new-tag> :refs/tags/<old-tag>   # push the new tag and delete the old one
```

> [!WARNING]
> `git tag <new> <old>` on an annotated tag creates a tag that points to the old **tag object**, whose name
> is still `<old>`. The `^{}` suffix makes the new tag point to the commit itself.

## 🪄 Rewrite history

Interactive rebase opens a to-do list where each line is a commit:

| Command | Effect |
| --- | --- |
| `pick` | keep the commit |
| `reword` (`r`) | keep it, edit the message |
| `edit` (`e`) | stop to amend it, or split it |
| `squash` (`s`) | meld into the previous commit, combine messages |
| `fixup` (`f`) | meld into the previous commit, keep the previous message |
| `drop` (`d`) | remove the commit |
| `exec` (`x`) | run a shell command, e.g. the tests |

Lines can be reordered; saving the file starts the rebase.

### 🧷 Fix an older commit

```bash
git commit --fixup <commit>                      # record a fix for an older commit
git rebase -i --autosquash <commit>~1            # fold it into that commit
```

### ➗ Split a commit

```bash
git rebase -i <commit>~1                         # mark the commit as edit
git reset HEAD~1                                 # undo it, keep its changes in the working tree
git add -p                                       # stage the first part
git commit -m "<first-message>"                  # commit it, repeat for the next parts
git rebase --continue                            # finish
```

### 🧪 `git history` (experimental)

```bash
git history reword <commit>                      # change a message without a full rebase
git history split <commit>                       # split a commit interactively
git history fixup <commit>                       # fold the staged changes into an older commit
git history drop <commit>                        # remove a commit and replay its descendants (Git ≥ 2.56)
```

### 🔥 Remove a file or a secret from all history

```bash
git filter-repo --path <file> --invert-paths     # remove a file from every commit
git filter-repo --replace-text <expressions-file>  # replace text such as passwords everywhere
```

[`git filter-repo`](https://github.com/newren/git-filter-repo) is a separate tool
(`brew install git-filter-repo` or `pip install git-filter-repo`); the Git project recommends it over
`git filter-branch`.

> [!CAUTION]
> A pushed secret is compromised: **revoke and rotate it first**, then clean the history, force-push and ask
> everyone to clone again.

## 🐛 Find bugs

### 🔭 Binary search with `bisect`

```bash
git bisect start                                 # begin a bisect session
git bisect bad                                   # the current commit is broken
git bisect good <commit>                         # this older commit (or tag) was fine
git bisect good                                  # after testing a step: it works
git bisect bad                                   # after testing a step: it is broken
git bisect skip                                  # this step cannot be tested
git bisect run <test-command>                    # automate: exit 0 = good, 125 = skip, other = bad
git bisect reset                                 # end the session, back to where you started
```

### 🔦 Search

```bash
git grep "<text>"                                # search the tracked files
git grep -n "<text>" <commit>                    # ... in another commit, with line numbers
git grep -p "<text>"                             # show the function around each match
git range-diff <base> <old-tip> <new-tip>        # compare two versions of a branch, e.g. around a rebase
```

## 🧰 Power tools

### 🌳 Worktrees: several branches checked out at once

```bash
git worktree add ../<directory> <branch>         # check out a branch in another directory
git worktree add -b <new-branch> ../<directory>  # ... on a new branch
git worktree list                                # list the worktrees
git worktree remove ../<directory>               # delete a worktree
git worktree prune                               # forget worktrees deleted by hand
```

### 🧩 Submodules

```bash
git submodule add <url> <path>                   # add another repository as a subdirectory
git submodule update --init --recursive          # fetch and check out every submodule
git submodule update --remote                    # move submodules to their latest upstream commit
git submodule status                             # the commit each submodule is at
git submodule foreach --recursive 'git fetch'    # run a command in every submodule
git rm <path>                                    # remove a submodule
```

### 🐘 Large repositories

```bash
git clone --filter=blob:none --sparse <url>      # fast clone without the files of other directories
git sparse-checkout set <directory>...           # work on some directories only
git sparse-checkout add <directory>              # add a directory
git sparse-checkout disable                      # back to a full checkout
git backfill                                     # download the missing files of a partial clone in batches (experimental)
git maintenance start                            # background maintenance: prefetch, commit-graph, repack
```

### 🧽 Maintenance and export

```bash
git gc                                           # pack objects and prune unreachable ones
git fsck                                         # check the integrity of the repository
git count-objects -vH                            # size of the repository on disk
git repo structure                               # counts of references and objects (experimental)
git archive --format=zip -o <file>.zip HEAD      # export a snapshot without the .git directory
git bundle create <file>.bundle --all            # the whole repository in one file, for offline transfer
git notes add -m "<note>" <commit>               # attach a note to a commit without changing it
```

### 🪝 Hooks

Hooks are scripts that Git runs on events such as `pre-commit`, `commit-msg` or `pre-push`. They live in
`.git/hooks/` (not versioned) or in a directory set with `core.hooksPath`. To share them with a team, use a
framework such as [pre-commit](https://pre-commit.com), as this repository does.

```bash
git config core.hooksPath .githooks              # use versioned hooks from .githooks/
git hook run pre-commit                          # run a hook by hand
git commit --no-verify                           # skip the pre-commit and commit-msg hooks once
```

## 🙈 .gitignore & .gitattributes

`.gitignore` lists files Git must not track; `.gitattributes` tells Git how to treat the files it tracks:
line endings, binary files, diffs, merges, GitHub statistics.

| Pattern | Matches |
| --- | --- |
| `*.log` | every `.log` file, in any directory |
| `build/` | every directory named `build` |
| `/build` | `build` at the repository root only |
| `docs/*.pdf` | PDFs directly inside `docs/` |
| `docs/**/*.pdf` | PDFs anywhere under `docs/` |
| `!keep.log` | re-include a file ignored by an earlier rule |

```bash
git check-ignore -v <path>                       # which rule ignores a path, from which file
git status --ignored                             # show ignored files as well
git ls-files --others --ignored --exclude-standard  # list every ignored file
git rm -r --cached . && git add .                # re-apply .gitignore to files already tracked
git check-attr -a -- <file>                      # attributes that apply to a file
git ls-files --eol                               # line endings in the index and the working tree
git add --renormalize .                          # apply new line-ending rules to tracked files
```

| Rules in | Shared with the team | Use it for |
| --- | --- | --- |
| `.gitignore` | ✅ committed | build outputs, dependencies, secrets of the project |
| `.git/info/exclude` | ❌ this clone only | personal files in one repository |
| `~/.config/git/ignore` | ❌ all your repositories | OS and editor files: `.DS_Store`, `.idea/` |

This repository ships ready-to-use, commented templates:
[`default.gitignore`](templates/default.gitignore) and [`default.gitattributes`](templates/default.gitattributes).

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
```

📘 The [complete guide](docs/en/gitignore-gitattributes.md) explains the syntax, every block of both
templates and how to adopt them in an existing repository.

## 🐙 GitHub & GitHub CLI

```bash
gh auth login                                    # sign in to GitHub
gh repo clone <owner>/<repo>                     # clone a repository
gh repo create <name> --private --source=. --push  # create a repository from the current directory
gh repo fork <owner>/<repo> --clone              # fork and clone
gh repo sync                                     # update the local repository from GitHub
gh pr create --fill                              # open a pull request from the current branch
gh pr list                                       # list open pull requests
gh pr checkout <number>                          # check out a pull request locally
gh pr status                                     # your pull requests and their checks
gh pr merge <number> --squash --delete-branch    # merge and delete the branch
gh issue create                                  # open an issue
gh release create <tag> --generate-notes         # publish a release with generated notes
gh browse                                        # open the repository in the browser
```

| Feature | What it gives you |
| --- | --- |
| `Closes #42` in a pull request or commit | closes the issue when merged into the default branch |
| `.github/CODEOWNERS` | automatic review requests for the owners of a path |
| `.github/workflows/*.yml` | GitHub Actions: CI/CD on push, pull request, tag, schedule |
| Branch protection / rulesets | required reviews and checks, no force-push on `main` |
| `.git-blame-ignore-revs` | formatting commits hidden from the blame view |

## 🚦 Workflows & best practices

### 🌱 Feature branch workflow

```bash
git switch main && git pull                      # start from an up-to-date main
git switch -c feat/<short-name>                  # one branch per change
git add -p && git commit                         # small, focused commits
git fetch origin && git rebase origin/main       # stay up to date with main
git push -u origin feat/<short-name>             # publish the branch
gh pr create --fill                              # open a pull request and ask for review
git switch main && git pull && git branch -d feat/<short-name>  # after the merge: clean up
```

### ✅ Good habits

- **Commit small and often**: one logical change per commit, with a message that explains *why*.
- **Pull before you push**, and integrate `main` into long-lived branches regularly.
- **Never commit secrets**: keep `.env` and keys in `.gitignore`, enable secret scanning, rotate leaked ones.
- **Do not rewrite shared history**; when you must force-push your own branch, use `--force-with-lease`.
- **Protect `main`**: pull requests, reviews and green CI before merging.
- **Tag releases** with annotated, semantic version tags and keep a `CHANGELOG.md`.
- **Pin line endings** with `.gitattributes` instead of relying on everyone's `core.autocrlf`.
- **Sign your commits** so that others can trust their author.

## 🔬 Under the hood

Git is a content-addressed database of four object types:

| Object | Holds |
| --- | --- |
| **blob** | the content of a file |
| **tree** | a directory: names, modes and the blobs or trees they point to |
| **commit** | a tree, parent commit(s), author, committer and message |
| **tag** | an annotated tag: target object, tagger and message |

```bash
git cat-file -t <object>                         # type of an object
git cat-file -p <object>                         # content of an object
git ls-tree HEAD                                 # the tree of the last commit
git rev-parse HEAD                               # full hash of a revision
git rev-parse --show-toplevel                    # root directory of the repository
git hash-object <file>                           # the hash a file would get as a blob
git show-ref                                     # every reference and its hash
git for-each-ref --sort=-committerdate refs/heads/  # branches, most recent first
git repo info --all                              # repository metadata: hash, ref format... (experimental)
```

```text
.git/
├── HEAD            the current branch, e.g. "ref: refs/heads/main"
├── config          settings of this repository (git config --local)
├── index           the staging area
├── objects/        blobs, trees, commits and tags
├── refs/
│   ├── heads/      local branches
│   ├── remotes/    remote-tracking branches
│   └── tags/       tags
├── logs/           reflogs
└── hooks/          client-side hooks
```

> [!NOTE]
> **Looking ahead to Git 3.0.** New repositories will default to the branch `main`, the SHA-256 hash and
> the `reftable` reference storage. Existing repositories are not converted. Today you can opt in with
> `init.defaultBranch main`, `git init --object-format=sha256` and `git init --ref-format=reftable`.

## 📚 Resources

- [Git reference manual](https://git-scm.com/docs) and the free [Pro Git book](https://git-scm.com/book)
- [Git release notes](https://github.com/git/git/tree/master/Documentation/RelNotes) and
  [GitHub's Git highlights](https://github.blog/open-source/git/)
- [Upcoming breaking changes for Git 3.0](https://git-scm.com/docs/BreakingChanges)
- [GitHub CLI manual](https://cli.github.com/manual/)
- [Learn Git Branching](https://learngitbranching.js.org): interactive visual exercises
- [Oh Shit, Git!?!](https://ohshitgit.com): plain-language fixes for common mistakes
- [Conventional Commits](https://www.conventionalcommits.org) and [Semantic Versioning](https://semver.org)
- [GitHub's collection of `.gitignore` templates](https://github.com/github/gitignore)

<!-- end:content -->

---

## 🤝 Contributing

Corrections, new commands and translations are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md): a change
starts with an issue and arrives through a pull request, it lands in every language, and `make check` runs
the hooks and the tests, as CI does.

## 📄 License

[MIT](LICENSE) © Dmytro Palahin. See the [changelog](CHANGELOG.md) for the release history.
