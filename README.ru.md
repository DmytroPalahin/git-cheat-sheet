<div align="center">

[English](README.md) · [Français](README.fr.md) · **Русский** · [Українська](README.uk.md)

# 📋 Шпаргалка по Git

**Современный, проверенный на практике справочник по Git — от первого коммита до ювелирной правки истории.**

[![CI](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/DmytroPalahin/git-cheat-sheet?sort=semver&display_name=tag&color=F05032)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-FE5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org)
[![Keep a Changelog](https://img.shields.io/badge/changelog-Keep%20a%20Changelog-E05735)](CHANGELOG.md)

[![Git 2.56](https://img.shields.io/badge/verified%20with-Git%202.56-F05032?logo=git&logoColor=white)](https://git-scm.com/docs)
[![Languages](https://img.shields.io/badge/languages-EN%20·%20FR%20·%20RU%20·%20UK-0A66C2)](#-шпаргалка-по-git)
[![PDF](https://img.shields.io/badge/PDF-download-B30B00?logo=adobeacrobatreader&logoColor=white)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![Website](https://img.shields.io/badge/website-GitHub%20Pages-222?logo=github&logoColor=white)](https://dmytropalahin.github.io/git-cheat-sheet/)

<p>
  <a href="https://dmytropalahin.github.io/git-cheat-sheet/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot/website-dark.png">
      <img src="docs/screenshot/website-light.png" alt="Сайт шпаргалки в широком и в узком окне: содержание, глава и её команды, каждая с описанием">
    </picture>
  </a>
</p>

📥 **Скачать PDF или читать на сайте:**

| Язык | 📄 PDF | 🌐 Сайт |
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

## 📖 Содержание

1. [Основные понятия](#-основные-понятия)
2. [Подготовка и настройка](#-подготовка-и-настройка)
3. [Создание и клонирование репозитория](#-создание-и-клонирование-репозитория)
4. [Индексация и коммиты](#-индексация-и-коммиты)
5. [Сравнение изменений](#-сравнение-изменений)
6. [Просмотр истории](#-просмотр-истории)
7. [Как указать коммит](#-как-указать-коммит)
8. [Ветки](#-ветки)
9. [Слияние, rebase и cherry-pick](#-слияние-rebase-и-cherry-pick)
10. [Удалённые репозитории и синхронизация](#-удалённые-репозитории-и-синхронизация)
11. [Отмена и восстановление](#-отмена-и-восстановление)
12. [Отложенные изменения (stash)](#-отложенные-изменения-stash)
13. [Теги и релизы](#-теги-и-релизы)
14. [Переписывание истории](#-переписывание-истории)
15. [Поиск ошибок](#-поиск-ошибок)
16. [Продвинутые инструменты](#-продвинутые-инструменты)
17. [.gitignore и .gitattributes](#-gitignore-и-gitattributes)
18. [GitHub и GitHub CLI](#-github-и-github-cli)
19. [Рабочие процессы и лучшие практики](#-рабочие-процессы-и-лучшие-практики)
20. [Под капотом](#-под-капотом)
21. [Полезные ссылки](#-полезные-ссылки)

> [!TIP]
> Плейсхолдеры вида `<branch>`, `<commit>`, `<file>` замените своими значениями вместе с угловыми скобками.
> Все команды проверены на **Git 2.56**; если возможности нужна свежая версия Git, это указано.

<!-- start:content -->

## 🧠 Основные понятия

Git — **распределённая система контроля версий**: каждый клон хранит всю историю, поэтому почти все команды
работают без сети и быстро. **GitHub**, GitLab и Bitbucket хранят общую копию (*удалённый репозиторий*) и добавляют
поверх неё инструменты совместной работы: пул-реквесты, код-ревью, CI, issues.

Изменение проходит через четыре области:

```text
 рабочее дерево ─git add─▶ индекс (staging) ─git commit─▶ локальный репозиторий ─git push─▶ удалённый
              ◀─git restore─           ◀─git restore --staged─      ◀──────git fetch / git pull──────
```

| Термин | Значение |
| --- | --- |
| **Рабочее дерево** | Файлы на диске, которые вы редактируете. |
| **Индекс** (staging area) | Снимок, который вы готовите для следующего коммита. |
| **Коммит** | Неизменяемый снимок с автором, датой, сообщением и родителем (родителями), имя которого — его хеш. |
| **Ветка** | Подвижный указатель на коммит; с каждым новым коммитом он сдвигается вперёд. |
| **HEAD** | То, что у вас сейчас извлечено: обычно ветка, иногда отдельный коммит (*detached HEAD*). |
| **Удалённый репозиторий** (remote) | Другая копия репозитория, обычно с именем `origin`. |
| **Ветка удалённого отслеживания** | Ваша локальная копия состояния удалённой ветки, только для чтения, например `origin/main`. |
| **Upstream** (вышестоящая ветка) | Удалённая ветка, с которой связана локальная; её используют `git pull` и `git push`. |
| **Fast-forward** (перемотка) | Интеграция простым сдвигом указателя ветки вперёд, без коммита слияния. |

## 🔧 Подготовка и настройка

### 🆘 Справка

```bash
git --version                                    # установленная версия Git
git help <command>                               # полная справка по команде
git <command> -h                                 # краткая справка по использованию
git help -g                                      # список концептуальных руководств
```

### 🆔 Имя и email

```bash
git config --global user.name "Your Name"        # имя, которое попадает в ваши коммиты
git config --global user.email "you@example.com" # email, который попадает в ваши коммиты
```

### 📁 Уровни конфигурации

| Уровень | Параметр | Файл | Действует на |
| --- | --- | --- | --- |
| Системный | `--system` | `/etc/gitconfig` | всех пользователей машины |
| Глобальный | `--global` | `~/.gitconfig` или `~/.config/git/config` | все ваши репозитории |
| Локальный | `--local` (по умолчанию) | `.git/config` | один репозиторий |

Побеждает самый конкретный уровень: локальный переопределяет глобальный, глобальный — системный.

```bash
git config list --show-origin --show-scope       # все настройки и файлы, из которых они взяты
git config get user.email                        # прочитать значение (Git ≥ 2.46)
git config set --global core.editor "code --wait"  # записать значение (Git ≥ 2.46)
git config unset --global core.editor            # удалить значение (Git ≥ 2.46)
git config edit --global                         # открыть глобальный конфиг в редакторе
```

> [!NOTE]
> До Git 2.46 те же операции выполнялись командами `git config --list`, `git config --get`,
> `git config <key> <value>` и `git config --unset`. Они по-прежнему работают.

### ✨ Рекомендуемые настройки

```bash
git config --global init.defaultBranch main      # новые репозитории начинаются с ветки main
git config --global pull.rebase true             # git pull делает rebase вместо коммитов слияния
git config --global push.autoSetupRemote true    # первый git push сам создаёт upstream-ветку
git config --global push.followTags true         # отправлять аннотированные теги вместе с их коммитами
git config --global fetch.prune true             # забывать ветки, удалённые на сервере
git config --global rebase.autoStash true        # убирать локальные изменения в stash на время rebase
git config --global rebase.updateRefs true       # сдвигать зависимые (stacked) ветки при rebase
git config --global merge.conflictStyle zdiff3   # показывать общего предка внутри конфликтов
git config --global diff.algorithm histogram     # более читаемый diff
git config --global rerere.enabled true          # повторно применять записанные разрешения конфликтов
git config --global branch.sort -committerdate   # сначала недавно обновлённые ветки
git config --global tag.sort version:refname     # v1.10 идёт после v1.9
git config --global help.autocorrect prompt      # при опечатке предлагать запустить исправленную команду
git config --global commit.verbose true          # показывать diff, пока вы пишете сообщение
```

### 🔑 Аутентификация

```bash
ssh-keygen -t ed25519 -C "you@example.com"       # создать пару SSH-ключей
ssh -T git@github.com                            # проверить SSH-подключение к GitHub
git config --global credential.helper osxkeychain  # macOS: хранить учётные данные HTTPS в Связке ключей
git config --global credential.helper manager    # Windows/Linux: Git Credential Manager
gh auth login                                    # GitHub CLI: войти и настроить Git
```

### 🔐 Подпись коммитов

```bash
git config --global gpg.format ssh               # подписывать SSH-ключом вместо GPG
git config --global user.signingKey ~/.ssh/id_ed25519.pub  # ключ для подписи
git config --global commit.gpgSign true          # подписывать каждый коммит
git config --global tag.gpgSign true             # подписывать каждый аннотированный тег
git log --show-signature -1                      # проверить подпись последнего коммита
```

Добавьте тот же открытый ключ на GitHub как **ключ для подписи** (signing key), чтобы получить значок
*Verified*. Для локальной проверки нужен `gpg.ssh.allowedSignersFile`.

### ⚡ Алиасы

```bash
git config --global alias.st "status -sb"        # git st
git config --global alias.lg "log --graph --oneline --decorate --all"  # git lg
git config --global alias.last "log -1 HEAD --stat"  # git last
git config --global alias.unstage "restore --staged"  # git unstage <file>
git config --global alias.amend "commit --amend --no-edit"  # git amend
git config --global alias.undo "reset --soft HEAD~1"  # git undo
```

## 🏁 Создание и клонирование репозитория

```bash
git init                                         # превратить текущую директорию в репозиторий
git init -b main <directory>                     # новый репозиторий с первой веткой main
git clone <url>                                  # скопировать удалённый репозиторий со всей историей
git clone <url> <directory>                      # ... в директорию с другим именем
git clone --branch <branch> <url>                # после клонирования извлечь указанную ветку (или тег)
git clone --depth 1 <url>                        # поверхностный клон: только последний снимок
git clone --filter=blob:none <url>               # частичный клон: история сразу, содержимое файлов по запросу
git clone --recurse-submodules <url>             # клонировать вместе со всеми подмодулями
```

### 🚀 Публикация нового локального проекта

```bash
git init -b main                                 # создать репозиторий
git add .                                        # проиндексировать все файлы
git commit -m "feat: initial commit"             # первый коммит
git remote add origin git@github.com:<user>/<repo>.git  # связать с пустым репозиторием на GitHub
git push -u origin main                          # отправить и настроить upstream
```

Или с GitHub CLI: создать репозиторий на GitHub и отправить в него код одной командой
`gh repo create <name> --private --source=. --push`.

> [!TIP]
> URL вида **HTTPS** (`https://github.com/<user>/<repo>.git`) работают везде с токеном или менеджером
> учётных данных. URL вида **SSH** (`git@github.com:<user>/<repo>.git`) используют ваш SSH-ключ и никогда
> не спрашивают пароль.

## 📸 Индексация и коммиты

```bash
git status                                       # изменённые, проиндексированные и неотслеживаемые файлы, текущая ветка
git status -sb                                   # краткий формат с веткой и счётчиками ahead/behind
git add <file>                                   # проиндексировать файл
git add .                                        # проиндексировать все изменения в текущей директории
git add -A                                       # проиндексировать все изменения в репозитории, включая удаления
git add -u                                       # проиндексировать только изменённые и удалённые отслеживаемые файлы
git add -p                                       # интерактивно выбрать фрагменты для индексации
git add -N <file>                                # intent to add: новый файл становится виден в git diff
git add -f <file>                                # проиндексировать файл, даже если он игнорируется
git commit -m "<message>"                        # закоммитить проиндексированный снимок
git commit                                       # написать сообщение в редакторе
git commit -am "<message>"                       # проиндексировать отслеживаемые файлы и закоммитить за один шаг
git commit --amend                               # переписать последний коммит (сообщение и/или содержимое)
git commit --amend --no-edit                     # добавить проиндексированные изменения в последний коммит
git commit --allow-empty -m "<message>"          # коммит без изменений, например чтобы запустить CI
```

### 🚚 Удаление и перемещение файлов

```bash
git rm <file>                                    # удалить файл и проиндексировать удаление
git rm --cached <file>                           # перестать отслеживать файл, но оставить его на диске
git rm -r --cached <directory>                   # ... то же для директории
git mv <old-path> <new-path>                     # переименовать или переместить файл и проиндексировать изменение
```

### 📝 Хорошие сообщения коммитов

```text
feat(auth): add sign-in with SSH keys

Explain what changed and why, not how. Wrap the body at 72 characters
and keep the subject under about 50, in the imperative mood.

Closes #42
```

[Conventional Commits](https://www.conventionalcommits.org) придают заголовку машиночитаемую форму,
`<type>(<scope>): <description>`, на основе которой генерируются changelog и семантические версии:

| Тип | Когда использовать | Gitmoji (необязательно) |
| --- | --- | --- |
| `feat` | новая функциональность | ✨ |
| `fix` | исправление ошибки | 🐛 |
| `docs` | только документация | 📝 |
| `style` | форматирование, логика не меняется | 🎨 |
| `refactor` | реструктуризация кода, поведение то же | ♻️ |
| `perf` | быстрее или легче, поведение то же | ⚡ |
| `test` | только тесты | ✅ |
| `build` / `ci` | система сборки, пайплайны, зависимости | 👷 |
| `chore` | сопровождение и рутинные задачи | 🔧 |
| `revert` | откат предыдущего коммита | ⏪ |

Знак `!` после типа (`feat!:`) или футер `BREAKING CHANGE:` обозначает несовместимое изменение.

## 🔍 Сравнение изменений

```bash
git diff                                         # рабочее дерево vs индекс: что ещё не проиндексировано
git diff --staged                                # индекс vs последний коммит: что войдёт в коммит
git diff HEAD                                    # рабочее дерево vs последний коммит: всё сразу
git diff <commit> <commit>                       # между двумя коммитами
git diff <branch-a>..<branch-b>                  # между вершинами двух веток
git diff <branch-a>...<branch-b>                 # что изменилось в branch-b с момента ответвления от branch-a
git diff -- <file>                               # ограничить diff одним путём
git diff --stat                                  # сводка: файлы и число изменённых строк
git diff --name-only                             # только имена изменённых файлов
git diff --word-diff                             # подсвечивать изменённые слова, а не строки
git diff --check                                 # найти ошибки в пробелах и маркеры конфликтов
git difftool                                     # открыть diff в графическом инструменте
```

## 📜 Просмотр истории

```bash
git log                                          # история текущей ветки
git log --oneline                                # по одной строке на коммит
git log --oneline --graph --all                  # граф всех веток
git log -n 5                                     # последние 5 коммитов
git log --stat                                   # файлы, изменённые каждым коммитом
git log -p -- <file>                             # история файла вместе с diff
git log --follow -- <file>                       # история файла с учётом переименований
git log --author="<name>"                        # коммиты автора
git log --since="2 weeks ago" --until="yesterday"  # коммиты за период
git log --grep="<text>"                          # коммиты, в сообщении которых есть текст
git log -S "<string>"                            # коммиты, добавившие или удалившие строку (pickaxe)
git log -G "<regex>"                             # коммиты, diff которых совпадает с регулярным выражением
git log -L <start>,<end>:<file>                  # история диапазона строк
git log -L :<function>:<file>                    # история функции
git log main..<branch>                           # коммиты ветки, которых нет в main
git log --first-parent main                      # только основная линия: каждое слияние — один шаг
git log --pretty=format:"%h %an %ar %s"          # свой формат: хеш, автор, дата, заголовок
git show <commit>                                # метаданные и diff коммита
git show <commit>:<file>                         # файл в том виде, в каком он был в этом коммите
git shortlog -sn                                 # число коммитов по авторам
git describe --tags                              # ближайший тег, например v1.2.0-3-gabc1234
```

### 🔎 Кто что изменил

```bash
git blame <file>                                 # последний коммит, затронувший каждую строку
git blame -L 10,30 <file>                        # только строки с 10 по 30
git blame -w -C -C -C <file>                     # игнорировать пробелы, отслеживать перемещённый и скопированный код
git blame --ignore-revs-file .git-blame-ignore-revs <file>  # пропускать коммиты, которые только форматируют код
git last-modified                                # последний коммит для каждого файла (экспериментально)
```

> [!TIP]
> GitHub тоже читает `.git-blame-ignore-revs` из корня репозитория, так что коммиты с массовым
> переформатированием больше не скрывают настоящих авторов в веб-интерфейсе blame.

## 🎯 Как указать коммит

| Синтаксис | Значение |
| --- | --- |
| `HEAD` | коммит, который сейчас извлечён |
| `HEAD~1`, `HEAD~3` | родитель, прадед (по первым родителям) |
| `HEAD^2` | второй родитель коммита слияния |
| `<branch>@{upstream}`, `@{u}` | upstream указанной ветки, upstream текущей ветки |
| `@{-1}` | ветка, на которой вы были до этого |
| `HEAD@{2}` | где был HEAD два перемещения назад (по reflog) |
| `main@{yesterday}` | где была main вчера в этом клоне |
| `A..B` | коммиты, достижимые из B, но не из A |
| `A...B` | коммиты, достижимые из одной из сторон, но не из обеих |
| `<tag>^{}` | коммит, на который указывает аннотированный тег |
| `:/<text>` | самый новый коммит, сообщение которого совпадает с текстом |
| `<commit>:<path>` | файл или директория в том виде, в каком они сохранены в коммите |

## 🌿 Ветки

```bash
git branch                                       # список локальных веток
git branch -a                                    # локальные ветки и ветки удалённого отслеживания
git branch -vv                                   # последний коммит, upstream и ahead/behind для каждой ветки
git branch --show-current                        # имя текущей ветки
git branch <branch>                              # создать ветку (без переключения)
git switch <branch>                              # переключиться на ветку
git switch -c <branch>                           # создать ветку и переключиться на неё
git switch -c <branch> origin/<branch>           # локальная ветка из удалённой
git switch -                                     # вернуться на предыдущую ветку
git switch --detach <commit>                     # посмотреть коммит (detached HEAD)
git branch -m <new-name>                         # переименовать текущую ветку
git branch -m <old-name> <new-name>              # переименовать другую ветку
git branch -d <branch>                           # удалить слитую ветку
git branch -D <branch>                           # принудительно удалить ветку, даже с неслитыми коммитами
git branch --merged main                         # ветки, уже слитые в main
git branch --no-merged main                      # ветки с работой, которой ещё нет в main
git branch -u origin/<branch>                    # задать upstream текущей ветки
git branch --delete-merged 'origin/*' --dry-run  # локальные ветки, чья работа уже есть в их upstream (Git ≥ 2.56)
```

> [!NOTE]
> `git switch <branch>` также создаёт локальную ветку, если ветка с таким именем есть ровно в одном
> удалённом репозитории.

### 🧭 От `checkout` к `switch` и `restore`

`git checkout` выполняет две не связанные между собой задачи, поэтому в Git 2.23 её разделили на две более
понятные команды:

| Классический вариант | Современный вариант |
| --- | --- |
| `git checkout <branch>` | `git switch <branch>` |
| `git checkout -b <branch>` | `git switch -c <branch>` |
| `git checkout <commit>` | `git switch --detach <commit>` |
| `git checkout -- <file>` | `git restore <file>` |
| `git checkout <commit> -- <file>` | `git restore --source=<commit> <file>` |
| `git reset HEAD <file>` | `git restore --staged <file>` |

### 🔄 Переименование ветки локально и в удалённом репозитории

```bash
git branch -m <old-name> <new-name>              # переименовать локально
git push -u origin <new-name>                    # опубликовать новое имя и отслеживать его
git push origin --delete <old-name>              # удалить старое имя в удалённом репозитории
```

> [!TIP]
> На GitHub переименование ветки в *Settings → Branches* также перенацеливает открытые пул-реквесты
> и настраивает перенаправление со старого имени.

## 🔀 Слияние, rebase и cherry-pick

```bash
git merge <branch>                               # слить ветку в текущую
git merge --ff-only <branch>                     # слить, только если возможна перемотка (fast-forward)
git merge --no-ff <branch>                       # всегда создавать коммит слияния
git merge --squash <branch>                      # проиндексировать изменения ветки как один новый коммит
git merge --abort                                # отказаться от слияния с конфликтами
git rebase main                                  # перенести коммиты текущей ветки поверх main
git rebase -i HEAD~5                             # отредактировать, переупорядочить, объединить последние 5 коммитов
git rebase -i --autosquash main                  # автоматически применить коммиты fixup! и squash!
git rebase --onto <new-base> <old-base> <branch>  # перенести диапазон коммитов на новую базу
git rebase --continue                            # продолжить после разрешения конфликта
git rebase --skip                                # пропустить конфликтующий коммит
git rebase --abort                               # отменить и вернуться в исходное состояние
git cherry-pick <commit>                         # скопировать один коммит в текущую ветку
git cherry-pick -x <commit>                      # ... и записать исходный хеш в сообщение
git cherry-pick <first>^..<last>                 # скопировать диапазон коммитов, включая оба конца
git cherry-pick --no-commit <commit>             # применить изменения без коммита
```

### 💥 Разрешение конфликтов

```text
<<<<<<< HEAD
ваша версия (ours)
||||||| base
общий предок (виден при merge.conflictStyle zdiff3)
=======
входящая версия (theirs)
>>>>>>> feature
```

```bash
git status                                       # список конфликтующих файлов (both modified)
git diff                                         # показать конфликтующие фрагменты
git mergetool                                    # разрешить в настроенном графическом инструменте
git restore --ours <file>                        # оставить нашу версию файла
git restore --theirs <file>                      # оставить их версию файла
git add <file>                                   # отметить файл как разрешённый
git add --resolved .                             # проиндексировать разрешённые файлы, отказ при оставшихся маркерах (Git ≥ 2.56)
git merge --continue                             # завершить слияние (или: git rebase --continue)
```

> [!IMPORTANT]
> Во время **rebase** стороны меняются местами: *ours* — это ветка, **на которую** вы делаете rebase,
> а *theirs* — **ваш** переносимый коммит.

### 🆚 Слияние или rebase?

| | Слияние | Rebase |
| --- | --- | --- |
| История | правдивая и ветвистая, с коммитами слияния | линейная и легко читается |
| Существующие коммиты | не меняются | переписываются (новые хеши) |
| Конфликты | разрешаются один раз | может понадобиться разрешать их в каждом коммите |
| Безопасно для общих веток | ✅ да | ❌ только для коммитов, которых больше ни у кого нет |

> [!CAUTION]
> **Золотое правило:** никогда не делайте rebase коммитов, которые другие уже забрали к себе. Делайте rebase
> своей ветки, а затем сливайте её.

## 📡 Удалённые репозитории и синхронизация

```bash
git remote -v                                    # список удалённых репозиториев с их URL
git remote add <name> <url>                      # добавить удалённый репозиторий
git remote rename <old> <new>                    # переименовать удалённый репозиторий
git remote remove <name>                         # удалить удалённый репозиторий
git remote set-url origin <url>                  # сменить URL, например после переименования репозитория
git remote show origin                           # ветки, отслеживание и устаревшие ссылки удалённого репозитория
git fetch                                        # скачать новые коммиты и ветки, ничего не меняя локально
git fetch --all --prune                          # все удалённые репозитории; забыть ветки, удалённые на сервере
git pull                                         # fetch, затем интеграция в текущую ветку
git pull --rebase                                # fetch, затем rebase локальных коммитов поверх
git pull --ff-only                               # разрешать только перемотку (fast-forward)
git push                                         # отправить текущую ветку в её upstream
git push -u origin <branch>                      # первый push: создать удалённую ветку и отслеживать её
git push origin HEAD                             # отправить текущую ветку под тем же именем
git push --force-with-lease                      # принудительный push, только если никто не отправил ничего за это время
git push --force-with-lease --force-if-includes  # ... безопасно и при фоновых fetch
git push origin --delete <branch>                # удалить удалённую ветку
git push --dry-run                               # показать, что будет отправлено
git ls-remote origin                             # список ссылок в удалённом репозитории
```

> [!WARNING]
> Используйте `--force-with-lease` вместо `--force`: обычный `--force` молча затирает коммиты, которые
> коллеги успели отправить за это время.

### 🔁 Обновление форка

```bash
git remote add upstream <original-repo-url>      # один раз: связать с исходным репозиторием
git fetch upstream                               # скачать его изменения
git switch main                                  # перейти на свою ветку main
git merge --ff-only upstream/main                # догнать без коммита слияния
git push origin main                             # обновить свой форк на GitHub
```

GitHub CLI делает то же самое одной командой: `gh repo sync <user>/<fork>`.

## ⏪ Отмена и восстановление

| Я хочу… | Команда |
| --- | --- |
| Отменить непроиндексированные изменения в файле | `git restore <file>` |
| Отменить все непроиндексированные изменения | `git restore .` |
| Убрать файл из индекса, сохранив изменения | `git restore --staged <file>` |
| Вернуть файл из другого коммита | `git restore --source=<commit> <file>` |
| Изменить сообщение последнего коммита | `git commit --amend -m "<message>"` |
| Добавить забытый файл в последний коммит | `git add <file>`, затем `git commit --amend --no-edit` |
| Отменить последний коммит, оставив изменения в индексе | `git reset --soft HEAD~1` |
| Отменить последний коммит, оставив изменения вне индекса | `git reset HEAD~1` |
| Выбросить последний коммит вместе с его изменениями | `git reset --hard HEAD~1` |
| Отменить уже отправленный коммит | `git revert <commit>` |
| Отменить отправленный коммит слияния | `git revert -m 1 <merge-commit>` |
| Отменить только что сделанный merge, rebase или reset | `git reset --hard ORIG_HEAD` |
| Восстановить удалённую ветку или потерянный коммит | `git reflog`, затем `git branch <name> <hash>` |
| Перестать отслеживать файл, который теперь игнорируется | `git rm --cached <file>` |
| Удалить неотслеживаемые файлы | `git clean -n`, затем `git clean -fd` |

### 🧱 `reset`, `revert` и `restore`

| Команда | Что меняет | Безопасно для отправленных коммитов |
| --- | --- | --- |
| `git restore` | файлы в рабочем дереве или в индексе | ✅ (не трогает коммиты) |
| `git revert` | добавляет новый коммит, отменяющий старый | ✅ |
| `git reset` | перемещает ветку на другой коммит | ❌ переписывает историю |

| Режим `git reset` | Ветка | Индекс | Рабочее дерево |
| --- | --- | --- | --- |
| `--soft` | перемещается | сохраняется | сохраняется |
| `--mixed` (по умолчанию) | перемещается | сбрасывается | сохраняется |
| `--hard` | перемещается | сбрасывается | **сбрасывается: незакоммиченная работа теряется** |

### 🆘 Восстановление потерянных изменений

```bash
git reflog                                       # все положения HEAD — ваша страховка
git reflog show <branch>                         # все положения ветки
git branch <name> <hash>                         # вернуть потерянный коммит в виде ветки
git reset --hard HEAD@{1}                        # вернуться туда, где HEAD был одно перемещение назад
git fsck --lost-found                            # найти «висячие» коммиты, на которые не указывает ни одна ссылка
```

> [!NOTE]
> По умолчанию записи reflog хранятся 90 дней (30 дней для коммитов, которые стали недостижимы) и есть только
> в вашем клоне. Незакоммиченные изменения, которые ни разу не индексировались, восстановить нельзя.

### 🧹 Очистка рабочего дерева

```bash
git clean -n                                     # пробный запуск: что будет удалено
git clean -fd                                    # удалить неотслеживаемые файлы и директории
git clean -fdx                                   # ... и игнорируемые файлы тоже: сборки, кеши, .env!
git clean -i                                     # выбрать интерактивно
```

### 🩹 Коммит не в ту ветку

```bash
git switch <right-branch>                        # перейти в ветку, где должен быть коммит
git cherry-pick <commit>                         # скопировать туда коммит
git switch <wrong-branch>                        # вернуться назад
git reset --hard HEAD~1                          # убрать коммит из неправильной ветки
```

## 📦 Отложенные изменения (stash)

```bash
git stash                                        # отложить проиндексированные и непроиндексированные изменения отслеживаемых файлов
git stash push -m "<message>"                    # ... с описанием
git stash -u                                     # включая неотслеживаемые файлы
git stash -a                                     # включая неотслеживаемые и игнорируемые файлы
git stash -p                                     # выбрать фрагменты, которые нужно отложить
git stash --staged                               # отложить только проиндексированное
git stash push -- <path>                         # отложить только некоторые пути
git stash list                                   # список отложенных изменений
git stash show -p stash@{1}                      # diff одной записи stash
git stash apply                                  # применить последнюю запись stash и оставить её
git stash pop                                    # применить последнюю запись stash и удалить её
git stash pop --index                            # ... и восстановить то, что было в индексе
git stash drop stash@{1}                         # удалить одну запись stash
git stash clear                                  # удалить все записи stash
git stash branch <branch>                        # новая ветка от базы stash с применёнными изменениями
git stash export --to-ref refs/stashes/backup    # сохранить все записи stash в одну ссылку, например чтобы отправить их
```

## 🔖 Теги и релизы

```bash
git tag                                          # список тегов
git tag -l "v1.*"                                # теги, подходящие под шаблон
git tag --sort=-v:refname                        # сначала самая новая версия
git tag <tag>                                    # легковесный тег на HEAD
git tag -a <tag> -m "<message>"                  # аннотированный тег: автор, дата, сообщение
git tag -a <tag> <commit> -m "<message>"         # поставить тег на более старый коммит
git tag -s <tag> -m "<message>"                  # подписанный аннотированный тег
git show <tag>                                   # сведения о теге и помеченный коммит
git describe --tags --abbrev=0                   # последний тег, достижимый из HEAD
git switch --detach <tag>                        # посмотреть код релиза
git push origin <tag>                            # отправить один тег
git push --follow-tags                           # отправить коммиты и их аннотированные теги
git push origin --tags                           # отправить все теги, включая легковесные
git tag -d <tag>                                 # удалить локальный тег
git push origin --delete refs/tags/<tag>         # удалить тег в удалённом репозитории
```

> [!TIP]
> Для релизов используйте **аннотированные** теги: у них есть автор, дата и сообщение, на них опирается
> `git describe`, а `push.followTags` отправляет их автоматически. Называйте версии по правилам
> [семантического версионирования](https://semver.org): `vMAJOR.MINOR.PATCH`.

### 🔄 Переименование тега локально и в удалённом репозитории

```bash
git tag -a <new-tag> <old-tag>^{} -m "<message>"  # новый аннотированный тег на том же коммите
git tag -d <old-tag>                             # удалить старый тег локально
git push origin <new-tag> :refs/tags/<old-tag>   # отправить новый тег и удалить старый
```

> [!WARNING]
> `git tag <new> <old>` для аннотированного тега создаёт тег, который указывает на старый **объект тега**,
> а его имя по-прежнему `<old>`. Суффикс `^{}` заставляет новый тег указывать на сам коммит.

## 🪄 Переписывание истории

Интерактивный rebase открывает список задач, в котором каждая строка — это коммит:

| Команда | Действие |
| --- | --- |
| `pick` | оставить коммит |
| `reword` (`r`) | оставить коммит, но изменить сообщение |
| `edit` (`e`) | остановиться, чтобы дополнить или разделить коммит |
| `squash` (`s`) | слить с предыдущим коммитом, объединив сообщения |
| `fixup` (`f`) | слить с предыдущим коммитом, сохранив его сообщение |
| `drop` (`d`) | удалить коммит |
| `exec` (`x`) | выполнить команду оболочки, например тесты |

Строки можно переставлять; сохранение файла запускает rebase.

### 🧷 Исправление старого коммита

```bash
git commit --fixup <commit>                      # записать исправление для более старого коммита
git rebase -i --autosquash <commit>~1            # влить его в тот коммит
```

### ➗ Разделение коммита

```bash
git rebase -i <commit>~1                         # пометить коммит как edit
git reset HEAD~1                                 # отменить его, сохранив изменения в рабочем дереве
git add -p                                       # проиндексировать первую часть
git commit -m "<first-message>"                  # закоммитить её и повторить для следующих частей
git rebase --continue                            # завершить
```

### 🧪 `git history` (экспериментальная команда)

```bash
git history reword <commit>                      # изменить сообщение без полноценного rebase
git history split <commit>                       # интерактивно разделить коммит
git history fixup <commit>                       # влить проиндексированные изменения в старый коммит
git history drop <commit>                        # удалить коммит и перенести его потомков (Git ≥ 2.56)
```

### 🔥 Удаление файла или секрета из всей истории

```bash
git filter-repo --path <file> --invert-paths     # удалить файл из всех коммитов
git filter-repo --replace-text <expressions-file>  # заменить текст, например пароли, во всей истории
```

[`git filter-repo`](https://github.com/newren/git-filter-repo) — отдельный инструмент
(`brew install git-filter-repo` или `pip install git-filter-repo`); проект Git рекомендует его вместо
`git filter-branch`.

> [!CAUTION]
> Отправленный секрет скомпрометирован: **сначала отзовите и замените его**, затем очистите историю, сделайте
> force-push и попросите всех заново клонировать репозиторий.

## 🐛 Поиск ошибок

### 🔭 Двоичный поиск с `bisect`

```bash
git bisect start                                 # начать сеанс bisect
git bisect bad                                   # текущий коммит сломан
git bisect good <commit>                         # этот более старый коммит (или тег) был в порядке
git bisect good                                  # после проверки шага: работает
git bisect bad                                   # после проверки шага: сломано
git bisect skip                                  # этот шаг нельзя проверить
git bisect run <test-command>                    # автоматизация: код 0 = good, 125 = skip, другой = bad
git bisect reset                                 # завершить сеанс и вернуться в исходную точку
```

### 🔦 Поиск

```bash
git grep "<text>"                                # искать в отслеживаемых файлах
git grep -n "<text>" <commit>                    # ... в другом коммите, с номерами строк
git grep -p "<text>"                             # показывать функцию вокруг каждого совпадения
git range-diff <base> <old-tip> <new-tip>        # сравнить две версии ветки, например до и после rebase
```

## 🧰 Продвинутые инструменты

### 🌳 Worktree: несколько веток одновременно

```bash
git worktree add ../<directory> <branch>         # извлечь ветку в другую директорию
git worktree add -b <new-branch> ../<directory>  # ... в новой ветке
git worktree list                                # список рабочих деревьев
git worktree remove ../<directory>               # удалить рабочее дерево
git worktree prune                               # забыть рабочие деревья, удалённые вручную
```

### 🧩 Подмодули

```bash
git submodule add <url> <path>                   # добавить другой репозиторий как поддиректорию
git submodule update --init --recursive          # загрузить и извлечь все подмодули
git submodule update --remote                    # сдвинуть подмодули на последний коммит их upstream
git submodule status                             # на каком коммите находится каждый подмодуль
git submodule foreach --recursive 'git fetch'    # выполнить команду в каждом подмодуле
git rm <path>                                    # удалить подмодуль
```

### 🐘 Большие репозитории

```bash
git clone --filter=blob:none --sparse <url>      # быстрый клон без файлов из других директорий
git sparse-checkout set <directory>...           # работать только с некоторыми директориями
git sparse-checkout add <directory>              # добавить директорию
git sparse-checkout disable                      # вернуться к полному рабочему дереву
git backfill                                     # докачать недостающие файлы частичного клона пакетами (экспериментально)
git maintenance start                            # фоновое обслуживание: prefetch, commit-graph, repack
```

### 🧽 Обслуживание и экспорт

```bash
git gc                                           # упаковать объекты и удалить недостижимые
git fsck                                         # проверить целостность репозитория
git count-objects -vH                            # размер репозитория на диске
git repo structure                               # количество ссылок и объектов (экспериментально)
git archive --format=zip -o <file>.zip HEAD      # экспортировать снимок без директории .git
git bundle create <file>.bundle --all            # весь репозиторий в одном файле для передачи офлайн
git notes add -m "<note>" <commit>               # прикрепить заметку к коммиту, не меняя его
```

### 🪝 Хуки

Хуки — это скрипты, которые Git запускает при событиях вроде `pre-commit`, `commit-msg` или `pre-push`. Они
лежат в `.git/hooks/` (не версионируется) или в директории, заданной через `core.hooksPath`. Чтобы делиться
ими с командой, используйте фреймворк вроде [pre-commit](https://pre-commit.com), как это сделано в этом
репозитории.

```bash
git config core.hooksPath .githooks              # использовать версионируемые хуки из .githooks/
git hook run pre-commit                          # запустить хук вручную
git commit --no-verify                           # один раз пропустить хуки pre-commit и commit-msg
```

## 🙈 .gitignore и .gitattributes

`.gitignore` перечисляет файлы, которые Git не должен отслеживать; `.gitattributes` указывает Git, как обращаться
с отслеживаемыми файлами: окончания строк, бинарные файлы, diff, слияния, статистика GitHub.

| Шаблон | Чему соответствует |
| --- | --- |
| `*.log` | все файлы `.log` в любой директории |
| `build/` | все директории с именем `build` |
| `/build` | `build` только в корне репозитория |
| `docs/*.pdf` | PDF непосредственно в `docs/` |
| `docs/**/*.pdf` | PDF на любой глубине внутри `docs/` |
| `!keep.log` | снова включить файл, проигнорированный предыдущим правилом |

```bash
git check-ignore -v <path>                       # какое правило и из какого файла игнорирует путь
git status --ignored                             # показывать и игнорируемые файлы
git ls-files --others --ignored --exclude-standard  # список всех игнорируемых файлов
git rm -r --cached . && git add .                # заново применить .gitignore к уже отслеживаемым файлам
git check-attr -a -- <file>                      # атрибуты, которые применяются к файлу
git ls-files --eol                               # окончания строк в индексе и в рабочем дереве
git add --renormalize .                          # применить новые правила окончаний строк к отслеживаемым файлам
```

| Где правила | Общие для команды | Для чего |
| --- | --- | --- |
| `.gitignore` | ✅ в репозитории | результаты сборки, зависимости, секреты проекта |
| `.git/info/exclude` | ❌ только этот клон | личные файлы в одном репозитории |
| `~/.config/git/ignore` | ❌ все ваши репозитории | файлы ОС и редакторов: `.DS_Store`, `.idea/` |

В репозитории есть готовые к использованию шаблоны с комментариями:
[`default.gitignore`](templates/default.gitignore) и [`default.gitattributes`](templates/default.gitattributes).

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
```

📘 [Полное руководство](docs/ru/gitignore-gitattributes.md) объясняет синтаксис, каждый блок обоих шаблонов
и то, как внедрить их в существующий репозиторий.

## 🐙 GitHub и GitHub CLI

```bash
gh auth login                                    # войти в GitHub
gh repo clone <owner>/<repo>                     # клонировать репозиторий
gh repo create <name> --private --source=. --push  # создать репозиторий из текущей директории
gh repo fork <owner>/<repo> --clone              # сделать форк и клонировать его
gh repo sync                                     # обновить локальный репозиторий с GitHub
gh pr create --fill                              # открыть пул-реквест из текущей ветки
gh pr list                                       # список открытых пул-реквестов
gh pr checkout <number>                          # извлечь пул-реквест локально
gh pr status                                     # ваши пул-реквесты и их проверки
gh pr merge <number> --squash --delete-branch    # слить и удалить ветку
gh issue create                                  # создать issue
gh release create <tag> --generate-notes         # опубликовать релиз с автоматически созданными заметками
gh browse                                        # открыть репозиторий в браузере
```

| Возможность | Что даёт |
| --- | --- |
| `Closes #42` в пул-реквесте или коммите | закрывает issue после слияния в ветку по умолчанию |
| `.github/CODEOWNERS` | автоматические запросы на ревью у владельцев пути |
| `.github/workflows/*.yml` | GitHub Actions: CI/CD при push, пул-реквесте, теге, по расписанию |
| Защита веток / наборы правил (rulesets) | обязательные ревью и проверки, запрет force-push в `main` |
| `.git-blame-ignore-revs` | коммиты форматирования скрыты в blame |

## 🚦 Рабочие процессы и лучшие практики

### 🌱 Работа через feature-ветки

```bash
git switch main && git pull                      # начать с актуальной main
git switch -c feat/<short-name>                  # одна ветка на одно изменение
git add -p && git commit                         # маленькие сфокусированные коммиты
git fetch origin && git rebase origin/main       # не отставать от main
git push -u origin feat/<short-name>             # опубликовать ветку
gh pr create --fill                              # открыть пул-реквест и запросить ревью
git switch main && git pull && git branch -d feat/<short-name>  # после слияния: навести порядок
```

### ✅ Полезные привычки

- **Коммитьте часто и понемногу**: одно логическое изменение на коммит и сообщение, объясняющее *зачем*.
- **Делайте pull перед push** и регулярно вливайте `main` в долгоживущие ветки.
- **Никогда не коммитьте секреты**: держите `.env` и ключи в `.gitignore`, включите сканирование секретов,
  меняйте утёкшие.
- **Не переписывайте общую историю**; если приходится делать force-push своей ветки, используйте `--force-with-lease`.
- **Защитите `main`**: пул-реквесты, ревью и зелёный CI перед слиянием.
- **Отмечайте релизы** аннотированными тегами с семантическими версиями и ведите `CHANGELOG.md`.
- **Фиксируйте окончания строк** через `.gitattributes`, а не полагайтесь на `core.autocrlf` у каждого.
- **Подписывайте коммиты**, чтобы другие могли доверять их авторству.

## 🔬 Под капотом

Git — это база данных с адресацией по содержимому, в которой хранятся объекты четырёх типов:

| Объект | Содержит |
| --- | --- |
| **blob** | содержимое файла |
| **tree** | директорию: имена, режимы и blob или tree, на которые они указывают |
| **commit** | tree, родительский коммит (коммиты), автора, коммиттера и сообщение |
| **tag** | аннотированный тег: целевой объект, автора тега и сообщение |

```bash
git cat-file -t <object>                         # тип объекта
git cat-file -p <object>                         # содержимое объекта
git ls-tree HEAD                                 # дерево последнего коммита
git rev-parse HEAD                               # полный хеш ревизии
git rev-parse --show-toplevel                    # корневая директория репозитория
git hash-object <file>                           # хеш, который получит файл как blob
git show-ref                                     # все ссылки и их хеши
git for-each-ref --sort=-committerdate refs/heads/  # ветки, сначала самые свежие
git repo info --all                              # метаданные репозитория: хеш, формат ссылок... (экспериментально)
```

```text
.git/
├── HEAD            текущая ветка, например "ref: refs/heads/main"
├── config          настройки этого репозитория (git config --local)
├── index           индекс (staging area)
├── objects/        блобы, деревья, коммиты и теги
├── refs/
│   ├── heads/      локальные ветки
│   ├── remotes/    ветки удалённого отслеживания
│   └── tags/       теги
├── logs/           журналы ссылок (reflog)
└── hooks/          клиентские хуки
```

> [!NOTE]
> **Взгляд в будущее: Git 3.0.** Новые репозитории по умолчанию получат ветку `main`, хеш SHA-256 и хранилище
> ссылок `reftable`. Существующие репозитории не конвертируются. Уже сейчас это можно включить через
> `init.defaultBranch main`, `git init --object-format=sha256` и `git init --ref-format=reftable`.

## 📚 Полезные ссылки

- [Справочное руководство Git](https://git-scm.com/docs) и бесплатная [книга Pro Git](https://git-scm.com/book)
- [Примечания к выпускам Git](https://github.com/git/git/tree/master/Documentation/RelNotes) и
  [обзоры новинок Git в блоге GitHub](https://github.blog/open-source/git/)
- [Грядущие несовместимые изменения в Git 3.0](https://git-scm.com/docs/BreakingChanges)
- [Руководство по GitHub CLI](https://cli.github.com/manual/)
- [Learn Git Branching](https://learngitbranching.js.org): интерактивные наглядные упражнения
- [Oh Shit, Git!?!](https://ohshitgit.com): исправление частых ошибок простым языком
- [Conventional Commits](https://www.conventionalcommits.org) и [семантическое версионирование](https://semver.org)
- [Коллекция шаблонов `.gitignore` от GitHub](https://github.com/github/gitignore)

<!-- end:content -->

---

## 🤝 Участие в проекте

Исправления, новые команды и переводы приветствуются. Прочитайте [CONTRIBUTING.md](CONTRIBUTING.md): изменение
начинается с issue и попадает в проект через pull request, вносится на всех языках, а `make check` запускает
хуки и тесты, как и CI.

## 📄 Лицензия

[MIT](LICENSE) © Dmytro Palahin. Историю релизов см. в [журнале изменений](CHANGELOG.md).
