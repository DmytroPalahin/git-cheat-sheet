"""The languages of the cheat sheet, their source files and the labels of the generated documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tools import ROOT

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class Language:
    code: str
    name: str
    # language_TERRITORY, as the Open Graph protocol writes it for a shared link
    locale: str
    readme: Path
    guide: Path
    labels: dict[str, str] = field(default_factory=dict)

    @property
    def sources(self) -> tuple[Path, Path]:
        return self.readme, self.guide

    @property
    def pdf_name(self) -> str:
        return f"git-cheat-sheet-{self.code}.pdf"


LANGUAGES: tuple[Language, ...] = (
    Language(
        code="en",
        name="English",
        locale="en_US",
        readme=ROOT / "README.md",
        guide=ROOT / "docs" / "en" / "gitignore-gitattributes.md",
        labels={
            "contents": "Contents",
            "languages": "Languages",
            "skip": "Skip to the content",
            "appendix": "Appendix",
            "version": "Version",
            "updated": "Updated",
            "download": "Download the PDF",
            "source": "Source on GitHub",
            "copy": "Copy",
            "copied": "Copied",
            "note": "Note",
            "tip": "Tip",
            "important": "Important",
            "warning": "Warning",
            "caution": "Caution",
            "license": "MIT License",
        },
    ),
    Language(
        code="fr",
        name="Français",
        locale="fr_FR",
        readme=ROOT / "README.fr.md",
        guide=ROOT / "docs" / "fr" / "gitignore-gitattributes.md",
        labels={
            "contents": "Sommaire",
            "languages": "Langues",
            "skip": "Aller au contenu",
            "appendix": "Annexe",
            "version": "Version",
            "updated": "Mis à jour",
            "download": "Télécharger le PDF",
            "source": "Source sur GitHub",
            "copy": "Copier",
            "copied": "Copié",
            "note": "Remarque",
            "tip": "Astuce",
            "important": "Important",
            "warning": "Avertissement",
            "caution": "Attention",
            "license": "Licence MIT",
        },
    ),
    Language(
        code="ru",
        name="Русский",
        locale="ru_RU",
        readme=ROOT / "README.ru.md",
        guide=ROOT / "docs" / "ru" / "gitignore-gitattributes.md",
        labels={
            "contents": "Содержание",
            "languages": "Языки",
            "skip": "Перейти к содержимому",
            "appendix": "Приложение",
            "version": "Версия",
            "updated": "Обновлено",
            "download": "Скачать PDF",
            "source": "Исходники на GitHub",
            "copy": "Копировать",
            "copied": "Скопировано",
            "note": "Примечание",
            "tip": "Совет",
            "important": "Важно",
            "warning": "Предупреждение",
            "caution": "Осторожно",
            "license": "Лицензия MIT",
        },
    ),
    Language(
        code="uk",
        name="Українська",
        locale="uk_UA",
        readme=ROOT / "README.uk.md",
        guide=ROOT / "docs" / "uk" / "gitignore-gitattributes.md",
        labels={
            "contents": "Зміст",
            "languages": "Мови",
            "skip": "Перейти до вмісту",
            "appendix": "Додаток",
            "version": "Версія",
            "updated": "Оновлено",
            "download": "Завантажити PDF",
            "source": "Код на GitHub",
            "copy": "Копіювати",
            "copied": "Скопійовано",
            "note": "Примітка",
            "tip": "Порада",
            "important": "Важливо",
            "warning": "Попередження",
            "caution": "Обережно",
            "license": "Ліцензія MIT",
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
