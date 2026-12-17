"""The languages of the cheat sheet, their source files and the labels of the generated documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tools import ROOT

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class Language:
    # the code in the names of the files, in the addresses of the website and in `--lang`.
    # Ukrainian is `ua`, the code of the country and the one a reader looks for
    code: str
    name: str
    # the tag of the language in a page (BCP 47): `<html lang>`, `hreflang`, `inLanguage`.
    # ISO 639-1 names Ukrainian `uk`, and a browser knows it under that tag only
    tag: str
    # language_TERRITORY, as the Open Graph protocol writes it for a shared link
    locale: str
    readme: Path
    guide: Path
    labels: dict[str, str] = field(default_factory=dict)
    # the codes the language had before: the website still answers at the addresses they gave
    former: tuple[str, ...] = ()

    @property
    def sources(self) -> tuple[Path, Path]:
        return self.readme, self.guide

    @property
    def pdf_name(self) -> str:
        return pdf_name_of(code=self.code)

    @property
    def former_pdf_names(self) -> tuple[str, ...]:
        return tuple(pdf_name_of(code=code) for code in self.former)


def pdf_name_of(code: str) -> str:
    return f"git-cheat-sheet-{code}.pdf"


LANGUAGES: tuple[Language, ...] = (
    Language(
        code="en",
        name="English",
        tag="en",
        locale="en_US",
        readme=ROOT / "README.md",
        guide=ROOT / "docs" / "en" / "gitignore-gitattributes.md",
        labels={
            "contents": "Contents",
            "languages": "Languages",
            # the switch of the theme in the top bar, then the name of each of its choices
            "theme": "Theme",
            "light": "Light",
            "dark": "Dark",
            "system": "System",
            "skip": "Skip to the content",
            # the page of a chapter: the way to the whole cheat sheet, then, at its end, the chapter
            # before and the next one, and the name of these two links
            "whole": "All on one page",
            "previous": "Previous",
            "next": "Next",
            "neighbours": "Other chapters",
            "appendix": "Appendix",
            "version": "Version",
            "updated": "Updated",
            "download": "Download the PDF",
            "source": "Source on GitHub",
            "online": "Read online",
            "copy": "Copy",
            "copied": "Copied",
            "note": "Note",
            "tip": "Tip",
            "important": "Important",
            "warning": "Warning",
            "caution": "Caution",
            "license": "MIT License",
            # a result of a search: its title, about 60 characters, and its description, about 160
            "headline": "{title}: commands, workflows, recovery and a PDF",
            "summary": "{commands}+ Git commands with a copy button, from the first commit to history surgery. "
            "Free, in {languages} languages, with a PDF to print.",
            # the description of the page of a chapter: its Git commands, which end their list
            # themselves, with a full stop or with «…»; then the one of a chapter without a command
            "chapter_summary": "{chapter} — {commands} "
            "Each command with a copy button, in a free Git cheat sheet in {languages} languages.",
            "chapter_plain": "{chapter}: a chapter of a free Git cheat sheet in {languages} languages, with a copy button on each command and a PDF to print.",
        },
    ),
    Language(
        code="fr",
        name="Français",
        tag="fr",
        locale="fr_FR",
        readme=ROOT / "README.fr.md",
        guide=ROOT / "docs" / "fr" / "gitignore-gitattributes.md",
        labels={
            "contents": "Sommaire",
            "languages": "Langues",
            # the switch of the theme in the top bar, then the name of each of its choices
            "theme": "Thème",
            "light": "Clair",
            "dark": "Sombre",
            "system": "Système",
            "skip": "Aller au contenu",
            # the page of a chapter: the way to the whole cheat sheet, then, at its end, the chapter
            # before and the next one, and the name of these two links
            "whole": "Tout sur une page",
            "previous": "Précédent",
            "next": "Suivant",
            "neighbours": "Autres chapitres",
            "appendix": "Annexe",
            "version": "Version",
            "updated": "Mis à jour",
            "download": "Télécharger le PDF",
            "source": "Source sur GitHub",
            "online": "Lire en ligne",
            "copy": "Copier",
            "copied": "Copié",
            "note": "Remarque",
            "tip": "Astuce",
            "important": "Important",
            "warning": "Avertissement",
            "caution": "Attention",
            "license": "Licence MIT",
            # a result of a search: its title, about 60 characters, and its description, about 160
            "headline": "{title} : commandes, workflows, récupération et PDF",
            "summary": "{commands}+ commandes Git avec un bouton de copie, du premier commit à la chirurgie de l'historique. "
            "Gratuit, en {languages} langues, avec un PDF à imprimer.",
            # the description of the page of a chapter: its Git commands, which end their list
            # themselves, with a full stop or with «…»; then the one of a chapter without a command
            "chapter_summary": "{chapter} — {commands} "
            "Chaque commande avec un bouton de copie, dans un aide-mémoire Git gratuit en {languages} langues.",
            "chapter_plain": "{chapter} : un chapitre d'un aide-mémoire Git gratuit en {languages} langues, avec un bouton de copie sur chaque commande et un PDF à imprimer.",
        },
    ),
    Language(
        code="ru",
        name="Русский",
        tag="ru",
        locale="ru_RU",
        readme=ROOT / "README.ru.md",
        guide=ROOT / "docs" / "ru" / "gitignore-gitattributes.md",
        labels={
            "contents": "Содержание",
            "languages": "Языки",
            # the switch of the theme in the top bar, then the name of each of its choices
            "theme": "Тема",
            "light": "Светлая",
            "dark": "Тёмная",
            "system": "Системная",
            "skip": "Перейти к содержимому",
            # the page of a chapter: the way to the whole cheat sheet, then, at its end, the chapter
            # before and the next one, and the name of these two links
            "whole": "Всё на одной странице",
            "previous": "Назад",
            "next": "Далее",
            "neighbours": "Другие главы",
            "appendix": "Приложение",
            "version": "Версия",
            "updated": "Обновлено",
            "download": "Скачать PDF",
            "source": "Исходники на GitHub",
            "online": "Читать онлайн",
            "copy": "Копировать",
            "copied": "Скопировано",
            "note": "Примечание",
            "tip": "Совет",
            "important": "Важно",
            "warning": "Предупреждение",
            "caution": "Осторожно",
            "license": "Лицензия MIT",
            # a result of a search: its title, about 60 characters, and its description, about 160
            "headline": "{title}: команды, сценарии, восстановление и PDF",
            "summary": "{commands}+ команд Git, копируются одним нажатием: от первого коммита до правки "
            "истории. Бесплатно, на {languages} языках, есть PDF для печати.",
            # the description of the page of a chapter: its Git commands, which end their list
            # themselves, with a full stop or with «…»; then the one of a chapter without a command
            "chapter_summary": "{chapter} — {commands} "
            "Каждая команда копируется одним нажатием: бесплатная шпаргалка по Git на {languages} языках.",
            "chapter_plain": "{chapter}: глава бесплатной шпаргалки по Git на {languages} языках. Команды копируются одним нажатием, есть PDF для печати.",
        },
    ),
    Language(
        code="ua",
        name="Українська",
        tag="uk",
        # until 1.4.0 the files and the addresses had the tag of the language
        former=("uk",),
        locale="uk_UA",
        readme=ROOT / "README.ua.md",
        guide=ROOT / "docs" / "ua" / "gitignore-gitattributes.md",
        labels={
            "contents": "Зміст",
            "languages": "Мови",
            # the switch of the theme in the top bar, then the name of each of its choices
            "theme": "Тема",
            "light": "Світла",
            "dark": "Темна",
            "system": "Системна",
            "skip": "Перейти до вмісту",
            # the page of a chapter: the way to the whole cheat sheet, then, at its end, the chapter
            # before and the next one, and the name of these two links
            "whole": "Шпаргалка на одній сторінці",
            "previous": "Назад",
            "next": "Далі",
            "neighbours": "Інші розділи",
            "appendix": "Додаток",
            "version": "Версія",
            "updated": "Оновлено",
            "download": "Завантажити PDF",
            "source": "Код на GitHub",
            "online": "Читати онлайн",
            "copy": "Копіювати",
            "copied": "Скопійовано",
            "note": "Примітка",
            "tip": "Порада",
            "important": "Важливо",
            "warning": "Попередження",
            "caution": "Обережно",
            "license": "Ліцензія MIT",
            # a result of a search: its title, about 60 characters, and its description, about 160
            "headline": "{title}: команди, сценарії, відновлення та PDF",
            "summary": "{commands}+ команд Git із кнопкою копіювання: від першого коміту до правки історії. "
            "Безкоштовно, {languages} мовами, з PDF для друку.",
            # the description of the page of a chapter: its Git commands, which end their list
            # themselves, with a full stop or with «…»; then the one of a chapter without a command
            "chapter_summary": "{chapter} — {commands} "
            "Кожна команда з кнопкою копіювання: безкоштовна шпаргалка з Git {languages} мовами.",
            "chapter_plain": "{chapter}: розділ безкоштовної шпаргалки з Git {languages} мовами. Команди з кнопкою копіювання, є PDF для друку.",
        },
    ),
)

SOURCE: Language = LANGUAGES[0]
TRANSLATIONS: tuple[Language, ...] = LANGUAGES[1:]


def by_code(code: str) -> Language:
    for language in LANGUAGES:
        if language.code == code:
            return language
    raise KeyError(
        f"unknown language {code!r}; expected one of {[lang.code for lang in LANGUAGES]}"
    )
