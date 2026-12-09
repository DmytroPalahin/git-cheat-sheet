<div align="center">

[English](README.md) · [Français](README.fr.md) · [Русский](README.ru.md) · **Українська**

# 📋 Шпаргалка з Git

**Сучасний, перевірений на практиці довідник з Git — від першого коміту до хірургічних втручань в історію.**

[![CI](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/DmytroPalahin/git-cheat-sheet?sort=semver&display_name=tag&color=F05032)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-FE5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org)
[![Keep a Changelog](https://img.shields.io/badge/changelog-Keep%20a%20Changelog-E05735)](CHANGELOG.md)

[![Git 2.56](https://img.shields.io/badge/verified%20with-Git%202.56-F05032?logo=git&logoColor=white)](https://git-scm.com/docs)
[![Languages](https://img.shields.io/badge/languages-EN%20·%20FR%20·%20RU%20·%20UK-0A66C2)](#-шпаргалка-з-git)
[![PDF](https://img.shields.io/badge/PDF-download-B30B00?logo=adobeacrobatreader&logoColor=white)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![Website](https://img.shields.io/badge/website-GitHub%20Pages-222?logo=github&logoColor=white)](https://dmytropalahin.github.io/git-cheat-sheet/)

<p>
  <a href="https://dmytropalahin.github.io/git-cheat-sheet/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot/website-dark.png">
      <img src="docs/screenshot/website-light.png" alt="Сайт шпаргалки в широкому й у вузькому вікні: зміст, розділ і його команди, кожна з описом">
    </picture>
  </a>
</p>

📥 **Завантажити PDF або читати на сайті:**

| Мова | 📄 PDF | 🌐 Сайт |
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

## 📖 Зміст

1. [Основні поняття](#-основні-поняття)
2. [Підготовка та налаштування](#-підготовка-та-налаштування)
3. [Створення або клонування репозиторію](#-створення-або-клонування-репозиторію)
4. [Індекс і коміти](#-індекс-і-коміти)
5. [Порівняння змін](#-порівняння-змін)
6. [Перегляд історії](#-перегляд-історії)
7. [Як посилатися на коміти](#-як-посилатися-на-коміти)
8. [Гілки](#-гілки)
9. [Злиття, перебазування та cherry-pick](#-злиття-перебазування-та-cherry-pick)
10. [Віддалені репозиторії та синхронізація](#-віддалені-репозиторії-та-синхронізація)
11. [Скасування та відновлення](#-скасування-та-відновлення)
12. [Сховок (stash)](#-сховок-stash)
13. [Теги та релізи](#-теги-та-релізи)
14. [Переписування історії](#-переписування-історії)
15. [Пошук помилок](#-пошук-помилок)
16. [Потужні інструменти](#-потужні-інструменти)
17. [.gitignore та .gitattributes](#-gitignore-та-gitattributes)
18. [GitHub і GitHub CLI](#-github-і-github-cli)
19. [Робочі процеси та найкращі практики](#-робочі-процеси-та-найкращі-практики)
20. [Під капотом](#-під-капотом)
21. [Корисні посилання](#-корисні-посилання)

> [!TIP]
> Заповнювачі записано як `<branch>`, `<commit>`, `<file>`: замініть їх своїми значеннями разом із дужками.
> Кожну команду перевірено на **Git 2.56**; якщо можливості потрібен свіжий Git, це зазначено.

<!-- start:content -->

## 🧠 Основні поняття

Git — **розподілена система керування версіями**: кожен клон містить усю історію, тому майже всі команди
працюють без мережі й швидко. **GitHub**, GitLab і Bitbucket зберігають спільну копію (*віддалений
репозиторій*, remote) і додають поверх неї інструменти спільної роботи: pull requests, рев’ю, CI, issues.

Зміна проходить через чотири місця:

```text
 робоче дерево ─git add─▶ індекс (staging) ─git commit─▶ локальний репозиторій ─git push─▶ віддалений
             ◀─git restore─           ◀─git restore --staged─      ◀──────git fetch / git pull───────
```

| Термін | Значення |
| --- | --- |
| **Робоче дерево** | Файли на диску, які ви редагуєте. |
| **Індекс** (staging area) | Знімок, який ви готуєте для наступного коміту. |
| **Коміт** | Незмінний знімок з автором, датою, повідомленням і одним чи кількома батьками; його ім’я — хеш. |
| **Гілка** | Рухомий вказівник на коміт; з кожним новим комітом він зсувається вперед. |
| **HEAD** | Те, на чому ви зараз перебуваєте: зазвичай гілка, іноді окремий коміт (*detached HEAD*). |
| **Віддалений репозиторій** (remote) | Інша копія репозиторію, зазвичай з назвою `origin`. |
| **Гілка віддаленого відстеження** | Ваш локальний запис стану віддаленої гілки, лише для читання, наприклад `origin/main`. |
| **Upstream** (відстежувана гілка) | Віддалена гілка, з якою пов’язана локальна; її використовують `git pull` і `git push`. |
| **Fast-forward** (перемотування) | Інтеграція простим зсувом вказівника гілки вперед, без коміту злиття. |

## 🔧 Підготовка та налаштування

### 🆘 Довідка

```bash
git --version                                    # встановлена версія Git
git help <command>                               # повна сторінка довідки команди
git <command> -h                                 # короткий опис використання
git help -g                                      # список концептуальних посібників
```

### 🆔 Ім’я та email

```bash
git config --global user.name "Your Name"        # ім’я, що записується у ваші коміти
git config --global user.email "you@example.com" # email, що записується у ваші коміти
```

### 📁 Рівні конфігурації

| Рівень | Параметр | Файл | Діє на |
| --- | --- | --- | --- |
| Системний | `--system` | `/etc/gitconfig` | усіх користувачів комп’ютера |
| Глобальний | `--global` | `~/.gitconfig` або `~/.config/git/config` | усі ваші репозиторії |
| Локальний | `--local` (типово) | `.git/config` | один репозиторій |

Перевагу має найконкретніший рівень: локальний перевизначає глобальний, а глобальний — системний.

```bash
git config list --show-origin --show-scope       # усі налаштування та файли, з яких вони походять
git config get user.email                        # прочитати значення (Git ≥ 2.46)
git config set --global core.editor "code --wait"  # записати значення (Git ≥ 2.46)
git config unset --global core.editor            # видалити значення (Git ≥ 2.46)
git config edit --global                         # відкрити глобальну конфігурацію в редакторі
```

> [!NOTE]
> До Git 2.46 ті самі операції виконували команди `git config --list`, `git config --get`,
> `git config <key> <value>` і `git config --unset`. Вони й далі працюють.

### ✨ Рекомендовані налаштування

```bash
git config --global init.defaultBranch main      # нові репозиторії починаються з гілки main
git config --global pull.rebase true             # git pull перебазовує, а не створює коміти злиття
git config --global push.autoSetupRemote true    # перший git push сам створює upstream-гілку
git config --global push.followTags true         # надсилати анотовані теги разом з їхніми комітами
git config --global fetch.prune true             # забувати віддалені гілки, видалені на сервері
git config --global rebase.autoStash true        # ховати локальні зміни в stash на час перебазування й повертати їх
git config --global rebase.updateRefs true       # пересувати залежні (stacked) гілки під час перебазування
git config --global merge.conflictStyle zdiff3   # показувати спільного предка всередині конфліктів
git config --global diff.algorithm histogram     # зрозуміліші diff
git config --global rerere.enabled true          # повторно використовувати записані розв’язання конфліктів
git config --global branch.sort -committerdate   # спершу нещодавно оновлені гілки
git config --global tag.sort version:refname     # v1.10 іде після v1.9
git config --global help.autocorrect prompt      # у разі одруківки пропонувати запустити виправлену команду
git config --global commit.verbose true          # показувати diff, поки ви пишете повідомлення
```

### 🔑 Автентифікація

```bash
ssh-keygen -t ed25519 -C "you@example.com"       # створити пару SSH-ключів
ssh -T git@github.com                            # перевірити SSH-з’єднання з GitHub
git config --global credential.helper osxkeychain  # macOS: зберігати облікові дані HTTPS у Зв’язці ключів
git config --global credential.helper manager    # Windows/Linux: Git Credential Manager
gh auth login                                    # GitHub CLI: увійти й налаштувати Git
```

### 🔐 Підписування комітів

```bash
git config --global gpg.format ssh               # підписувати SSH-ключем замість GPG
git config --global user.signingKey ~/.ssh/id_ed25519.pub  # ключ для підпису
git config --global commit.gpgSign true          # підписувати кожен коміт
git config --global tag.gpgSign true             # підписувати кожен анотований тег
git log --show-signature -1                      # перевірити підпис останнього коміту
```

Додайте той самий відкритий ключ на GitHub як **ключ підпису** (signing key), щоб отримати позначку
*Verified*. Для локальної перевірки потрібен `gpg.ssh.allowedSignersFile`.

### ⚡ Псевдоніми

```bash
git config --global alias.st "status -sb"        # git st
git config --global alias.lg "log --graph --oneline --decorate --all"  # git lg
git config --global alias.last "log -1 HEAD --stat"  # git last
git config --global alias.unstage "restore --staged"  # git unstage <file>
git config --global alias.amend "commit --amend --no-edit"  # git amend
git config --global alias.undo "reset --soft HEAD~1"  # git undo
```

## 🏁 Створення або клонування репозиторію

```bash
git init                                         # перетворити поточний каталог на репозиторій
git init -b main <directory>                     # новий репозиторій, перша гілка якого — main
git clone <url>                                  # скопіювати віддалений репозиторій з усією історією
git clone <url> <directory>                      # ... у каталог з іншою назвою
git clone --branch <branch> <url>                # після клонування перейти на вказану гілку (або тег)
git clone --depth 1 <url>                        # неглибокий клон: лише останній знімок
git clone --filter=blob:none <url>               # частковий клон: історія одразу, вміст файлів на вимогу
git clone --recurse-submodules <url>             # клонувати разом з усіма підмодулями
```

### 🚀 Публікація нового локального проєкту

```bash
git init -b main                                 # створити репозиторій
git add .                                        # додати всі файли до індексу
git commit -m "feat: initial commit"             # перший коміт
git remote add origin git@github.com:<user>/<repo>.git  # зв’язати з порожнім репозиторієм на GitHub
git push -u origin main                          # надіслати й налаштувати upstream
```

Або з GitHub CLI створіть репозиторій на GitHub і надішліть код одним кроком:
`gh repo create <name> --private --source=. --push`.

> [!TIP]
> URL-адреси **HTTPS** (`https://github.com/<user>/<repo>.git`) працюють будь-де з токеном або менеджером
> облікових даних. URL-адреси **SSH** (`git@github.com:<user>/<repo>.git`) використовують ваш SSH-ключ
> і ніколи не запитують пароля.

## 📸 Індекс і коміти

```bash
git status                                       # змінені, проіндексовані й невідстежувані файли, поточна гілка
git status -sb                                   # короткий формат із гілкою та лічильниками ahead/behind
git add <file>                                   # додати файл до індексу
git add .                                        # додати до індексу всі зміни в поточному каталозі
git add -A                                       # додати до індексу всі зміни в репозиторії, зокрема видалення
git add -u                                       # додати до індексу лише змінені й видалені відстежувані файли
git add -p                                       # інтерактивно вибрати фрагменти для індексу
git add -N <file>                                # intent to add: новий файл з’являється в git diff
git add -f <file>                                # додати файл до індексу, навіть якщо він ігнорується
git commit -m "<message>"                        # закомітити проіндексований знімок
git commit                                       # написати повідомлення в редакторі
git commit -am "<message>"                       # додати відстежувані файли до індексу й закомітити за один крок
git commit --amend                               # переписати останній коміт (повідомлення та/або вміст)
git commit --amend --no-edit                     # додати проіндексовані зміни до останнього коміту
git commit --allow-empty -m "<message>"          # коміт без змін, наприклад щоб запустити CI
```

### 🚚 Видалення та переміщення файлів

```bash
git rm <file>                                    # видалити файл і додати видалення до індексу
git rm --cached <file>                           # припинити відстежувати файл, але залишити його на диску
git rm -r --cached <directory>                   # ... те саме для каталогу
git mv <old-path> <new-path>                     # перейменувати чи перемістити файл і додати зміну до індексу
```

### 📝 Як писати добрі повідомлення комітів

```text
feat(auth): add sign-in with SSH keys

Explain what changed and why, not how. Wrap the body at 72 characters
and keep the subject under about 50, in the imperative mood.

Closes #42
```

[Conventional Commits](https://www.conventionalcommits.org) надають заголовку машинозчитувану форму,
`<type>(<scope>): <description>`, на основі якої генеруються журнали змін і семантичні версії:

| Тип | Коли використовувати | Gitmoji (необов’язково) |
| --- | --- | --- |
| `feat` | нова функціональність | ✨ |
| `fix` | виправлення помилки | 🐛 |
| `docs` | лише документація | 📝 |
| `style` | форматування, логіка не змінюється | 🎨 |
| `refactor` | реструктуризований код, та сама поведінка | ♻️ |
| `perf` | швидше або легше, та сама поведінка | ⚡ |
| `test` | лише тести | ✅ |
| `build` / `ci` | система збирання, конвеєри, залежності | 👷 |
| `chore` | супровід і рутинні завдання | 🔧 |
| `revert` | скасування попереднього коміту | ⏪ |

Знак `!` після типу (`feat!:`) або футер `BREAKING CHANGE:` позначає несумісну зміну.

## 🔍 Порівняння змін

```bash
git diff                                         # робоче дерево vs індекс: що ще не додано до індексу
git diff --staged                                # індекс vs останній коміт: що ввійде до коміту
git diff HEAD                                    # робоче дерево vs останній коміт: усе разом
git diff <commit> <commit>                       # між двома комітами
git diff <branch-a>..<branch-b>                  # між вершинами двох гілок
git diff <branch-a>...<branch-b>                 # що змінила branch-b відтоді, як відгалузилася від branch-a
git diff -- <file>                               # обмежити diff одним шляхом
git diff --stat                                  # зведення: файли й кількість змінених рядків
git diff --name-only                             # лише назви змінених файлів
git diff --word-diff                             # підсвічувати змінені слова, а не рядки
git diff --check                                 # виявити помилки в пробілах і маркери конфліктів
git difftool                                     # відкрити diff у графічному інструменті
```

## 📜 Перегляд історії

```bash
git log                                          # історія поточної гілки
git log --oneline                                # по одному рядку на коміт
git log --oneline --graph --all                  # граф усіх гілок
git log -n 5                                     # останні 5 комітів
git log --stat                                   # файли, змінені кожним комітом
git log -p -- <file>                             # історія файлу разом із diff
git log --follow -- <file>                       # історія файлу з урахуванням перейменувань
git log --author="<name>"                        # коміти автора
git log --since="2 weeks ago" --until="yesterday"  # коміти за проміжок часу
git log --grep="<text>"                          # коміти, повідомлення яких містить текст
git log -S "<string>"                            # коміти, що додали або видалили рядок (pickaxe)
git log -G "<regex>"                             # коміти, diff яких відповідає регулярному виразу
git log -L <start>,<end>:<file>                  # історія діапазону рядків
git log -L :<function>:<file>                    # історія функції
git log main..<branch>                           # коміти гілки, яких немає в main
git log --first-parent main                      # лише основна лінія: кожне злиття — один крок
git log --pretty=format:"%h %an %ar %s"          # власний формат: хеш, автор, дата, заголовок
git show <commit>                                # метадані та diff коміту
git show <commit>:<file>                         # файл у тому вигляді, який він мав у цьому коміті
git shortlog -sn                                 # кількість комітів за авторами
git describe --tags                              # найближчий тег, наприклад v1.2.0-3-gabc1234
```

### 🔎 Хто що змінив

```bash
git blame <file>                                 # останній коміт, що змінював кожен рядок
git blame -L 10,30 <file>                        # лише рядки від 10 до 30
git blame -w -C -C -C <file>                     # ігнорувати пробіли, відстежувати переміщений і скопійований код
git blame --ignore-revs-file .git-blame-ignore-revs <file>  # пропускати коміти, що лише форматують код
git last-modified                                # останній коміт для кожного файлу (експериментально)
```

> [!TIP]
> GitHub теж читає `.git-blame-ignore-revs` з кореня репозиторію, тож коміти з масовим переформатуванням
> більше не приховують справжніх авторів у вебперегляді blame.

## 🎯 Як посилатися на коміти

| Синтаксис | Означає |
| --- | --- |
| `HEAD` | коміт, на якому ви зараз перебуваєте |
| `HEAD~1`, `HEAD~3` | батько, прадід (за першими батьками) |
| `HEAD^2` | другий батько коміту злиття |
| `<branch>@{upstream}`, `@{u}` | upstream указаної гілки, upstream поточної гілки |
| `@{-1}` | гілка, на якій ви були перед цим |
| `HEAD@{2}` | де був HEAD два переміщення тому (з reflog) |
| `main@{yesterday}` | де була main учора в цьому клоні |
| `A..B` | коміти, досяжні з B, але не з A |
| `A...B` | коміти з будь-якого боку, але не з обох |
| `<tag>^{}` | коміт, на який вказує анотований тег |
| `:/<text>` | найновіший коміт, повідомлення якого відповідає тексту |
| `<commit>:<path>` | файл або каталог у тому вигляді, у якому його збережено в коміті |

## 🌿 Гілки

```bash
git branch                                       # список локальних гілок
git branch -a                                    # локальні гілки та гілки віддаленого відстеження
git branch -vv                                   # останній коміт, upstream і ahead/behind кожної гілки
git branch --show-current                        # назва поточної гілки
git branch <branch>                              # створити гілку (без переходу на неї)
git switch <branch>                              # перейти на гілку
git switch -c <branch>                           # створити гілку й перейти на неї
git switch -c <branch> origin/<branch>           # локальна гілка з віддаленої
git switch -                                     # повернутися на попередню гілку
git switch --detach <commit>                     # переглянути коміт (detached HEAD)
git branch -m <new-name>                         # перейменувати поточну гілку
git branch -m <old-name> <new-name>              # перейменувати іншу гілку
git branch -d <branch>                           # видалити злиту гілку
git branch -D <branch>                           # примусово видалити гілку, навіть із незлитими комітами
git branch --merged main                         # гілки, уже злиті в main
git branch --no-merged main                      # гілки з роботою, якої ще немає в main
git branch -u origin/<branch>                    # задати upstream поточної гілки
git branch --delete-merged 'origin/*' --dry-run  # локальні гілки, чия робота вже є в їхньому upstream (Git ≥ 2.56)
```

> [!NOTE]
> `git switch <branch>` також створює локальну гілку, якщо гілка з такою назвою є лише в одному
> віддаленому репозиторії.

### 🧭 Від `checkout` до `switch` і `restore`

`git checkout` виконує два не пов’язані між собою завдання, тому в Git 2.23 її розділили на дві
зрозуміліші команди:

| Класичний варіант | Сучасний варіант |
| --- | --- |
| `git checkout <branch>` | `git switch <branch>` |
| `git checkout -b <branch>` | `git switch -c <branch>` |
| `git checkout <commit>` | `git switch --detach <commit>` |
| `git checkout -- <file>` | `git restore <file>` |
| `git checkout <commit> -- <file>` | `git restore --source=<commit> <file>` |
| `git reset HEAD <file>` | `git restore --staged <file>` |

### 🔄 Перейменування гілки локально й у віддаленому репозиторії

```bash
git branch -m <old-name> <new-name>              # перейменувати локально
git push -u origin <new-name>                    # опублікувати нову назву й відстежувати її
git push origin --delete <old-name>              # видалити стару назву у віддаленому репозиторії
```

> [!TIP]
> На GitHub перейменування гілки в *Settings → Branches* також змінює цільову гілку відкритих pull requests
> і перенаправляє зі старої назви.

## 🔀 Злиття, перебазування та cherry-pick

```bash
git merge <branch>                               # злити гілку в поточну
git merge --ff-only <branch>                     # злити, лише якщо можливе перемотування (fast-forward)
git merge --no-ff <branch>                       # завжди створювати коміт злиття
git merge --squash <branch>                      # додати зміни гілки до індексу як один новий коміт
git merge --abort                                # відмовитися від злиття з конфліктами
git rebase main                                  # відтворити коміти поточної гілки поверх main
git rebase -i HEAD~5                             # редагувати, переставляти, об’єднувати останні 5 комітів
git rebase -i --autosquash main                  # автоматично застосувати коміти fixup! і squash!
git rebase --onto <new-base> <old-base> <branch>  # перенести діапазон комітів на нову базу
git rebase --continue                            # продовжити після розв’язання конфлікту
git rebase --skip                                # пропустити коміт, що спричиняє конфлікт
git rebase --abort                               # скасувати й повернутися до початкового стану
git cherry-pick <commit>                         # скопіювати один коміт у поточну гілку
git cherry-pick -x <commit>                      # ... і записати вихідний хеш у повідомлення
git cherry-pick <first>^..<last>                 # скопіювати діапазон комітів, обидва кінці включно
git cherry-pick --no-commit <commit>             # застосувати зміни, не створюючи коміту
```

### 💥 Розв’язання конфліктів

```text
<<<<<<< HEAD
ваша версія (ours)
||||||| base
спільний предок (видно, якщо merge.conflictStyle zdiff3)
=======
вхідна версія (theirs)
>>>>>>> feature
```

```bash
git status                                       # список файлів із конфліктами (both modified)
git diff                                         # показати конфліктні фрагменти
git mergetool                                    # розв’язати в налаштованому графічному інструменті
git restore --ours <file>                        # залишити нашу версію файлу
git restore --theirs <file>                      # залишити їхню версію файлу
git add <file>                                   # позначити файл як розв’язаний
git add --resolved .                             # додати до індексу розв’язані файли, відмовити, якщо лишилися маркери (Git ≥ 2.56)
git merge --continue                             # завершити злиття (або: git rebase --continue)
```

> [!IMPORTANT]
> Під час **перебазування** сторони міняються місцями: *ours* — це гілка, **на яку** ви перебазовуєте,
> а *theirs* — **ваш** коміт, що відтворюється.

### 🆚 Злиття чи перебазування?

| | Злиття | Перебазування |
| --- | --- | --- |
| Історія | правдива й розгалужена, з комітами злиття | лінійна й легко читається |
| Наявні коміти | не змінюються | переписуються (нові хеші) |
| Конфлікти | розв’язуються один раз | можуть розв’язуватися коміт за комітом |
| Безпечно для спільних гілок | ✅ так | ❌ лише для комітів, яких більше ні в кого немає |

> [!CAUTION]
> **Золоте правило:** ніколи не перебазовуйте коміти, які інші вже отримали. Перебазовуйте власну гілку, а
> потім зливайте її.

## 📡 Віддалені репозиторії та синхронізація

```bash
git remote -v                                    # список віддалених репозиторіїв з їхніми URL
git remote add <name> <url>                      # додати віддалений репозиторій
git remote rename <old> <new>                    # перейменувати віддалений репозиторій
git remote remove <name>                         # вилучити віддалений репозиторій
git remote set-url origin <url>                  # змінити URL, наприклад після перейменування репозиторію
git remote show origin                           # гілки, відстеження й застарілі посилання віддаленого репозиторію
git fetch                                        # завантажити нові коміти й гілки, нічого не змінюючи локально
git fetch --all --prune                          # з усіх віддалених репозиторіїв, забувши видалені гілки
git pull                                         # fetch, потім інтеграція в поточну гілку
git pull --rebase                                # fetch, потім перебазування локальних комітів поверх
git pull --ff-only                               # дозволяти лише перемотування (fast-forward)
git push                                         # надіслати поточну гілку в її upstream
git push -u origin <branch>                      # перший push: створити віддалену гілку й відстежувати її
git push origin HEAD                             # надіслати поточну гілку під тією самою назвою
git push --force-with-lease                      # примусовий push, лише якщо ніхто тим часом нічого не надіслав
git push --force-with-lease --force-if-includes  # ... безпечно навіть із фоновими fetch
git push origin --delete <branch>                # видалити віддалену гілку
git push --dry-run                               # показати, що буде надіслано
git ls-remote origin                             # список посилань у віддаленому репозиторії
```

> [!WARNING]
> Використовуйте `--force-with-lease` замість `--force`: звичайний `--force` мовчки перезаписує коміти, які
> колеги тим часом надіслали.

### 🔁 Оновлення форку

```bash
git remote add upstream <original-repo-url>      # один раз: зв’язати з оригінальним репозиторієм
git fetch upstream                               # завантажити його зміни
git switch main                                  # перейти на свою гілку main
git merge --ff-only upstream/main                # наздогнати без коміту злиття
git push origin main                             # оновити свій форк на GitHub
```

GitHub CLI робить те саме однією командою: `gh repo sync <user>/<fork>`.

## ⏪ Скасування та відновлення

| Я хочу… | Команда |
| --- | --- |
| Відкинути непроіндексовані зміни у файлі | `git restore <file>` |
| Відкинути всі непроіндексовані зміни | `git restore .` |
| Прибрати файл з індексу, зберігши його зміни | `git restore --staged <file>` |
| Повернути файл з іншого коміту | `git restore --source=<commit> <file>` |
| Змінити повідомлення останнього коміту | `git commit --amend -m "<message>"` |
| Додати забутий файл до останнього коміту | `git add <file>`, потім `git commit --amend --no-edit` |
| Скасувати останній коміт, залишивши зміни в індексі | `git reset --soft HEAD~1` |
| Скасувати останній коміт, залишивши зміни поза індексом | `git reset HEAD~1` |
| Викинути останній коміт разом з його змінами | `git reset --hard HEAD~1` |
| Скасувати вже надісланий коміт | `git revert <commit>` |
| Скасувати надісланий коміт злиття | `git revert -m 1 <merge-commit>` |
| Скасувати щойно виконане злиття, перебазування чи reset | `git reset --hard ORIG_HEAD` |
| Відновити видалену гілку чи втрачений коміт | `git reflog`, потім `git branch <name> <hash>` |
| Припинити відстежувати файл, який тепер ігнорується | `git rm --cached <file>` |
| Видалити невідстежувані файли | `git clean -n`, потім `git clean -fd` |

### 🧱 `reset`, `revert` і `restore`

| Команда | Що змінює | Безпечно для надісланих комітів |
| --- | --- | --- |
| `git restore` | файли в робочому дереві чи в індексі | ✅ (не чіпає комітів) |
| `git revert` | додає новий коміт, що скасовує старий | ✅ |
| `git reset` | переміщує гілку на інший коміт | ❌ переписує історію |

| Режим `git reset` | Гілка | Індекс | Робоче дерево |
| --- | --- | --- | --- |
| `--soft` | переміщується | зберігається | зберігається |
| `--mixed` (типово) | переміщується | скидається | зберігається |
| `--hard` | переміщується | скидається | **скидається: робота поза комітами втрачається** |

### 🆘 Відновлення втраченої роботи

```bash
git reflog                                       # усі положення HEAD — ваша страхувальна сітка
git reflog show <branch>                         # усі положення гілки
git branch <name> <hash>                         # повернути втрачений коміт у вигляді гілки
git reset --hard HEAD@{1}                        # повернутися туди, де HEAD був одне переміщення тому
git fsck --lost-found                            # знайти «висячі» коміти, на які не вказує жодне посилання
```

> [!NOTE]
> Типово записи reflog зберігаються 90 днів (30 днів для комітів, які вже недосяжні) та існують лише
> у вашому клоні. Зміни поза комітами, яких ніколи не додавали до індексу, відновити неможливо.

### 🧹 Очищення робочого дерева

```bash
git clean -n                                     # пробний запуск: що буде видалено
git clean -fd                                    # видалити невідстежувані файли й каталоги
git clean -fdx                                   # ... разом з ігнорованими файлами: збірки, кеші, .env!
git clean -i                                     # вибрати інтерактивно
```

### 🩹 Коміт не в тій гілці

```bash
git switch <right-branch>                        # перейти на гілку, де мав бути коміт
git cherry-pick <commit>                         # скопіювати туди коміт
git switch <wrong-branch>                        # повернутися назад
git reset --hard HEAD~1                          # прибрати коміт із неправильної гілки
```

## 📦 Сховок (stash)

```bash
git stash                                        # відкласти зміни відстежуваних файлів, і в індексі, і поза ним
git stash push -m "<message>"                    # ... з описом
git stash -u                                     # разом із невідстежуваними файлами
git stash -a                                     # разом із невідстежуваними й ігнорованими файлами
git stash -p                                     # вибрати фрагменти, які треба відкласти
git stash --staged                               # відкласти лише те, що в індексі
git stash push -- <path>                         # відкласти лише деякі шляхи
git stash list                                   # список записів stash
git stash show -p stash@{1}                      # diff одного запису stash
git stash apply                                  # застосувати останній запис stash і залишити його
git stash pop                                    # застосувати останній запис stash і видалити його
git stash pop --index                            # ... і відновити те, що було в індексі
git stash drop stash@{1}                         # видалити один запис stash
git stash clear                                  # видалити всі записи stash
git stash branch <branch>                        # нова гілка від бази stash, із застосованими змінами
git stash export --to-ref refs/stashes/backup    # зберегти всі записи stash в одне посилання, наприклад щоб надіслати їх
```

## 🔖 Теги та релізи

```bash
git tag                                          # список тегів
git tag -l "v1.*"                                # теги, що відповідають шаблону
git tag --sort=-v:refname                        # спершу найновіша версія
git tag <tag>                                    # легкий тег на HEAD
git tag -a <tag> -m "<message>"                  # анотований тег: автор, дата, повідомлення
git tag -a <tag> <commit> -m "<message>"         # поставити тег на старіший коміт
git tag -s <tag> -m "<message>"                  # підписаний анотований тег
git show <tag>                                   # відомості про тег і позначений коміт
git describe --tags --abbrev=0                   # останній тег, досяжний з HEAD
git switch --detach <tag>                        # переглянути код релізу
git push origin <tag>                            # надіслати один тег
git push --follow-tags                           # надіслати коміти та їхні анотовані теги
git push origin --tags                           # надіслати всі теги, зокрема легкі
git tag -d <tag>                                 # видалити локальний тег
git push origin --delete refs/tags/<tag>         # видалити тег у віддаленому репозиторії
```

> [!TIP]
> Для релізів використовуйте **анотовані** теги: вони мають автора, дату й повідомлення, на них спирається
> `git describe`, а `push.followTags` надсилає їх автоматично. Називайте версії за правилами
> [семантичного версіонування](https://semver.org): `vMAJOR.MINOR.PATCH`.

### 🔄 Перейменування тегу локально й у віддаленому репозиторії

```bash
git tag -a <new-tag> <old-tag>^{} -m "<message>"  # новий анотований тег на тому самому коміті
git tag -d <old-tag>                             # видалити старий тег локально
git push origin <new-tag> :refs/tags/<old-tag>   # надіслати новий тег і видалити старий
```

> [!WARNING]
> `git tag <new> <old>` для анотованого тегу створює тег, що вказує на старий **об’єкт тегу**, назва якого
> досі `<old>`. Суфікс `^{}` змушує новий тег вказувати на сам коміт.

## 🪄 Переписування історії

Інтерактивне перебазування відкриває список дій, де кожен рядок — це коміт:

| Команда | Дія |
| --- | --- |
| `pick` | залишити коміт |
| `reword` (`r`) | залишити коміт, змінити повідомлення |
| `edit` (`e`) | зупинитися, щоб доповнити або розділити коміт |
| `squash` (`s`) | влити в попередній коміт, об’єднавши повідомлення |
| `fixup` (`f`) | влити в попередній коміт, зберігши його повідомлення |
| `drop` (`d`) | видалити коміт |
| `exec` (`x`) | виконати команду оболонки, наприклад тести |

Рядки можна переставляти; збереження файлу запускає перебазування.

### 🧷 Виправлення старішого коміту

```bash
git commit --fixup <commit>                      # записати виправлення для старішого коміту
git rebase -i --autosquash <commit>~1            # влити його в той коміт
```

### ➗ Розділення коміту

```bash
git rebase -i <commit>~1                         # позначити коміт як edit
git reset HEAD~1                                 # скасувати його, зберігши зміни в робочому дереві
git add -p                                       # додати до індексу першу частину
git commit -m "<first-message>"                  # закомітити її, повторити для наступних частин
git rebase --continue                            # завершити
```

### 🧪 `git history` (експериментальна команда)

```bash
git history reword <commit>                      # змінити повідомлення без повного перебазування
git history split <commit>                       # інтерактивно розділити коміт
git history fixup <commit>                       # влити зміни з індексу в старіший коміт
git history drop <commit>                        # видалити коміт і відтворити його нащадків (Git ≥ 2.56)
```

### 🔥 Видалення файлу чи секрету з усієї історії

```bash
git filter-repo --path <file> --invert-paths     # видалити файл з усіх комітів
git filter-repo --replace-text <expressions-file>  # замінити текст, наприклад паролі, по всій історії
```

[`git filter-repo`](https://github.com/newren/git-filter-repo) — окремий інструмент
(`brew install git-filter-repo` або `pip install git-filter-repo`); проєкт Git рекомендує його замість
`git filter-branch`.

> [!CAUTION]
> Надісланий секрет скомпрометовано: **спершу відкличте й замініть його**, потім очистіть історію, зробіть
> force-push і попросіть усіх клонувати репозиторій заново.

## 🐛 Пошук помилок

### 🔭 Двійковий пошук за допомогою `bisect`

```bash
git bisect start                                 # почати сеанс bisect
git bisect bad                                   # поточний коміт зламаний
git bisect good <commit>                         # цей старіший коміт (або тег) був справний
git bisect good                                  # після перевірки кроку: працює
git bisect bad                                   # після перевірки кроку: зламано
git bisect skip                                  # цей крок неможливо перевірити
git bisect run <test-command>                    # автоматизувати: код 0 = good, 125 = skip, інший = bad
git bisect reset                                 # завершити сеанс і повернутися туди, звідки почали
```

### 🔦 Пошук

```bash
git grep "<text>"                                # шукати у відстежуваних файлах
git grep -n "<text>" <commit>                    # ... в іншому коміті, з номерами рядків
git grep -p "<text>"                             # показувати функцію навколо кожного збігу
git range-diff <base> <old-tip> <new-tip>        # порівняти дві версії гілки, наприклад до й після перебазування
```

## 🧰 Потужні інструменти

### 🌳 Робочі дерева: кілька гілок одночасно

```bash
git worktree add ../<directory> <branch>         # розгорнути гілку в іншому каталозі
git worktree add -b <new-branch> ../<directory>  # ... у новій гілці
git worktree list                                # список робочих дерев
git worktree remove ../<directory>               # видалити робоче дерево
git worktree prune                               # забути робочі дерева, видалені вручну
```

### 🧩 Підмодулі

```bash
git submodule add <url> <path>                   # додати інший репозиторій як підкаталог
git submodule update --init --recursive          # завантажити й розгорнути всі підмодулі
git submodule update --remote                    # пересунути підмодулі на останній коміт їхнього upstream
git submodule status                             # на якому коміті перебуває кожен підмодуль
git submodule foreach --recursive 'git fetch'    # виконати команду в кожному підмодулі
git rm <path>                                    # видалити підмодуль
```

### 🐘 Великі репозиторії

```bash
git clone --filter=blob:none --sparse <url>      # швидкий клон без файлів інших каталогів
git sparse-checkout set <directory>...           # працювати лише з деякими каталогами
git sparse-checkout add <directory>              # додати каталог
git sparse-checkout disable                      # повернутися до повного робочого дерева
git backfill                                     # довантажити пакетами відсутні файли часткового клону (експериментально)
git maintenance start                            # фонове обслуговування: prefetch, commit-graph, repack
```

### 🧽 Обслуговування й експорт

```bash
git gc                                           # упакувати об’єкти й видалити недосяжні
git fsck                                         # перевірити цілісність репозиторію
git count-objects -vH                            # розмір репозиторію на диску
git repo structure                               # кількість посилань та об’єктів (експериментально)
git archive --format=zip -o <file>.zip HEAD      # експортувати знімок без каталогу .git
git bundle create <file>.bundle --all            # увесь репозиторій в одному файлі для передавання офлайн
git notes add -m "<note>" <commit>               # прикріпити нотатку до коміту, не змінюючи його
```

### 🪝 Хуки

Хуки — це скрипти, які Git запускає у відповідь на події, як-от `pre-commit`, `commit-msg` чи `pre-push`.
Вони лежать у `.git/hooks/` (не версіонуються) або в каталозі, заданому через `core.hooksPath`. Щоб ділитися
ними з командою, використовуйте фреймворк на кшталт [pre-commit](https://pre-commit.com), як це робить цей
репозиторій.

```bash
git config core.hooksPath .githooks              # використовувати версіоновані хуки з .githooks/
git hook run pre-commit                          # запустити хук вручну
git commit --no-verify                           # один раз пропустити хуки pre-commit і commit-msg
```

## 🙈 .gitignore та .gitattributes

`.gitignore` перелічує файли, які Git не має відстежувати; `.gitattributes` вказує Git, як поводитися з
файлами, які він відстежує: закінчення рядків, бінарні файли, diff, злиття, статистика GitHub.

| Шаблон | Чому відповідає |
| --- | --- |
| `*.log` | кожен файл `.log` у будь-якому каталозі |
| `build/` | кожен каталог із назвою `build` |
| `/build` | `build` лише в корені репозиторію |
| `docs/*.pdf` | PDF безпосередньо в `docs/` |
| `docs/**/*.pdf` | PDF будь-де всередині `docs/` |
| `!keep.log` | знову включити файл, проігнорований попереднім правилом |

```bash
git check-ignore -v <path>                       # яке правило і з якого файлу ігнорує шлях
git status --ignored                             # показувати також ігноровані файли
git ls-files --others --ignored --exclude-standard  # список усіх ігнорованих файлів
git rm -r --cached . && git add .                # заново застосувати .gitignore до вже відстежуваних файлів
git check-attr -a -- <file>                      # атрибути, що застосовуються до файлу
git ls-files --eol                               # закінчення рядків в індексі та в робочому дереві
git add --renormalize .                          # застосувати нові правила закінчень рядків до відстежуваних файлів
```

| Де правила | Спільні з командою | Для чого |
| --- | --- | --- |
| `.gitignore` | ✅ у репозиторії | результати збирання, залежності, секрети проєкту |
| `.git/info/exclude` | ❌ лише цей клон | особисті файли в одному репозиторії |
| `~/.config/git/ignore` | ❌ усі ваші репозиторії | файли ОС і редакторів: `.DS_Store`, `.idea/` |

Цей репозиторій містить готові до використання шаблони з коментарями:
[`default.gitignore`](templates/default.gitignore) і [`default.gitattributes`](templates/default.gitattributes).

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
```

📘 [Повний посібник](docs/uk/gitignore-gitattributes.md) пояснює синтаксис, кожен блок обох шаблонів
і те, як запровадити їх у наявному репозиторії.

## 🐙 GitHub і GitHub CLI

```bash
gh auth login                                    # увійти на GitHub
gh repo clone <owner>/<repo>                     # клонувати репозиторій
gh repo create <name> --private --source=. --push  # створити репозиторій з поточного каталогу
gh repo fork <owner>/<repo> --clone              # створити форк і клонувати його
gh repo sync                                     # оновити локальний репозиторій з GitHub
gh pr create --fill                              # відкрити pull request з поточної гілки
gh pr list                                       # список відкритих pull requests
gh pr checkout <number>                          # отримати pull request локально
gh pr status                                     # ваші pull requests та їхні перевірки
gh pr merge <number> --squash --delete-branch    # злити й видалити гілку
gh issue create                                  # створити issue
gh release create <tag> --generate-notes         # опублікувати реліз з автоматично згенерованими нотатками
gh browse                                        # відкрити репозиторій у браузері
```

| Можливість | Що дає |
| --- | --- |
| `Closes #42` у pull request або коміті | закриває issue після злиття в типову гілку |
| `.github/CODEOWNERS` | автоматичні запити на рев’ю до власників шляху |
| `.github/workflows/*.yml` | GitHub Actions: CI/CD на push, pull request, тег, за розкладом |
| Захист гілок / набори правил (rulesets) | обов’язкові рев’ю й перевірки, заборона force-push у `main` |
| `.git-blame-ignore-revs` | коміти форматування приховано в перегляді blame |

## 🚦 Робочі процеси та найкращі практики

### 🌱 Робочий процес із feature-гілками

```bash
git switch main && git pull                      # почати з оновленої main
git switch -c feat/<short-name>                  # одна гілка на одну зміну
git add -p && git commit                         # невеликі, зосереджені коміти
git fetch origin && git rebase origin/main       # не відставати від main
git push -u origin feat/<short-name>             # опублікувати гілку
gh pr create --fill                              # відкрити pull request і попросити рев’ю
git switch main && git pull && git branch -d feat/<short-name>  # після злиття: прибрати за собою
```

### ✅ Корисні звички

- **Комітьте часто й потроху**: одна логічна зміна на коміт і повідомлення, що пояснює *навіщо*.
- **Робіть pull перед push** і регулярно інтегруйте `main` у довготривалі гілки.
- **Ніколи не комітьте секрети**: тримайте `.env` і ключі в `.gitignore`, увімкніть сканування секретів,
  замінюйте ті, що витекли.
- **Не переписуйте спільну історію**; коли доводиться робити force-push власної гілки, використовуйте
  `--force-with-lease`.
- **Захистіть `main`**: pull requests, рев’ю й зелений CI перед злиттям.
- **Позначайте релізи** анотованими тегами з семантичними версіями й ведіть `CHANGELOG.md`.
- **Фіксуйте закінчення рядків** через `.gitattributes`, а не покладайтеся на `core.autocrlf` у кожного.
- **Підписуйте коміти**, щоб інші могли довіряти їхньому авторству.

## 🔬 Під капотом

Git — це база даних з адресацією за вмістом, що зберігає об’єкти чотирьох типів:

| Об’єкт | Містить |
| --- | --- |
| **blob** | вміст файлу |
| **tree** | каталог: імена, режими та blob чи tree, на які вони вказують |
| **commit** | tree, батьківський коміт (коміти), автора, комітера й повідомлення |
| **tag** | анотований тег: цільовий об’єкт, автора тегу й повідомлення |

```bash
git cat-file -t <object>                         # тип об’єкта
git cat-file -p <object>                         # вміст об’єкта
git ls-tree HEAD                                 # дерево останнього коміту
git rev-parse HEAD                               # повний хеш ревізії
git rev-parse --show-toplevel                    # кореневий каталог репозиторію
git hash-object <file>                           # хеш, який файл отримав би як blob
git show-ref                                     # усі посилання та їхні хеші
git for-each-ref --sort=-committerdate refs/heads/  # гілки, спершу найсвіжіші
git repo info --all                              # метадані репозиторію: хеш, формат посилань... (експериментально)
```

```text
.git/
├── HEAD            поточна гілка, наприклад "ref: refs/heads/main"
├── config          налаштування цього репозиторію (git config --local)
├── index           індекс (staging area)
├── objects/        blob, tree, коміти й теги
├── refs/
│   ├── heads/      локальні гілки
│   ├── remotes/    гілки віддаленого відстеження
│   └── tags/       теги
├── logs/           журнали посилань (reflog)
└── hooks/          клієнтські хуки
```

> [!NOTE]
> **Погляд у майбутнє: Git 3.0.** Нові репозиторії типово матимуть гілку `main`, хеш SHA-256 і сховище
> посилань `reftable`. Наявні репозиторії не конвертуються. Уже сьогодні це можна ввімкнути через
> `init.defaultBranch main`, `git init --object-format=sha256` і `git init --ref-format=reftable`.

## 📚 Корисні посилання

- [Довідник Git](https://git-scm.com/docs) і безкоштовна [книга Pro Git](https://git-scm.com/book)
- [Примітки до випусків Git](https://github.com/git/git/tree/master/Documentation/RelNotes) і
  [огляди новинок Git у блозі GitHub](https://github.blog/open-source/git/)
- [Майбутні несумісні зміни в Git 3.0](https://git-scm.com/docs/BreakingChanges)
- [Посібник із GitHub CLI](https://cli.github.com/manual/)
- [Learn Git Branching](https://learngitbranching.js.org): інтерактивні наочні вправи
- [Oh Shit, Git!?!](https://ohshitgit.com): прості пояснення, як виправити поширені помилки
- [Conventional Commits](https://www.conventionalcommits.org) і [семантичне версіонування](https://semver.org)
- [Колекція шаблонів `.gitignore` від GitHub](https://github.com/github/gitignore)

<!-- end:content -->

---

## 🤝 Участь у проєкті

Будемо раді виправленням, новим командам і перекладам. Прочитайте [CONTRIBUTING.md](CONTRIBUTING.md): зміна
починається з issue і потрапляє в проєкт через pull request, вноситься в усі мовні версії, а `make check`
запускає хуки й тести, як і CI.

## 📄 Ліцензія

[MIT](LICENSE) © Dmytro Palahin. Історію релізів дивіться в [журналі змін](CHANGELOG.md).
