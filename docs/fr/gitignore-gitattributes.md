[English](../en/gitignore-gitattributes.md) · **Français** · [Русский](../ru/gitignore-gitattributes.md) · [Українська](../uk/gitignore-gitattributes.md)

# 🙈 .gitignore & .gitattributes : le guide complet

[← Retour à l'aide-mémoire](../../README.fr.md)

<!-- start:content -->

## 🚀 Démarrage rapide

Le dépôt fournit deux modèles commentés : [`default.gitignore`](../../templates/default.gitignore) et
[`default.gitattributes`](../../templates/default.gitattributes). Pour les utiliser dans un projet :

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
git add .gitignore .gitattributes                # indexer les deux fichiers
git add --renormalize .                          # appliquer les règles de fin de ligne aux fichiers suivis
git commit -m "chore: add .gitignore and .gitattributes"
```

Supprimez ensuite les blocs des langages et des outils que vous n'utilisez pas : un fichier plus court est plus
facile à relire.

## 🙈 Fonctionnement de .gitignore

Un fichier `.gitignore` liste des motifs de fichiers **non suivis** que Git ne doit pas proposer d'ajouter. Il
ne change rien pour les fichiers déjà suivis.

### 📍 D'où viennent les règles d'exclusion

De la priorité la plus haute à la plus basse :

| Source | Partagée | Contenu typique |
| --- | --- | --- |
| `.gitignore` dans le répertoire du fichier, puis dans chaque parent jusqu'à la racine | ✅ commitée | sorties de build, dépendances, secrets du projet |
| `.git/info/exclude` | ❌ ce clone uniquement | fichiers de travail personnels dans un dépôt |
| `core.excludesFile`, par défaut `~/.config/git/ignore` | ❌ tous vos dépôts | fichiers de l'OS et de l'éditeur |

Dans un même fichier, c'est le **dernier** motif correspondant qui l'emporte. Un `.gitignore` placé dans un
sous-répertoire ne s'applique qu'à ce répertoire et à ses descendants.

### 📐 Syntaxe des motifs

| Motif | Règle | Correspond à |
| --- | --- | --- |
| `# text` | un commentaire | — |
| `\#name`, `\!name` | échapper un `#` ou un `!` en début de motif | `#name`, `!name` |
| `name` | sans barre oblique : correspond à toute profondeur | `name`, `a/b/name` |
| `name/` | barre oblique finale : répertoires uniquement | le répertoire `name`, pas un fichier `name` |
| `/name` | barre oblique initiale : relatif au `.gitignore` | `name` à côté du `.gitignore` uniquement |
| `a/name` | barre oblique au milieu : relatif au `.gitignore` | `a/name` uniquement |
| `*` | n'importe quels caractères sauf `/` | `*.log` |
| `?` | un caractère sauf `/` | `file?.txt` |
| `[a-z]`, `[!a-z]` | un caractère dans un ensemble, ou hors de celui-ci | `v[0-9].txt` |
| `**/name` | dans n'importe quel répertoire | `name`, `a/b/name` |
| `name/**` | tout ce qui se trouve à l'intérieur | `name/a`, `name/a/b` |
| `a/**/b` | zéro, un ou plusieurs répertoires entre les deux | `a/b`, `a/x/y/b` |
| `!pattern` | négation : réinclure ce qu'un motif précédent a ignoré | — |

Les espaces en fin de ligne sont ignorés, sauf s'ils sont échappés par une barre oblique inverse.

### 🪤 Pièges

1. **Les fichiers suivis restent suivis.** Ajouter un motif ne retire pas un fichier du dépôt ; lancez
   `git rm --cached <file>` et commitez.
2. **Un fichier situé dans un répertoire ignoré ne peut pas être réinclus.** Avec `logs/` et `!logs/keep.txt`,
   `keep.txt` reste ignoré, car Git ne regarde jamais à l'intérieur de `logs/`. Ignorez plutôt le contenu :
   `logs/*` puis `!logs/keep.txt`.
3. **La sensibilité à la casse dépend de `core.ignoreCase`**, qui vaut `true` sur les systèmes de fichiers par
   défaut de macOS et de Windows, et `false` sous Linux.
4. **Git ne suit pas les répertoires vides.** La convention consiste à y placer un fichier `.gitkeep` vide ; ce
   nom n'a aucune signification pour Git lui-même.
5. **`.gitignore` ne protège pas les secrets déjà commités.** Renouvelez-les, puis nettoyez l'historique (voir
   *Réécrire l'historique* dans l'aide-mémoire).

### 🔍 Débogage

```bash
git check-ignore -v <path>                       # la règle, le fichier et la ligne qui ignorent un chemin
git check-ignore -v --no-index <path>            # ... même si le chemin est suivi
git status --ignored                             # lister les fichiers ignorés avec le statut
git ls-files --others --ignored --exclude-standard  # tous les fichiers ignorés
git rm -r --cached . && git add .                # réappliquer les règles aux fichiers suivis, vérifier avant de commiter
```

## 📦 Le modèle .gitignore par défaut

[`templates/default.gitignore`](../../templates/default.gitignore) est organisé en blocs, chacun doté d'un
en-tête `# ---- name ----`. Le tableau regroupe les blocs apparentés sous leur nom dans le fichier :

| Blocs | Ignore | Remarques |
| --- | --- | --- |
| local configuration | `conf/**/local/**`, `conf/**/*credentials*` | paramètres et identifiants locaux, façon Kedro ; `.gitkeep` est conservé |
| directories | le contenu de `data/`, de chaque `logs/` et de `creds/` | l'arborescence et les fichiers `.gitkeep` restent versionnés |
| github | rien | `.github/` est commenté : les workflows doivent être commités |
| IDE settings, vim, emacs, pycharm, vscode | fichiers de JetBrains, VS Code, Eclipse, Sublime Text, Vim et Emacs | supprimez une ligne si votre équipe partage ces réglages |
| macOS, windows, linux | métadonnées des systèmes d'exploitation, paquets d'installation Windows | `Icon[^[:alnum:]]` correspond au fichier `Icon\r` de macOS |
| databases | bases SQLite avec leur journal, leur journal d'écriture anticipée et leur mémoire partagée, bases DuckDB | `*.db` correspond aussi au `Thumbs.db` de Windows |
| c extensions, cmake build trees, coverage and fuzzing by-products, flex | objets, bibliothèques, arbres de build CMake, artefacts de couverture et de fuzzing, analyseurs lexicaux générés | |
| python / uv, packaging, pyinstaller, installer logs, unit test / coverage reports, mypy / pytest caches, pyre | bytecode, packaging, PyInstaller, couverture, vérificateurs de types | `lib/` est commenté volontairement |
| translations, django, flask, scrapy, sphinx, pybuilder, jupyter notebook, ipython, celery, sageMath, mkdocs, kedro-viz | sous-produits des frameworks et outils Python | `notebooks/**` est commenté : les notebooks restent versionnés |
| pyenv, environments | `.env`, `.env.*`, environnements virtuels, conda, PDM, pixi | `.env.example` reste versionné et sert de documentation ; `.python-version` est commenté |
| extensions, next.js, vercel, dependencies and build cache, test results, typescript, debug | `node_modules`, caches, sorties des frameworks, résultats de tests, logs de débogage | les fichiers de verrouillage restent versionnés |
| latex | fichiers auxiliaires de LaTeX, BibTeX, Beamer, minted et glossaries | le PDF lui-même n'est pas ignoré |
| temp, link checker cache, other, archives | fichiers temporaires, sauvegardes, logs, restes de patchs, `tmp/`, archives, logs de `screen`, cache de lychee | |
| vendored dependencies (go, php, ruby) | `vendor/` | supprimez la ligne si le projet commite ses dépendances |
| private documents, generated documentation | `/references/`, `/docs/api/` | |
| airflow, data / ml tooling | configuration locale d'Airflow, expériences, poids de modèles, W&B, Lightning, CatBoost, cache DVC, Spark, dbt, Databricks | stockez les gros artefacts dans DVC, Git LFS ou un stockage objet ; les lignes de Hydra sont commentées |
| java | classes, archives, sous-produits de Gradle et de Maven | |
| julia | `Manifest.toml` | `Project.toml` reste versionné |
| r | fichiers de session de R (`.Rhistory`, `.RData`, `.Rproj.user/`), `.Renviron`, `.httr-oauth` | les deux derniers peuvent contenir des jetons et des mots de passe |
| secrets and credentials | clés, certificats, `.netrc`, `.pypirc`, identifiants cloud, fichiers client et jetons OAuth de Google, identifiants de clusters Kubernetes, secrets Streamlit, `.envrc` | `*.key` correspond aussi aux fichiers Keynote |
| terraform / IaC | configuration de la CLI, état, plans, fichiers de variables, sorties de CDK, SAM et Serverless | `.terraform.lock.hcl` reste versionné |
| docker / local services | surcharges compose, volumes de bases de données locales, dumps de Redis | |
| ai assistants | état local de Claude Code et d'Aider, worktrees et mémoire des agents de Claude Code | les fichiers partagés `CLAUDE.md` et `.claude/settings.json` restent versionnés |
| lockfiles | rien | un rappel : les fichiers de verrouillage sont commités |
| .gitkeep | `!.gitkeep` | doit rester la dernière règle |

Un bloc garde les règles de l'outil dont il vient, mais certaines s'appliquent à tout projet : `*.db` dans
*databases* ignore aussi le `Thumbs.db` de Windows, `*.gz` dans *latex* et `*.tgz` dans *temp* toute archive
de ce format. Quand un fichier est ignoré sans raison apparente, `git check-ignore -v <path>` montre la ligne
en cause : l'en-tête du modèle donne cette commande et deux autres.

### 📁 Dossiers de données, de logs et d'identifiants

Le bloc *répertoires* conserve la structure d'un projet sans son contenu lourd ou sensible :

```text
data/
├── .gitkeep            versionné
├── raw/
│   ├── .gitkeep        versionné
│   └── sales.csv       ignoré
└── processed/
    └── features.parquet  ignoré
```

`data/**` ignore tout ce qui se trouve sous `data/`, `!data/**/` réinclut les sous-répertoires pour que Git
puisse regarder à l'intérieur, et le `!.gitkeep` final réinclut les fichiers témoins.

### 🔐 Secrets

Le modèle ignore les fichiers de secrets habituels, mais un `.gitignore` est un filet de sécurité, pas un
contrôle de sécurité :

- gardez les vraies valeurs dans `.env` (ignoré) et documentez les variables dans `.env.example` (versionné) ;
- activez l'analyse des secrets et la protection des push sur GitHub ;
- si un secret a été poussé, révoquez-le d'abord, puis nettoyez l'historique.

## 🧬 Fonctionnement de .gitattributes

Un fichier `.gitattributes` attribue des **attributs** à des chemins. Chaque ligne est un motif suivi
d'attributs :

```gitattributes
*.sh      text eol=lf
*.png     binary
*.lock    -diff
docs/**   linguist-documentation
```

| Forme | État |
| --- | --- |
| `text` | activé |
| `-text` | désactivé |
| `text=auto`, `eol=lf` | défini à une valeur |
| `!text` | non spécifié, comme si aucune ligne précédente ne l'avait défini |

Les motifs suivent les règles de `.gitignore`, à deux différences près : les motifs négatifs (`!pattern`) ne
sont pas autorisés, et un motif qui correspond à un répertoire ne s'applique pas aux fichiers qu'il contient
(utilisez `dir/**`). Quand plusieurs lignes correspondent à un fichier, la **dernière** l'emporte pour chaque
attribut.

### 🔚 Fins de ligne

Windows termine les lignes par CRLF, macOS et Linux par LF. Des fins de ligne mélangées produisent des diffs
portant sur des fichiers entiers et cassent les scripts shell. `core.autocrlf` est un réglage propre à chaque
utilisateur ; `.gitattributes` est commité et s'applique donc à tout le monde.

| Attribut | Effet |
| --- | --- |
| `text=auto` | Git détecte les fichiers texte et les stocke avec LF dans le dépôt |
| `text` | toujours traiter comme du texte, même si le contenu semble inhabituel |
| `eol=lf` | extraire avec LF sur tous les systèmes d'exploitation |
| `eol=crlf` | extraire avec CRLF, p. ex. pour `.bat`, `.cmd`, `.ps1` |
| `-text` | ne jamais convertir les fins de ligne |
| `binary` | raccourci pour `-text -diff -merge` |

Le modèle commence par `* text=auto eol=lf` : LF dans le dépôt **et** dans chaque arbre de travail. Pour
extraire les fichiers avec les fins de ligne natives (CRLF sous Windows), écrivez plutôt `* text=auto`.

### 🧱 Fichiers binaires

`binary` empêche Git de convertir, de comparer et de fusionner un fichier : `git diff` indique seulement qu'il a
changé, et une fusion garde votre version et signale un conflit. Marquez tous les formats qui ne sont pas du
texte, comme le fait le modèle pour les images, documents, archives, polices, médias, fichiers de données et de
modèles, bases de données et fichiers compilés.

### 🔍 Pilotes de diff

Avec `diff=<language>`, les en-têtes de blocs de `git diff` nomment la fonction ou la classe englobante :

```text
@@ -12,7 +12,7 @@ def parse_config(path):
```

Git intègre des pilotes pour `bash`, `bibtex`, `cpp`, `csharp`, `css`, `elixir`, `golang`, `html`, `ini`,
`java`, `kotlin`, `markdown`, `perl`, `php`, `python`, `r`, `ruby`, `rust`, `swift`, `tex` et quelques autres.
`ini` demande Git 2.50 et `r` Git 2.51 ; un Git plus ancien affiche le diff habituel. `-diff` désactive les
diffs, ce qui convient aux fichiers minifiés et aux source maps.

### 🔀 Stratégies de fusion

`merge=union` conserve les lignes des deux côtés au lieu de s'arrêter sur un conflit. Cela convient aux fichiers
auxquels on ne fait qu'ajouter des lignes, comme un `CHANGELOG.md`, mais vérifiez l'ordre des entrées après la
fusion.

### 📊 GitHub Linguist

GitHub lit `.gitattributes` pour calculer la barre des langages et pour afficher les pull requests :

| Attribut | Effet sur GitHub |
| --- | --- |
| `linguist-generated` | diff replié dans les pull requests, non compté dans la barre des langages |
| `linguist-vendored` | code tiers, non compté |
| `linguist-documentation` | documentation, non comptée |
| `linguist-detectable=false` | jamais compté |
| `linguist-language=<name>` | forcer le langage d'un fichier |

Linguist traite déjà `docs/` et les fichiers `README`, `CHANGELOG`, `CONTRIBUTING` et `LICENSE` comme de la
documentation, et la documentation n'est jamais comptée, même marquée `linguist-detectable`. Dans un dépôt dont
le produit est du Markdown, comme cet aide-mémoire, `/README*.md linguist-documentation=false` remet dans la
barre les README de la racine ; la barre oblique initiale laisse de côté un `docs/README.md`.

### 📤 Archives des sources

`export-ignore` exclut un chemin de `git archive` et des archives des sources que GitHub propose au
téléchargement et joint aux releases : idéal pour `.github/`, les tests et la configuration de développement.

### 🐘 Git LFS

Les gros fichiers binaires alourdissent l'historique pour toujours. [Git LFS](https://git-lfs.com) les stocke
hors du dépôt et ne garde dans Git que de petits pointeurs :

```bash
git lfs install                                  # une fois par machine
git lfs track "*.psd"                            # écrit la règle dans .gitattributes
git add .gitattributes <file>.psd                # commiter la règle avec le fichier
git lfs migrate import --include="*.psd"         # déplacer les fichiers déjà dans l'historique (le réécrit)
```

## 📦 Le modèle .gitattributes par défaut

[`templates/default.gitattributes`](../../templates/default.gitattributes) contient :

| Bloc | Rôle |
| --- | --- |
| fins de ligne | `* text=auto eol=lf` : LF dans le dépôt et à l'extraction, partout |
| scripts windows | `.bat`, `.cmd` et `.ps1` extraits avec CRLF |
| fichiers shell et de build | LF forcé même si la valeur par défaut change ; `diff=bash` pour les scripts shell |
| code source | `text` plus le pilote de diff du langage ; `.ts` est volontairement exclu (flux de transport MPEG) |
| documents | Markdown, reStructuredText, texte brut, LaTeX et BibTeX |
| données et configuration | JSON, YAML, TOML, INI, XML, CSV, SQL normalisés en LF |
| fichiers de verrouillage et fichiers générés | `linguist-generated` : repliés dans les pull requests |
| fichiers minifiés et source maps | `-diff` : comparer une seule ligne énorme n'a aucun intérêt |
| fichiers binaires | images, documents, archives, polices, audio et vidéo, données et modèles, bases de données, fichiers compilés |
| barre des langages github | code tiers, documentation et scripts utilitaires exclus des statistiques ; des lignes commentées comptent le Markdown et les README |
| optionnel | Git LFS, nbstripout, nbdime, fusion union, projets VBA, fichiers conservés en UTF-16, `export-ignore`, `export-subst` : commentés, car ils demandent une configuration supplémentaire ou changent le comportement de Git |

## 🔄 Adopter les modèles dans un dépôt existant

Faites-le dans une branche et une pull request dédiées, pour que le commit de normalisation ne contienne rien
d'autre :

```bash
git switch -c chore/git-attributes               # une branche pour ce seul changement
cp <path-to>/default.gitattributes .gitattributes  # ajouter les règles
git add --renormalize .                          # réindexer les fichiers suivis avec les nouvelles règles
git status                                       # les fichiers dont les fins de ligne changent
git commit -m "chore: normalize line endings"    # un seul commit, facile à relire et à ignorer dans blame
git ls-files --eol                               # vérifier : i/lf pour le texte, -text pour les fichiers binaires
```

Ajoutez le hash de ce commit à `.git-blame-ignore-revs` pour que `git blame` et GitHub l'ignorent.

> [!WARNING]
> Si le clone d'un collègue affiche encore des changements de fin de ligne après un pull, il peut reconstruire
> son arbre de travail à partir du dépôt : commiter ou remiser d'abord tout travail en cours, puis lancer
> `git rm -r --cached . && git reset --hard`.

## ✅ Liste de vérification

- `.gitignore` couvre les sorties de build, les dépendances et les secrets de votre stack, et rien de plus.
- Les fichiers de l'OS et de l'éditeur sont dans votre fichier d'exclusion global, pas dans chaque projet.
- `.env` est ignoré et `.env.example` est versionné.
- `.gitattributes` commence par `* text=auto eol=lf` et le dépôt a été renormalisé une fois.
- Les formats binaires sont marqués `binary` ou suivis avec Git LFS.
- Les fichiers de verrouillage sont versionnés et marqués `linguist-generated`.
- Les surprises s'expliquent avec `git check-ignore -v <path>` et `git check-attr -a -- <path>`.

<!-- end:content -->
