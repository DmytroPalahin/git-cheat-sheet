[English](../en/gitignore-gitattributes.md) · [Français](../fr/gitignore-gitattributes.md) · [Русский](../ru/gitignore-gitattributes.md) · **Українська**

# 🙈 .gitignore і .gitattributes: повний посібник

[← Назад до шпаргалки](../../README.uk.md)

<!-- start:content -->

## 🚀 Швидкий старт

Репозиторій містить два шаблони з коментарями: [`default.gitignore`](../../templates/default.gitignore) і
[`default.gitattributes`](../../templates/default.gitattributes). Щоб використати їх у проєкті:

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
git add .gitignore .gitattributes                # додати обидва файли до індексу
git add --renormalize .                          # застосувати правила закінчень рядків до відстежуваних файлів
git commit -m "chore: add .gitignore and .gitattributes"
```

Потім видаліть блоки мов та інструментів, якими ви не користуєтеся: коротший файл легше перевіряти.

## 🙈 Як працює .gitignore

Файл `.gitignore` перелічує патерни **невідстежуваних** файлів, які Git не повинен пропонувати додати. На файли,
що вже відстежуються, він ніяк не впливає.

### 📍 Звідки беруться правила ігнорування

Від найвищого пріоритету до найнижчого:

| Джерело | Спільне | Що зазвичай містить |
| --- | --- | --- |
| `.gitignore` у каталозі файлу, потім у кожному батьківському аж до кореня | ✅ у репозиторії | результати збирання, залежності, секрети проєкту |
| `.git/info/exclude` | ❌ лише цей клон | особисті тимчасові файли в одному репозиторії |
| `core.excludesFile`, типово `~/.config/git/ignore` | ❌ усі ваші репозиторії | файли ОС і редакторів |

У межах одного файлу перемагає **останній** відповідний патерн. `.gitignore` у підкаталозі діє лише на цей
каталог і вкладені в нього.

### 📐 Синтаксис патернів

| Патерн | Правило | Чому відповідає |
| --- | --- | --- |
| `# text` | коментар | — |
| `\#name`, `\!name` | екранує `#` або `!` на початку | `#name`, `!name` |
| `name` | без скісної риски: на будь-якій глибині | `name`, `a/b/name` |
| `name/` | скісна риска в кінці: лише каталоги | каталог `name`, але не файл `name` |
| `/name` | скісна риска на початку: відносно `.gitignore` | `name` лише поруч із `.gitignore` |
| `a/name` | скісна риска всередині: відносно `.gitignore` | лише `a/name` |
| `*` | будь-які символи, крім `/` | `*.log` |
| `?` | один символ, крім `/` | `file?.txt` |
| `[a-z]`, `[!a-z]` | один символ із набору або не з нього | `v[0-9].txt` |
| `**/name` | у будь-якому каталозі | `name`, `a/b/name` |
| `name/**` | усе всередині | `name/a`, `name/a/b` |
| `a/**/b` | нуль або більше каталогів між ними | `a/b`, `a/x/y/b` |
| `!pattern` | заперечення: знову включає те, що проігнорував попередній патерн | — |

Пробіли в кінці рядка ігноруються, якщо їх не екрановано зворотною скісною рискою.

### 🪤 Пастки

1. **Відстежувані файли залишаються відстежуваними.** Новий патерн не видаляє файл із репозиторію; виконайте
   `git rm --cached <file>` і створіть коміт.
2. **Файл усередині ігнорованого каталогу не можна включити назад.** З `logs/` і `!logs/keep.txt`
   файл `keep.txt` залишається ігнорованим, бо Git узагалі не заглядає в `logs/`. Натомість ігноруйте вміст:
   `logs/*`, а потім `!logs/keep.txt`.
3. **Чутливість до регістру залежить від `core.ignoreCase`**, який має значення `true` на типових файлових
   системах macOS і Windows та `false` у Linux.
4. **Git не відстежує порожні каталоги.** За домовленістю в них кладуть порожній файл `.gitkeep`; для самого
   Git це ім’я нічого не означає.
5. **`.gitignore` не захищає секрети, які вже закомічено.** Замініть їх на нові, потім очистіть історію
   (див. розділ *Переписування історії* у шпаргалці).

### 🔍 Налагодження

```bash
git check-ignore -v <path>                       # правило, файл і рядок, через які шлях ігнорується
git check-ignore -v --no-index <path>            # ... навіть якщо шлях відстежується
git status --ignored                             # показати ігноровані файли разом зі статусом
git ls-files --others --ignored --exclude-standard  # усі ігноровані файли
git rm -r --cached . && git add .                # заново застосувати правила до відстежуваних файлів; перевірте перед комітом
```

## 📦 Типовий шаблон .gitignore

[`templates/default.gitignore`](../../templates/default.gitignore) поділено на блоки, кожен із заголовком
`# ---- name ----`. У таблиці пов’язані блоки згруповано під тими назвами, які вони мають у файлі:

| Блоки | Що ігнорує | Примітки |
| --- | --- | --- |
| local configuration | `conf/**/local/**`, `conf/**/*credentials*` | локальні налаштування й облікові дані в стилі Kedro; `.gitkeep` залишається |
| directories | вміст `data/`, кожного `logs/` і `creds/` | структура тек і файли `.gitkeep` залишаються в репозиторії |
| github | нічого | `.github/` закоментовано: workflows треба комітити |
| IDE settings, vim, emacs, pycharm, vscode | файли JetBrains, VS Code, Eclipse, Sublime Text, Vim і Emacs | видаліть рядок, якщо ваша команда спільно використовує ці налаштування |
| macOS, windows, linux | метадані операційної системи, інсталяційні пакети Windows | `Icon[^[:alnum:]]` відповідає файлу `Icon\r` у macOS |
| databases | бази даних SQLite з їхнім журналом, журналом випереджувального запису та файлом спільної пам’яті, бази даних DuckDB | `*.db` також відповідає файлу `Thumbs.db` з Windows |
| c extensions, cmake build trees, coverage and fuzzing by-products, flex | об’єктні файли, бібліотеки, дерева збирання CMake, артефакти покриття й фазингу, згенеровані лексичні аналізатори | |
| python / uv, packaging, pyinstaller, installer logs, unit test / coverage reports, mypy / pytest caches, pyre | байт-код, пакування, PyInstaller, покриття, засоби перевірки типів | `lib/` закоментовано навмисно |
| translations, django, flask, scrapy, sphinx, pybuilder, jupyter notebook, ipython, celery, sageMath, mkdocs, kedro-viz | побічні файли фреймворків та інструментів Python | `notebooks/**` закоментовано: ноутбуки залишаються в репозиторії |
| pyenv, environments | `.env`, `.env.*`, віртуальні середовища, conda, PDM, pixi | `.env.example` залишається в репозиторії як документація; `.python-version` закоментовано |
| extensions, next.js, vercel, dependencies and build cache, test results, typescript, debug | `node_modules`, кеші, результати збирання фреймворків, результати тестів, журнали налагодження | lock-файли залишаються в репозиторії |
| latex | допоміжні файли LaTeX, BibTeX, Beamer, minted і glossaries | сам PDF не ігнорується |
| temp, link checker cache, other, archives | тимчасові файли, резервні копії, журнали, залишки патчів, `tmp/`, архіви, журнали `screen`, кеш lychee | |
| vendored dependencies (go, php, ruby) | `vendor/` | видаліть рядок, якщо проєкт комітить свої залежності |
| private documents, generated documentation | `/references/`, `/docs/api/` | |
| airflow, data / ml tooling | локальна конфігурація Airflow, експерименти, ваги моделей, W&B, Lightning, CatBoost, кеш DVC, Spark, dbt, Databricks | зберігайте великі артефакти в DVC, Git LFS або об’єктному сховищі; рядки Hydra закоментовані |
| java | класи, архіви, побічні файли Gradle і Maven | |
| julia | `Manifest.toml` | `Project.toml` залишається в репозиторії |
| r | файли сесії R (`.Rhistory`, `.RData`, `.Rproj.user/`), `.Renviron`, `.httr-oauth` | у двох останніх можуть бути токени й паролі |
| secrets and credentials | ключі, сертифікати, `.netrc`, `.pypirc`, хмарні облікові дані, клієнтські файли й токени Google OAuth, облікові дані кластерів Kubernetes, секрети Streamlit, `.envrc` | `*.key` також відповідає файлам Keynote |
| terraform / IaC | конфігурація CLI, стан, плани, файли змінних, результати CDK, SAM і Serverless | `.terraform.lock.hcl` залишається в репозиторії |
| docker / local services | перевизначення compose, томи локальних баз даних, дампи Redis | |
| ai assistants | локальний стан Claude Code і Aider, робочі дерева й пам’ять агентів Claude Code | спільні `CLAUDE.md` і `.claude/settings.json` залишаються в репозиторії |
| lockfiles | нічого | нагадування, що lock-файли комітять |
| .gitkeep | `!.gitkeep` | має залишатися останнім правилом |

Блок містить правила того інструмента, з якого він походить, але деякі з них діють у будь-якому проєкті:
`*.db` у *databases* ігнорує ще й файл `Thumbs.db` з Windows, `*.gz` у *latex* і `*.tgz` у *temp* — будь-які
архіви цього формату. Якщо файл ігнорується несподівано, `git check-ignore -v <path>` покаже рядок, який за це
відповідає: цю команду і ще дві наведено в заголовку шаблону.

### 📁 Теки даних, журналів і облікових даних

Блок *directories* зберігає структуру проєкту без важкого чи конфіденційного вмісту:

```text
data/
├── .gitkeep            версіонується
├── raw/
│   ├── .gitkeep        версіонується
│   └── sales.csv       ігнорується
└── processed/
    └── features.parquet  ігнорується
```

`data/**` ігнорує все всередині `data/`, `!data/**/` знову включає підкаталоги, щоб Git міг заглянути в них,
а завершальний `!.gitkeep` знову включає файли-заповнювачі.

### 🔐 Секрети

Шаблон ігнорує поширені файли із секретами, але `.gitignore` — це страхувальна сітка, а не засіб захисту:

- зберігайте справжні значення в `.env` (ігнорується), а змінні описуйте в `.env.example` (версіонується);
- увімкніть на GitHub сканування секретів і захист під час push (push protection);
- якщо секрет уже потрапив на сервер через push, спершу відкличте його, а потім очистіть історію.

## 🧬 Як працює .gitattributes

Файл `.gitattributes` призначає шляхам **атрибути**. Кожен рядок — це патерн, за яким ідуть атрибути:

```gitattributes
*.sh      text eol=lf
*.png     binary
*.lock    -diff
docs/**   linguist-documentation
```

| Форма | Стан |
| --- | --- |
| `text` | встановлено |
| `-text` | скинуто |
| `text=auto`, `eol=lf` | задано значення |
| `!text` | не задано, ніби жоден попередній рядок його не встановлював |

Патерни підпорядковуються правилам `.gitignore` з двома відмінностями: заперечні патерни (`!pattern`)
заборонені, а патерн, що відповідає каталогу, не діє на файли всередині нього (використовуйте `dir/**`). Якщо
файлу відповідають кілька рядків, для кожного атрибута перемагає **пізніший** рядок.

### 🔚 Закінчення рядків

Windows завершує рядки символами CRLF, macOS і Linux — символом LF. Змішані закінчення дають diff на весь файл
і ламають скрипти оболонки. `core.autocrlf` — особисте налаштування кожного користувача, а `.gitattributes`
комітять у репозиторій, тож він діє для всіх.

| Атрибут | Дія |
| --- | --- |
| `text=auto` | Git сам визначає текстові файли та зберігає їх у репозиторії з LF |
| `text` | завжди вважати текстом, навіть якщо вміст виглядає незвично |
| `eol=lf` | записувати в робоче дерево з LF у будь-якій операційній системі |
| `eol=crlf` | записувати в робоче дерево з CRLF, наприклад для `.bat`, `.cmd`, `.ps1` |
| `-text` | ніколи не перетворювати закінчення рядків |
| `binary` | скорочення для `-text -diff -merge` |

Шаблон починається з `* text=auto eol=lf`: LF у репозиторії **і** в кожному робочому дереві. Щоб у робочому
дереві були системні закінчення рядків (CRLF у Windows), напишіть натомість `* text=auto`.

### 🧱 Бінарні файли

`binary` забороняє Git перетворювати, порівнювати та зливати файл: `git diff` лише повідомляє, що він змінився,
а злиття залишає вашу версію і повідомляє про конфлікт. Позначайте так кожен нетекстовий формат, як це робить
шаблон для зображень, документів, архівів, шрифтів, медіафайлів, файлів даних і моделей, баз даних і
скомпільованих файлів.

### 🔍 Драйвери diff

`diff=<language>` додає до заголовків фрагментів у `git diff` назву функції або класу, в якому вони
розташовані:

```text
@@ -12,7 +12,7 @@ def parse_config(path):
```

Git має вбудовані драйвери для `bash`, `bibtex`, `cpp`, `csharp`, `css`, `elixir`, `golang`, `html`, `ini`,
`java`, `kotlin`, `markdown`, `perl`, `php`, `python`, `r`, `ruby`, `rust`, `swift`, `tex` і ще кількох мов.
Для `ini` потрібен Git 2.50, для `r` — Git 2.51; старіший Git покаже звичайний diff. `-diff` вимикає diff, що
підходить для мініфікованих файлів і source maps.

### 🔀 Стратегії злиття

`merge=union` зберігає рядки обох сторін замість того, щоб зупинитися з конфліктом. Це підходить для файлів,
до яких лише дописують, наприклад `CHANGELOG.md`, але після злиття перевірте порядок записів.

### 📊 GitHub Linguist

GitHub читає `.gitattributes`, щоб обчислити смугу мов і показувати pull request:

| Атрибут | Дія на GitHub |
| --- | --- |
| `linguist-generated` | diff згорнуто в pull request, не враховується в смузі мов |
| `linguist-vendored` | сторонній код, не враховується |
| `linguist-documentation` | документація, не враховується |
| `linguist-detectable=false` | ніколи не враховується |
| `linguist-language=<name>` | примусово задати мову файлу |

Linguist і так вважає документацією `docs/` і файли `README`, `CHANGELOG`, `CONTRIBUTING` і `LICENSE`, а
документація ніколи не враховується, навіть якщо її позначено `linguist-detectable`. У репозиторії, продуктом
якого є Markdown, як-от ця шпаргалка, рядок `/README*.md linguist-documentation=false` повертає до смуги файли
README з кореня; скісна риска на початку залишає `docs/README.md` поза нею.

### 📤 Архіви вихідного коду

`export-ignore` виключає шлях із `git archive` і з архівів вихідного коду, які GitHub пропонує завантажити та
додає до релізів: добре підходить для `.github/`, тестів і конфігурації для розробки.

### 🐘 Git LFS

Великі бінарні файли назавжди роздувають історію. [Git LFS](https://git-lfs.com) зберігає їх поза
репозиторієм, а в Git залишає невеликі вказівники:

```bash
git lfs install                                  # один раз на кожному комп’ютері
git lfs track "*.psd"                            # записує правило в .gitattributes
git add .gitattributes <file>.psd                # закомітити правило разом із файлом
git lfs migrate import --include="*.psd"         # перенести файли, що вже є в історії (переписує її)
```

## 📦 Типовий шаблон .gitattributes

[`templates/default.gitattributes`](../../templates/default.gitattributes) містить:

| Блок | Що робить |
| --- | --- |
| line endings | `* text=auto eol=lf`: LF у репозиторії та в робочому дереві, скрізь |
| windows scripts | `.bat`, `.cmd` і `.ps1` записуються в робоче дерево з CRLF |
| shell and build files | LF примусово, навіть якщо типове значення зміниться; `diff=bash` для скриптів оболонки |
| source code | `text` плюс драйвер diff мови; `.ts` навмисно пропущено (транспортні потоки MPEG) |
| documents | Markdown, reStructuredText, звичайний текст, LaTeX і BibTeX |
| data and configuration | JSON, YAML, TOML, INI, XML, CSV, SQL нормалізуються до LF |
| lock files and generated files | `linguist-generated`: згорнуто в pull request |
| minified files and source maps | `-diff`: один величезний рядок порівнювати немає сенсу |
| binary files | зображення, документи, архіви, шрифти, аудіо та відео, дані та моделі, бази даних, скомпільовані файли |
| github language bar | сторонній код, документацію і допоміжні скрипти виключено зі статистики; закоментовані рядки враховують Markdown і файли README |
| optional | Git LFS, nbstripout, nbdime, злиття union, проєкти VBA, файли в UTF-16, `export-ignore`, `export-subst`: закоментовані, потребують додаткового налаштування або змінюють поведінку Git |

## 🔄 Впровадження шаблонів у наявному репозиторії

Робіть це в окремій гілці та pull request, щоб коміт нормалізації не містив нічого зайвого:

```bash
git switch -c chore/git-attributes               # гілка лише для цієї зміни
cp <path-to>/default.gitattributes .gitattributes  # додати правила
git add --renormalize .                          # заново додати відстежувані файли до індексу за новими правилами
git status                                       # файли, у яких змінюються закінчення рядків
git commit -m "chore: normalize line endings"    # один коміт: легко перевірити й пропустити в blame
git ls-files --eol                               # перевірка: i/lf для тексту, -text для бінарних файлів
```

Додайте хеш цього коміту в `.git-blame-ignore-revs`, щоб `git blame` і GitHub його пропускали.

> [!WARNING]
> Якщо після pull клон колеги все ще показує зміни закінчень рядків, колега може перебудувати своє робоче
> дерево з репозиторію: спершу закомітити або сховати в stash усю роботу, а потім виконати
> `git rm -r --cached . && git reset --hard`.

## ✅ Контрольний список

- `.gitignore` охоплює результати збирання, залежності та секрети вашого стеку, і нічого більше.
- Файли ОС і редакторів записані у вашому глобальному файлі ігнорування, а не в кожному проєкті.
- `.env` ігнорується, а `.env.example` версіонується.
- `.gitattributes` починається з `* text=auto eol=lf`, і репозиторій один раз перенормалізовано.
- Бінарні формати позначені як `binary` або відстежуються через Git LFS.
- Lock-файли версіонуються й позначені як `linguist-generated`.
- Несподіванки пояснюють `git check-ignore -v <path>` і `git check-attr -a -- <path>`.

<!-- end:content -->
