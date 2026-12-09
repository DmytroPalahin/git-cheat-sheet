<div align="center">

[English](README.md) · **Français** · [Русский](README.ru.md) · [Українська](README.uk.md)

# 📋 Aide-mémoire Git

**Une référence Git moderne, éprouvée sur le terrain — du premier commit à la chirurgie de l'historique.**

[![CI](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DmytroPalahin/git-cheat-sheet/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/DmytroPalahin/git-cheat-sheet?sort=semver&display_name=tag&color=F05032)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-FE5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org)
[![Keep a Changelog](https://img.shields.io/badge/changelog-Keep%20a%20Changelog-E05735)](CHANGELOG.md)

[![Git 2.56](https://img.shields.io/badge/verified%20with-Git%202.56-F05032?logo=git&logoColor=white)](https://git-scm.com/docs)
[![Languages](https://img.shields.io/badge/languages-EN%20·%20FR%20·%20RU%20·%20UK-0A66C2)](#-aide-mémoire-git)
[![PDF](https://img.shields.io/badge/PDF-download-B30B00?logo=adobeacrobatreader&logoColor=white)](https://github.com/DmytroPalahin/git-cheat-sheet/releases/latest)
[![Website](https://img.shields.io/badge/website-GitHub%20Pages-222?logo=github&logoColor=white)](https://dmytropalahin.github.io/git-cheat-sheet/)

<p>
  <a href="https://dmytropalahin.github.io/git-cheat-sheet/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot/website-dark.png">
      <img src="docs/screenshot/website-light.png" alt="Le site de l'aide-mémoire dans une fenêtre large et dans une fenêtre étroite : le sommaire, un chapitre et ses commandes, chacune avec sa description">
    </picture>
  </a>
</p>

📥 **Télécharger un PDF, ou lire sur le site :**

| Langue | 📄 PDF | 🌐 Site web |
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

## 📖 Sommaire

1. [Concepts fondamentaux](#-concepts-fondamentaux)
2. [Mise en place & configuration](#-mise-en-place--configuration)
3. [Créer ou cloner un dépôt](#-créer-ou-cloner-un-dépôt)
4. [Indexer & commiter](#-indexer--commiter)
5. [Comparer les modifications](#-comparer-les-modifications)
6. [Parcourir l'historique](#-parcourir-lhistorique)
7. [Désigner des commits](#-désigner-des-commits)
8. [Branches](#-branches)
9. [Fusion, rebase & cherry-pick](#-fusion-rebase--cherry-pick)
10. [Dépôts distants & synchronisation](#-dépôts-distants--synchronisation)
11. [Annuler & récupérer](#-annuler--récupérer)
12. [Stash](#-stash)
13. [Tags & versions](#-tags--versions)
14. [Réécrire l'historique](#-réécrire-lhistorique)
15. [Traquer les bugs](#-traquer-les-bugs)
16. [Outils avancés](#-outils-avancés)
17. [.gitignore & .gitattributes](#-gitignore--gitattributes)
18. [GitHub & GitHub CLI](#-github--github-cli)
19. [Workflows & bonnes pratiques](#-workflows--bonnes-pratiques)
20. [Sous le capot](#-sous-le-capot)
21. [Ressources](#-ressources)

> [!TIP]
> Les paramètres à remplacer sont notés `<branch>`, `<commit>`, `<file>` : remplacez-les, chevrons compris.
> Chaque commande a été vérifiée avec **Git 2.56** ; les fonctionnalités qui exigent un Git récent le précisent.

<!-- start:content -->

## 🧠 Concepts fondamentaux

Git est un **système de contrôle de version distribué** : chaque clone contient tout l'historique, si bien
que presque toutes les commandes fonctionnent hors ligne et sont rapides. **GitHub**, GitLab et Bitbucket
hébergent une copie partagée (un *dépôt distant*) et y ajoutent la collaboration : pull requests, revues, CI,
issues.

Une modification passe par quatre endroits :

```text
 arbre de travail ──git add──▶ index (staging) ──git commit──▶ dépôt local ──git push──▶ dépôt distant
          ◀──git restore──         ◀──git restore --staged──      ◀────────git fetch / git pull────────
```

| Terme | Signification |
| --- | --- |
| **Arbre de travail** | Les fichiers que vous modifiez sur le disque. |
| **Index** (zone de staging) | L'instantané que vous préparez pour le prochain commit. |
| **Commit** | Un instantané immuable avec auteur, date, message et parent(s), désigné par son hash. |
| **Branche** | Un pointeur mobile vers un commit ; il avance à chaque nouveau commit. |
| **HEAD** | Ce que vous avez extrait : en général une branche, parfois un commit seul (*HEAD détachée*). |
| **Dépôt distant** | Une autre copie du dépôt, généralement appelée `origin`. |
| **Branche de suivi distante** | Votre trace locale, en lecture seule, d'une branche distante, p. ex. `origin/main`. |
| **Branche amont** (upstream) | La branche distante liée à une branche locale, utilisée par `git pull` et `git push`. |
| **Fast-forward** (avance rapide) | Intégrer en avançant simplement le pointeur d'une branche, sans commit de fusion. |

## 🔧 Mise en place & configuration

### 🆘 Obtenir de l'aide

```bash
git --version                                    # version de Git installée
git help <command>                               # page de manuel complète d'une commande
git <command> -h                                 # résumé court de l'utilisation
git help -g                                      # lister les guides conceptuels
```

### 🆔 Identité

```bash
git config --global user.name "Your Name"        # nom enregistré dans vos commits
git config --global user.email "you@example.com" # e-mail enregistré dans vos commits
```

### 📁 Niveaux de configuration

| Niveau | Option | Fichier | S'applique à |
| --- | --- | --- | --- |
| Système | `--system` | `/etc/gitconfig` | tous les utilisateurs de la machine |
| Global | `--global` | `~/.gitconfig` ou `~/.config/git/config` | tous vos dépôts |
| Local | `--local` (par défaut) | `.git/config` | un seul dépôt |

Le niveau le plus spécifique l'emporte : local prime sur global, global prime sur système.

```bash
git config list --show-origin --show-scope       # chaque paramètre et le fichier dont il provient
git config get user.email                        # lire une valeur (Git ≥ 2.46)
git config set --global core.editor "code --wait"  # écrire une valeur (Git ≥ 2.46)
git config unset --global core.editor            # supprimer une valeur (Git ≥ 2.46)
git config edit --global                         # ouvrir la configuration globale dans votre éditeur
```

> [!NOTE]
> Avant Git 2.46, ces opérations s'écrivaient `git config --list`, `git config --get`,
> `git config <key> <value>` et `git config --unset`. Elles fonctionnent toujours.

### ✨ Réglages recommandés

```bash
git config --global init.defaultBranch main      # les nouveaux dépôts démarrent sur main
git config --global pull.rebase true             # git pull rebase au lieu de créer des commits de fusion
git config --global push.autoSetupRemote true    # le premier git push crée la branche amont
git config --global push.followTags true         # pousser les tags annotés avec leurs commits
git config --global fetch.prune true             # oublier les branches distantes supprimées sur le serveur
git config --global rebase.autoStash true        # remiser puis restaurer les modifications locales autour d'un rebase
git config --global rebase.updateRefs true       # déplacer les branches empilées pendant un rebase
git config --global merge.conflictStyle zdiff3   # afficher l'ancêtre commun dans les conflits
git config --global diff.algorithm histogram     # des diffs plus lisibles
git config --global rerere.enabled true          # réutiliser les résolutions de conflits enregistrées
git config --global branch.sort -committerdate   # les branches mises à jour le plus récemment en premier
git config --global tag.sort version:refname     # v1.10 est trié après v1.9
git config --global help.autocorrect prompt      # proposer la commande corrigée en cas de faute de frappe
git config --global commit.verbose true          # afficher le diff pendant la rédaction du message
```

### 🔑 Authentification

```bash
ssh-keygen -t ed25519 -C "you@example.com"       # créer une paire de clés SSH
ssh -T git@github.com                            # tester la connexion SSH à GitHub
git config --global credential.helper osxkeychain  # macOS : stocker les identifiants HTTPS dans le Trousseau
git config --global credential.helper manager    # Windows/Linux : Git Credential Manager
gh auth login                                    # GitHub CLI : se connecter et configurer Git
```

### 🔐 Signer vos commits

```bash
git config --global gpg.format ssh               # signer avec votre clé SSH au lieu de GPG
git config --global user.signingKey ~/.ssh/id_ed25519.pub  # la clé utilisée pour signer
git config --global commit.gpgSign true          # signer chaque commit
git config --global tag.gpgSign true             # signer chaque tag annoté
git log --show-signature -1                      # vérifier la signature du dernier commit
```

Ajoutez la même clé publique à GitHub comme **clé de signature** pour obtenir le badge *Verified*. La
vérification locale nécessite `gpg.ssh.allowedSignersFile`.

### ⚡ Alias

```bash
git config --global alias.st "status -sb"        # git st
git config --global alias.lg "log --graph --oneline --decorate --all"  # git lg
git config --global alias.last "log -1 HEAD --stat"  # git last
git config --global alias.unstage "restore --staged"  # git unstage <file>
git config --global alias.amend "commit --amend --no-edit"  # git amend
git config --global alias.undo "reset --soft HEAD~1"  # git undo
```

## 🏁 Créer ou cloner un dépôt

```bash
git init                                         # transformer le répertoire courant en dépôt
git init -b main <directory>                     # nouveau dépôt dont la première branche est main
git clone <url>                                  # copier un dépôt distant avec tout son historique
git clone <url> <directory>                      # ... dans un répertoire portant un autre nom
git clone --branch <branch> <url>                # extraire une branche (ou un tag) donnée après le clonage
git clone --depth 1 <url>                        # clone superficiel : uniquement le dernier instantané
git clone --filter=blob:none <url>               # clone partiel : l'historique tout de suite, le contenu à la demande
git clone --recurse-submodules <url>             # cloner avec tous les sous-modules
```

### 🚀 Publier un nouveau projet local

```bash
git init -b main                                 # créer le dépôt
git add .                                        # indexer tous les fichiers
git commit -m "feat: initial commit"             # premier commit
git remote add origin git@github.com:<user>/<repo>.git  # lier le dépôt GitHub vide
git push -u origin main                          # pousser et définir la branche amont
```

Ou bien, avec la GitHub CLI, créez le dépôt GitHub et poussez en une seule étape :
`gh repo create <name> --private --source=. --push`.

> [!TIP]
> Les URL **HTTPS** (`https://github.com/<user>/<repo>.git`) fonctionnent partout avec un jeton ou un
> gestionnaire d'identifiants. Les URL **SSH** (`git@github.com:<user>/<repo>.git`) utilisent votre clé SSH et
> ne demandent jamais de mot de passe.

## 📸 Indexer & commiter

```bash
git status                                       # fichiers modifiés, indexés et non suivis, branche courante
git status -sb                                   # format court avec la branche et l'avance/le retard
git add <file>                                   # indexer un fichier
git add .                                        # indexer toutes les modifications du répertoire courant
git add -A                                       # indexer toutes les modifications du dépôt, suppressions comprises
git add -u                                       # indexer uniquement les fichiers suivis modifiés ou supprimés
git add -p                                       # choisir interactivement les blocs à indexer
git add -N <file>                                # intention d'ajout : un nouveau fichier apparaît dans git diff
git add -f <file>                                # indexer un fichier même s'il est ignoré
git commit -m "<message>"                        # commiter l'instantané indexé
git commit                                       # rédiger le message dans votre éditeur
git commit -am "<message>"                       # indexer les fichiers suivis et commiter en une étape
git commit --amend                               # réécrire le dernier commit (message et/ou contenu)
git commit --amend --no-edit                     # ajouter les modifications indexées au dernier commit
git commit --allow-empty -m "<message>"          # commiter sans modification, p. ex. pour déclencher la CI
```

### 🚚 Supprimer et déplacer des fichiers

```bash
git rm <file>                                    # supprimer un fichier et indexer la suppression
git rm --cached <file>                           # ne plus suivre un fichier mais le garder sur le disque
git rm -r --cached <directory>                   # ... idem pour un répertoire
git mv <old-path> <new-path>                     # renommer ou déplacer un fichier et indexer le changement
```

### 📝 Rédiger de bons messages de commit

```text
feat(auth): add sign-in with SSH keys

Explain what changed and why, not how. Wrap the body at 72 characters
and keep the subject under about 50, in the imperative mood.

Closes #42
```

Les [Conventional Commits](https://www.conventionalcommits.org) donnent au sujet une forme lisible par les
machines, `<type>(<scope>): <description>`, qui alimente les changelogs et le versionnage sémantique :

| Type | À utiliser pour | Gitmoji (facultatif) |
| --- | --- | --- |
| `feat` | une nouvelle fonctionnalité | ✨ |
| `fix` | une correction de bug | 🐛 |
| `docs` | documentation uniquement | 📝 |
| `style` | mise en forme, sans changement de logique | 🎨 |
| `refactor` | code restructuré, même comportement | ♻️ |
| `perf` | plus rapide ou plus léger, même comportement | ⚡ |
| `test` | tests uniquement | ✅ |
| `build` / `ci` | système de build, pipelines, dépendances | 👷 |
| `chore` | maintenance et tâches courantes | 🔧 |
| `revert` | annulation d'un commit précédent | ⏪ |

Un `!` après le type (`feat!:`) ou un pied de message `BREAKING CHANGE:` signale un changement cassant.

## 🔍 Comparer les modifications

```bash
git diff                                         # arbre de travail vs index : ce qui n'est pas encore indexé
git diff --staged                                # index vs dernier commit : ce qui sera commité
git diff HEAD                                    # arbre de travail vs dernier commit : tout
git diff <commit> <commit>                       # entre deux commits
git diff <branch-a>..<branch-b>                  # entre les extrémités de deux branches
git diff <branch-a>...<branch-b>                 # ce que branch-b a modifié depuis qu'elle a divergé de branch-a
git diff -- <file>                               # limiter le diff à un chemin
git diff --stat                                  # résumé : fichiers et nombre de lignes modifiées
git diff --name-only                             # uniquement les noms des fichiers modifiés
git diff --word-diff                             # surligner les mots modifiés plutôt que les lignes
git diff --check                                 # signaler les erreurs d'espaces et les marqueurs de conflit
git difftool                                     # ouvrir le diff dans un outil graphique
```

## 📜 Parcourir l'historique

```bash
git log                                          # historique de la branche courante
git log --oneline                                # une ligne par commit
git log --oneline --graph --all                  # graphe de toutes les branches
git log -n 5                                     # les 5 derniers commits
git log --stat                                   # fichiers modifiés par chaque commit
git log -p -- <file>                             # historique d'un fichier, avec les diffs
git log --follow -- <file>                       # historique d'un fichier à travers les renommages
git log --author="<name>"                        # commits d'un auteur
git log --since="2 weeks ago" --until="yesterday"  # commits sur une période donnée
git log --grep="<text>"                          # commits dont le message contient le texte
git log -S "<string>"                            # commits qui ont ajouté ou supprimé la chaîne (pickaxe)
git log -G "<regex>"                             # commits dont le diff correspond à la regex
git log -L <start>,<end>:<file>                  # historique d'une plage de lignes
git log -L :<function>:<file>                    # historique d'une fonction
git log main..<branch>                           # commits de la branche absents de main
git log --first-parent main                      # la ligne principale seule : chaque fusion compte pour une étape
git log --pretty=format:"%h %an %ar %s"          # format personnalisé : hash, auteur, date, sujet
git show <commit>                                # métadonnées et diff d'un commit
git show <commit>:<file>                         # un fichier tel qu'il était dans ce commit
git shortlog -sn                                 # nombre de commits par auteur
git describe --tags                              # tag le plus proche, p. ex. v1.2.0-3-gabc1234
```

### 🔎 Qui a modifié quoi

```bash
git blame <file>                                 # dernier commit ayant touché chaque ligne
git blame -L 10,30 <file>                        # uniquement les lignes 10 à 30
git blame -w -C -C -C <file>                     # ignorer les espaces, suivre le code déplacé ou copié
git blame --ignore-revs-file .git-blame-ignore-revs <file>  # ignorer les commits de pur formatage
git last-modified                                # dernier commit de chaque fichier (expérimental)
```

> [!TIP]
> GitHub lit aussi `.git-blame-ignore-revs` à la racine du dépôt : les commits de reformatage massif ne
> masquent plus les vrais auteurs dans la vue blame du site.

## 🎯 Désigner des commits

| Syntaxe | Signification |
| --- | --- |
| `HEAD` | le commit que vous avez extrait |
| `HEAD~1`, `HEAD~3` | le parent, l'arrière-grand-parent (premiers parents) |
| `HEAD^2` | le second parent d'un commit de fusion |
| `<branch>@{upstream}`, `@{u}` | la branche amont d'une branche, de la branche courante |
| `@{-1}` | la branche sur laquelle vous étiez auparavant |
| `HEAD@{2}` | la position de HEAD il y a deux déplacements (d'après le reflog) |
| `main@{yesterday}` | la position de main hier dans ce clone |
| `A..B` | les commits accessibles depuis B mais pas depuis A |
| `A...B` | les commits d'un côté ou de l'autre, mais pas des deux |
| `<tag>^{}` | le commit vers lequel pointe un tag annoté |
| `:/<text>` | le commit le plus récent dont le message correspond au texte |
| `<commit>:<path>` | un fichier ou un répertoire tel qu'il est stocké dans un commit |

## 🌿 Branches

```bash
git branch                                       # lister les branches locales
git branch -a                                    # branches locales et branches de suivi distantes
git branch -vv                                   # dernier commit, branche amont et avance/retard de chaque branche
git branch --show-current                        # nom de la branche courante
git branch <branch>                              # créer une branche (sans basculer dessus)
git switch <branch>                              # basculer sur une branche
git switch -c <branch>                           # créer une branche et basculer dessus
git switch -c <branch> origin/<branch>           # branche locale à partir d'une branche distante
git switch -                                     # revenir à la branche précédente
git switch --detach <commit>                     # examiner un commit (HEAD détachée)
git branch -m <new-name>                         # renommer la branche courante
git branch -m <old-name> <new-name>              # renommer une autre branche
git branch -d <branch>                           # supprimer une branche fusionnée
git branch -D <branch>                           # forcer la suppression d'une branche, commits non fusionnés compris
git branch --merged main                         # branches déjà fusionnées dans main
git branch --no-merged main                      # branches dont le travail n'est pas encore dans main
git branch -u origin/<branch>                    # définir la branche amont de la branche courante
git branch --delete-merged 'origin/*' --dry-run  # branches locales dont le travail est déjà sur leur amont (Git ≥ 2.56)
```

> [!NOTE]
> `git switch <branch>` crée aussi une branche locale lorsqu'un seul dépôt distant possède une branche de ce
> nom.

### 🧭 De `checkout` à `switch` et `restore`

`git checkout` remplit deux rôles sans rapport entre eux ; Git 2.23 l'a donc scindé en deux commandes plus
claires :

| Classique | Moderne |
| --- | --- |
| `git checkout <branch>` | `git switch <branch>` |
| `git checkout -b <branch>` | `git switch -c <branch>` |
| `git checkout <commit>` | `git switch --detach <commit>` |
| `git checkout -- <file>` | `git restore <file>` |
| `git checkout <commit> -- <file>` | `git restore --source=<commit> <file>` |
| `git reset HEAD <file>` | `git restore --staged <file>` |

### 🔄 Renommer une branche en local et sur le dépôt distant

```bash
git branch -m <old-name> <new-name>              # renommer en local
git push -u origin <new-name>                    # publier le nouveau nom et le suivre
git push origin --delete <old-name>              # supprimer l'ancien nom sur le dépôt distant
```

> [!TIP]
> Sur GitHub, renommer la branche dans *Settings → Branches* met aussi à jour la cible des pull requests
> ouvertes et redirige l'ancien nom.

## 🔀 Fusion, rebase & cherry-pick

```bash
git merge <branch>                               # fusionner une branche dans la branche courante
git merge --ff-only <branch>                     # fusionner seulement s'il s'agit d'un fast-forward
git merge --no-ff <branch>                       # toujours créer un commit de fusion
git merge --squash <branch>                      # indexer les modifications de la branche pour un seul nouveau commit
git merge --abort                                # abandonner une fusion en conflit
git rebase main                                  # rejouer la branche courante par-dessus main
git rebase -i HEAD~5                             # modifier, réordonner, regrouper les 5 derniers commits
git rebase -i --autosquash main                  # appliquer automatiquement les commits fixup! et squash!
git rebase --onto <new-base> <old-base> <branch>  # déplacer une série de commits sur une nouvelle base
git rebase --continue                            # reprendre après avoir résolu un conflit
git rebase --skip                                # laisser tomber le commit en conflit
git rebase --abort                               # annuler et revenir à l'état initial
git cherry-pick <commit>                         # copier un commit sur la branche courante
git cherry-pick -x <commit>                      # ... et noter le hash d'origine dans le message
git cherry-pick <first>^..<last>                 # copier une plage de commits, bornes comprises
git cherry-pick --no-commit <commit>             # appliquer les modifications sans commiter
```

### 💥 Résoudre les conflits

```text
<<<<<<< HEAD
votre version (ours)
||||||| base
l'ancêtre commun (affiché avec merge.conflictStyle zdiff3)
=======
la version entrante (theirs)
>>>>>>> feature
```

```bash
git status                                       # lister les fichiers en conflit (both modified)
git diff                                         # afficher les blocs en conflit
git mergetool                                    # résoudre dans l'outil graphique configuré
git restore --ours <file>                        # garder notre version d'un fichier
git restore --theirs <file>                      # garder leur version d'un fichier
git add <file>                                   # marquer un fichier comme résolu
git add --resolved .                             # indexer les fichiers résolus, refuser les marqueurs restants (Git ≥ 2.56)
git merge --continue                             # terminer la fusion (ou : git rebase --continue)
```

> [!IMPORTANT]
> Pendant un **rebase**, les côtés sont inversés : *ours* est la branche **sur laquelle** vous rebasez, *theirs*
> est **votre** commit en train d'être rejoué.

### 🆚 Fusion ou rebase ?

| | Fusion | Rebase |
| --- | --- | --- |
| Historique | fidèle et ramifié, avec des commits de fusion | linéaire et facile à lire |
| Commits existants | inchangés | réécrits (nouveaux hashes) |
| Conflits | résolus une seule fois | parfois à résoudre commit par commit |
| Sûr sur les branches partagées | ✅ oui | ❌ seulement pour des commits que personne d'autre n'a |

> [!CAUTION]
> **Règle d'or :** ne rebasez jamais des commits que d'autres ont déjà récupérés. Rebasez votre propre branche,
> puis fusionnez-la.

## 📡 Dépôts distants & synchronisation

```bash
git remote -v                                    # lister les dépôts distants avec leurs URL
git remote add <name> <url>                      # ajouter un dépôt distant
git remote rename <old> <new>                    # renommer un dépôt distant
git remote remove <name>                         # supprimer un dépôt distant
git remote set-url origin <url>                  # changer une URL, p. ex. après avoir renommé le dépôt
git remote show origin                           # branches, suivi et références obsolètes d'un dépôt distant
git fetch                                        # télécharger les nouveaux commits et branches, sans rien changer en local
git fetch --all --prune                          # tous les dépôts distants, en oubliant les branches supprimées
git pull                                         # récupérer, puis intégrer dans la branche courante
git pull --rebase                                # récupérer, puis rebaser les commits locaux par-dessus
git pull --ff-only                               # refuser tout ce qui n'est pas un fast-forward
git push                                         # envoyer la branche courante vers sa branche amont
git push -u origin <branch>                      # premier push : créer la branche distante et la suivre
git push origin HEAD                             # pousser la branche courante sous le même nom
git push --force-with-lease                      # forcer le push seulement si personne n'a poussé entre-temps
git push --force-with-lease --force-if-includes  # ... sûr aussi avec des fetch en arrière-plan
git push origin --delete <branch>                # supprimer une branche distante
git push --dry-run                               # afficher ce qui serait poussé
git ls-remote origin                             # lister les références du dépôt distant
```

> [!WARNING]
> Préférez `--force-with-lease` à `--force` : un simple `--force` écrase sans prévenir les commits que vos
> collègues ont poussés entre-temps.

### 🔁 Garder un fork à jour

```bash
git remote add upstream <original-repo-url>      # une seule fois : lier le dépôt d'origine
git fetch upstream                               # télécharger ses modifications
git switch main                                  # aller sur votre branche main
git merge --ff-only upstream/main                # rattraper le retard sans commit de fusion
git push origin main                             # mettre à jour votre fork sur GitHub
```

La GitHub CLI fait la même chose en une seule commande : `gh repo sync <user>/<fork>`.

## ⏪ Annuler & récupérer

| Je veux… | Commande |
| --- | --- |
| Annuler les modifications non indexées d'un fichier | `git restore <file>` |
| Annuler toutes les modifications non indexées | `git restore .` |
| Désindexer un fichier en gardant ses modifications | `git restore --staged <file>` |
| Récupérer un fichier depuis un autre commit | `git restore --source=<commit> <file>` |
| Changer le message du dernier commit | `git commit --amend -m "<message>"` |
| Ajouter un fichier oublié au dernier commit | `git add <file>` puis `git commit --amend --no-edit` |
| Annuler le dernier commit, garder les modifications indexées | `git reset --soft HEAD~1` |
| Annuler le dernier commit, garder les modifications non indexées | `git reset HEAD~1` |
| Jeter le dernier commit et ses modifications | `git reset --hard HEAD~1` |
| Annuler un commit déjà poussé | `git revert <commit>` |
| Annuler un commit de fusion déjà poussé | `git revert -m 1 <merge-commit>` |
| Annuler une fusion, un rebase ou un reset qui vient d'avoir lieu | `git reset --hard ORIG_HEAD` |
| Récupérer une branche supprimée ou un commit perdu | `git reflog`, puis `git branch <name> <hash>` |
| Ne plus suivre un fichier désormais ignoré | `git rm --cached <file>` |
| Supprimer les fichiers non suivis | `git clean -n`, puis `git clean -fd` |

### 🧱 `reset`, `revert` et `restore`

| Commande | Ce qu'elle modifie | Sûre sur les commits poussés |
| --- | --- | --- |
| `git restore` | les fichiers de l'arbre de travail ou de l'index | ✅ (ne touche pas aux commits) |
| `git revert` | ajoute un nouveau commit qui annule un ancien | ✅ |
| `git reset` | déplace la branche vers un autre commit | ❌ réécrit l'historique |

| Mode de `git reset` | Branche | Index | Arbre de travail |
| --- | --- | --- | --- |
| `--soft` | déplacée | conservé | conservé |
| `--mixed` (par défaut) | déplacée | réinitialisé | conservé |
| `--hard` | déplacée | réinitialisé | **réinitialisé : le travail non commité est perdu** |

### 🆘 Récupérer du travail perdu

```bash
git reflog                                       # chaque position de HEAD, le filet de sécurité
git reflog show <branch>                         # chaque position d'une branche
git branch <name> <hash>                         # ramener un commit perdu sous forme de branche
git reset --hard HEAD@{1}                        # revenir là où était HEAD un déplacement plus tôt
git fsck --lost-found                            # trouver les commits orphelins vers lesquels aucune référence ne pointe
```

> [!NOTE]
> Les entrées du reflog sont conservées 90 jours par défaut (30 jours pour les commits devenus inaccessibles) et
> n'existent que dans votre clone. Les modifications non commitées et jamais indexées sont irrécupérables.

### 🧹 Nettoyer l'arbre de travail

```bash
git clean -n                                     # simulation : ce qui serait supprimé
git clean -fd                                    # supprimer les fichiers et répertoires non suivis
git clean -fdx                                   # ... ainsi que les fichiers ignorés : builds, caches, .env !
git clean -i                                     # choisir interactivement
```

### 🩹 Commit sur la mauvaise branche

```bash
git switch <right-branch>                        # aller sur la branche qui aurait dû recevoir le commit
git cherry-pick <commit>                         # y copier le commit
git switch <wrong-branch>                        # revenir en arrière
git reset --hard HEAD~1                          # retirer le commit de la mauvaise branche
```

## 📦 Stash

```bash
git stash                                        # remiser les modifications indexées et non indexées des fichiers suivis
git stash push -m "<message>"                    # ... avec une description
git stash -u                                     # inclure les fichiers non suivis
git stash -a                                     # inclure les fichiers non suivis et ignorés
git stash -p                                     # choisir les blocs à remiser
git stash --staged                               # remiser uniquement ce qui est indexé
git stash push -- <path>                         # remiser uniquement certains chemins
git stash list                                   # lister les stashs
git stash show -p stash@{1}                      # diff d'un stash
git stash apply                                  # réappliquer le dernier stash et le conserver
git stash pop                                    # réappliquer le dernier stash et le supprimer
git stash pop --index                            # ... et restaurer ce qui était indexé
git stash drop stash@{1}                         # supprimer un stash
git stash clear                                  # supprimer tous les stashs
git stash branch <branch>                        # nouvelle branche à la base du stash, stash appliqué
git stash export --to-ref refs/stashes/backup    # stocker tous les stashs dans une seule référence, p. ex. pour les pousser
```

## 🔖 Tags & versions

```bash
git tag                                          # lister les tags
git tag -l "v1.*"                                # lister les tags correspondant à un motif
git tag --sort=-v:refname                        # la version la plus récente en premier
git tag <tag>                                    # tag léger sur HEAD
git tag -a <tag> -m "<message>"                  # tag annoté : auteur, date, message
git tag -a <tag> <commit> -m "<message>"         # taguer un commit plus ancien
git tag -s <tag> -m "<message>"                  # tag annoté signé
git show <tag>                                   # détails du tag et du commit tagué
git describe --tags --abbrev=0                   # dernier tag accessible depuis HEAD
git switch --detach <tag>                        # examiner le code d'une version
git push origin <tag>                            # pousser un tag
git push --follow-tags                           # pousser les commits et leurs tags annotés
git push origin --tags                           # pousser tous les tags, tags légers compris
git tag -d <tag>                                 # supprimer un tag local
git push origin --delete refs/tags/<tag>         # supprimer un tag distant
```

> [!TIP]
> Utilisez des tags **annotés** pour les versions : ils ont un auteur, une date et un message, `git describe`
> les utilise et `push.followTags` les pousse automatiquement. Nommez les versions selon le
> [versionnage sémantique](https://semver.org) : `vMAJOR.MINOR.PATCH`.

### 🔄 Renommer un tag en local et sur le dépôt distant

```bash
git tag -a <new-tag> <old-tag>^{} -m "<message>"  # nouveau tag annoté sur le même commit
git tag -d <old-tag>                             # supprimer l'ancien tag en local
git push origin <new-tag> :refs/tags/<old-tag>   # pousser le nouveau tag et supprimer l'ancien
```

> [!WARNING]
> `git tag <new> <old>` sur un tag annoté crée un tag qui pointe vers l'ancien **objet tag**, dont le nom
> reste `<old>`. Le suffixe `^{}` fait pointer le nouveau tag directement vers le commit.

## 🪄 Réécrire l'historique

Le rebase interactif ouvre une liste de tâches dont chaque ligne est un commit :

| Commande | Effet |
| --- | --- |
| `pick` | garder le commit |
| `reword` (`r`) | le garder, modifier le message |
| `edit` (`e`) | s'arrêter pour le modifier ou le scinder |
| `squash` (`s`) | le fusionner avec le commit précédent, combiner les messages |
| `fixup` (`f`) | le fusionner avec le commit précédent, garder le message précédent |
| `drop` (`d`) | supprimer le commit |
| `exec` (`x`) | lancer une commande shell, p. ex. les tests |

Les lignes peuvent être réordonnées ; enregistrer le fichier lance le rebase.

### 🧷 Corriger un commit plus ancien

```bash
git commit --fixup <commit>                      # enregistrer un correctif pour un commit plus ancien
git rebase -i --autosquash <commit>~1            # l'intégrer à ce commit
```

### ➗ Scinder un commit

```bash
git rebase -i <commit>~1                         # marquer le commit comme edit
git reset HEAD~1                                 # l'annuler, garder ses modifications dans l'arbre de travail
git add -p                                       # indexer la première partie
git commit -m "<first-message>"                  # la commiter, recommencer pour les parties suivantes
git rebase --continue                            # terminer
```

### 🧪 `git history` (expérimental)

```bash
git history reword <commit>                      # changer un message sans rebase complet
git history split <commit>                       # scinder un commit interactivement
git history fixup <commit>                       # intégrer les modifications indexées à un commit plus ancien
git history drop <commit>                        # supprimer un commit et rejouer ses descendants (Git ≥ 2.56)
```

### 🔥 Supprimer un fichier ou un secret de tout l'historique

```bash
git filter-repo --path <file> --invert-paths     # supprimer un fichier de tous les commits
git filter-repo --replace-text <expressions-file>  # remplacer partout du texte, comme des mots de passe
```

[`git filter-repo`](https://github.com/newren/git-filter-repo) est un outil distinct
(`brew install git-filter-repo` ou `pip install git-filter-repo`) ; le projet Git le recommande plutôt que
`git filter-branch`.

> [!CAUTION]
> Un secret poussé est compromis : **révoquez-le et renouvelez-le d'abord**, puis nettoyez l'historique, forcez
> le push et demandez à tout le monde de recloner le dépôt.

## 🐛 Traquer les bugs

### 🔭 Recherche dichotomique avec `bisect`

```bash
git bisect start                                 # commencer une session bisect
git bisect bad                                   # le commit courant est défectueux
git bisect good <commit>                         # ce commit (ou tag) plus ancien fonctionnait
git bisect good                                  # après avoir testé une étape : ça fonctionne
git bisect bad                                   # après avoir testé une étape : c'est cassé
git bisect skip                                  # cette étape ne peut pas être testée
git bisect run <test-command>                    # automatiser : code 0 = good, 125 = skip, autre = bad
git bisect reset                                 # terminer la session et revenir au point de départ
```

### 🔦 Rechercher

```bash
git grep "<text>"                                # chercher dans les fichiers suivis
git grep -n "<text>" <commit>                    # ... dans un autre commit, avec les numéros de ligne
git grep -p "<text>"                             # afficher la fonction autour de chaque résultat
git range-diff <base> <old-tip> <new-tip>        # comparer deux versions d'une branche, p. ex. autour d'un rebase
```

## 🧰 Outils avancés

### 🌳 Worktrees : plusieurs branches extraites à la fois

```bash
git worktree add ../<directory> <branch>         # extraire une branche dans un autre répertoire
git worktree add -b <new-branch> ../<directory>  # ... sur une nouvelle branche
git worktree list                                # lister les worktrees
git worktree remove ../<directory>               # supprimer un worktree
git worktree prune                               # oublier les worktrees supprimés à la main
```

### 🧩 Sous-modules

```bash
git submodule add <url> <path>                   # ajouter un autre dépôt comme sous-répertoire
git submodule update --init --recursive          # récupérer et extraire tous les sous-modules
git submodule update --remote                    # amener les sous-modules à leur dernier commit amont
git submodule status                             # le commit sur lequel se trouve chaque sous-module
git submodule foreach --recursive 'git fetch'    # lancer une commande dans chaque sous-module
git rm <path>                                    # supprimer un sous-module
```

### 🐘 Dépôts volumineux

```bash
git clone --filter=blob:none --sparse <url>      # clone rapide sans les fichiers des autres répertoires
git sparse-checkout set <directory>...           # ne travailler que sur certains répertoires
git sparse-checkout add <directory>              # ajouter un répertoire
git sparse-checkout disable                      # revenir à une extraction complète
git backfill                                     # télécharger par lots les fichiers manquants d'un clone partiel (expérimental)
git maintenance start                            # maintenance en arrière-plan : prefetch, commit-graph, repack
```

### 🧽 Maintenance et export

```bash
git gc                                           # compacter les objets et éliminer ceux qui sont inaccessibles
git fsck                                         # vérifier l'intégrité du dépôt
git count-objects -vH                            # taille du dépôt sur le disque
git repo structure                               # nombre de références et d'objets (expérimental)
git archive --format=zip -o <file>.zip HEAD      # exporter un instantané sans le répertoire .git
git bundle create <file>.bundle --all            # tout le dépôt dans un seul fichier, pour un transfert hors ligne
git notes add -m "<note>" <commit>               # attacher une note à un commit sans le modifier
```

### 🪝 Hooks

Les hooks sont des scripts que Git exécute lors d'événements comme `pre-commit`, `commit-msg` ou `pre-push`.
Ils se trouvent dans `.git/hooks/` (non versionné) ou dans un répertoire défini par `core.hooksPath`. Pour les
partager avec une équipe, utilisez un framework comme [pre-commit](https://pre-commit.com), comme le fait ce
dépôt.

```bash
git config core.hooksPath .githooks              # utiliser les hooks versionnés de .githooks/
git hook run pre-commit                          # lancer un hook à la main
git commit --no-verify                           # ignorer une fois les hooks pre-commit et commit-msg
```

## 🙈 .gitignore & .gitattributes

`.gitignore` liste les fichiers que Git ne doit pas suivre ; `.gitattributes` indique à Git comment traiter les
fichiers qu'il suit : fins de ligne, fichiers binaires, diffs, fusions, statistiques GitHub.

| Motif | Correspond à |
| --- | --- |
| `*.log` | tous les fichiers `.log`, dans n'importe quel répertoire |
| `build/` | tous les répertoires nommés `build` |
| `/build` | `build` à la racine du dépôt uniquement |
| `docs/*.pdf` | les PDF directement dans `docs/` |
| `docs/**/*.pdf` | les PDF n'importe où sous `docs/` |
| `!keep.log` | réinclure un fichier ignoré par une règle précédente |

```bash
git check-ignore -v <path>                       # quelle règle ignore un chemin, et depuis quel fichier
git status --ignored                             # afficher aussi les fichiers ignorés
git ls-files --others --ignored --exclude-standard  # lister tous les fichiers ignorés
git rm -r --cached . && git add .                # réappliquer .gitignore aux fichiers déjà suivis
git check-attr -a -- <file>                      # attributs qui s'appliquent à un fichier
git ls-files --eol                               # fins de ligne dans l'index et dans l'arbre de travail
git add --renormalize .                          # appliquer les nouvelles règles de fin de ligne aux fichiers suivis
```

| Règles dans | Partagées avec l'équipe | À utiliser pour |
| --- | --- | --- |
| `.gitignore` | ✅ commité | sorties de build, dépendances, secrets du projet |
| `.git/info/exclude` | ❌ ce clone uniquement | fichiers personnels dans un dépôt |
| `~/.config/git/ignore` | ❌ tous vos dépôts | fichiers de l'OS et de l'éditeur : `.DS_Store`, `.idea/` |

Ce dépôt fournit des modèles commentés et prêts à l'emploi :
[`default.gitignore`](templates/default.gitignore) et [`default.gitattributes`](templates/default.gitattributes).

```bash
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitignore -o .gitignore
curl -fsSL https://raw.githubusercontent.com/DmytroPalahin/git-cheat-sheet/main/templates/default.gitattributes -o .gitattributes
```

📘 Le [guide complet](docs/fr/gitignore-gitattributes.md) explique la syntaxe, chaque bloc des deux modèles
et comment les adopter dans un dépôt existant.

## 🐙 GitHub & GitHub CLI

```bash
gh auth login                                    # se connecter à GitHub
gh repo clone <owner>/<repo>                     # cloner un dépôt
gh repo create <name> --private --source=. --push  # créer un dépôt à partir du répertoire courant
gh repo fork <owner>/<repo> --clone              # forker et cloner
gh repo sync                                     # mettre à jour le dépôt local depuis GitHub
gh pr create --fill                              # ouvrir une pull request depuis la branche courante
gh pr list                                       # lister les pull requests ouvertes
gh pr checkout <number>                          # extraire une pull request en local
gh pr status                                     # vos pull requests et leurs vérifications
gh pr merge <number> --squash --delete-branch    # fusionner et supprimer la branche
gh issue create                                  # ouvrir une issue
gh release create <tag> --generate-notes         # publier une release avec des notes générées
gh browse                                        # ouvrir le dépôt dans le navigateur
```

| Fonctionnalité | Ce qu'elle apporte |
| --- | --- |
| `Closes #42` dans une pull request ou un commit | ferme l'issue lors de la fusion dans la branche par défaut |
| `.github/CODEOWNERS` | demandes de revue automatiques aux responsables d'un chemin |
| `.github/workflows/*.yml` | GitHub Actions : CI/CD sur push, pull request, tag, planification |
| Protection de branche / rulesets | revues et vérifications obligatoires, pas de force-push sur `main` |
| `.git-blame-ignore-revs` | commits de formatage masqués dans la vue blame |

## 🚦 Workflows & bonnes pratiques

### 🌱 Workflow par branche de fonctionnalité

```bash
git switch main && git pull                      # partir d'une branche main à jour
git switch -c feat/<short-name>                  # une branche par modification
git add -p && git commit                         # des commits petits et ciblés
git fetch origin && git rebase origin/main       # rester à jour avec main
git push -u origin feat/<short-name>             # publier la branche
gh pr create --fill                              # ouvrir une pull request et demander une revue
git switch main && git pull && git branch -d feat/<short-name>  # après la fusion : faire le ménage
```

### ✅ Bonnes habitudes

- **Commitez petit et souvent** : une modification logique par commit, avec un message qui explique
  *pourquoi*.
- **Faites un pull avant de pousser**, et intégrez régulièrement `main` dans les branches de longue durée.
- **Ne commitez jamais de secrets** : gardez `.env` et les clés dans `.gitignore`, activez l'analyse des
  secrets, renouvelez ceux qui ont fuité.
- **Ne réécrivez pas l'historique partagé** ; si vous devez forcer le push de votre propre branche, utilisez
  `--force-with-lease`.
- **Protégez `main`** : pull requests, revues et CI au vert avant toute fusion.
- **Taguez les versions** avec des tags annotés de version sémantique et tenez un `CHANGELOG.md`.
- **Fixez les fins de ligne** avec `.gitattributes` au lieu de dépendre du `core.autocrlf` de chacun.
- **Signez vos commits** pour que les autres puissent se fier à leur auteur.

## 🔬 Sous le capot

Git est une base de données adressée par le contenu, qui compte quatre types d'objets :

| Objet | Contient |
| --- | --- |
| **blob** | le contenu d'un fichier |
| **tree** | un répertoire : noms, modes et les blobs ou trees vers lesquels ils pointent |
| **commit** | un tree, le ou les commits parents, l'auteur, le committer et le message |
| **tag** | un tag annoté : objet cible, auteur du tag et message |

```bash
git cat-file -t <object>                         # type d'un objet
git cat-file -p <object>                         # contenu d'un objet
git ls-tree HEAD                                 # le tree du dernier commit
git rev-parse HEAD                               # hash complet d'une révision
git rev-parse --show-toplevel                    # répertoire racine du dépôt
git hash-object <file>                           # le hash qu'un fichier obtiendrait en tant que blob
git show-ref                                     # chaque référence et son hash
git for-each-ref --sort=-committerdate refs/heads/  # branches, les plus récentes en premier
git repo info --all                              # métadonnées du dépôt : hash, format des références... (expérimental)
```

```text
.git/
├── HEAD            la branche courante, p. ex. "ref: refs/heads/main"
├── config          paramètres de ce dépôt (git config --local)
├── index           la zone de staging
├── objects/        blobs, trees, commits et tags
├── refs/
│   ├── heads/      branches locales
│   ├── remotes/    branches de suivi distantes
│   └── tags/       tags
├── logs/           reflogs
└── hooks/          hooks côté client
```

> [!NOTE]
> **En prévision de Git 3.0.** Les nouveaux dépôts utiliseront par défaut la branche `main`, le hash SHA-256
> et le stockage des références `reftable`. Les dépôts existants ne sont pas convertis. Vous pouvez déjà les
> adopter avec `init.defaultBranch main`, `git init --object-format=sha256` et `git init --ref-format=reftable`.

## 📚 Ressources

- Le [manuel de référence de Git](https://git-scm.com/docs) et le livre gratuit
  [Pro Git](https://git-scm.com/book)
- Les [notes de version de Git](https://github.com/git/git/tree/master/Documentation/RelNotes) et
  [les temps forts Git du blog GitHub](https://github.blog/open-source/git/)
- Les [changements incompatibles prévus pour Git 3.0](https://git-scm.com/docs/BreakingChanges)
- Le [manuel de GitHub CLI](https://cli.github.com/manual/)
- [Learn Git Branching](https://learngitbranching.js.org) : des exercices visuels interactifs
- [Oh Shit, Git!?!](https://ohshitgit.com) : des solutions en termes simples aux erreurs courantes
- [Conventional Commits](https://www.conventionalcommits.org) et [Semantic Versioning](https://semver.org)
- La [collection de modèles `.gitignore` de GitHub](https://github.com/github/gitignore)

<!-- end:content -->

---

## 🤝 Contribuer

Les corrections, les nouvelles commandes et les traductions sont les bienvenues. Lisez
[CONTRIBUTING.md](CONTRIBUTING.md) : une modification commence par une issue et arrive par une pull request,
elle est faite dans toutes les langues, et `make check` lance les hooks et les tests, comme la CI.

## 📄 Licence

[MIT](LICENSE) © Dmytro Palahin. Consultez le [journal des modifications](CHANGELOG.md) pour l'historique des
versions.
