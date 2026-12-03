"""The languages of the cheat sheet, their source files and the labels of the generated documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from tools import ROOT


@dataclass(frozen=True)
class Language:
    code: str
    name: str
    flag: str
    readme: Path
    guide: Path
    labels: dict[str, str] = field(default_factory=dict)

    @property
    def sources(self) -> tuple[Path, Path]:
        return self.readme, self.guide

    @property
    def pdf_name(self) -> str:
        return f"git-cheat-sheet-{self.code}.pdf"

    @property
    def switcher_label(self) -> str:
        return f"{self.flag} {self.name}".strip()


LANGUAGES: tuple[Language, ...] = (
    Language(
        code="en",
        name="English",
        flag="🇬🇧",
        readme=ROOT / "README.md",
        guide=ROOT / "docs" / "en" / "gitignore-gitattributes.md",
        labels={
            "contents": "Contents",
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
        flag="🇫🇷",
        readme=ROOT / "README.fr.md",
        guide=ROOT / "docs" / "fr" / "gitignore-gitattributes.md",
        labels={
            "contents": "Sommaire",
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
        # No flag for Russian, by the author's choice.
        flag="",
        readme=ROOT / "README.ru.md",
        guide=ROOT / "docs" / "ru" / "gitignore-gitattributes.md",
        labels={
            "contents": "Содержание",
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
)

SOURCE = LANGUAGES[0]
TRANSLATIONS = LANGUAGES[1:]


def by_code(code: str) -> Language:
    for language in LANGUAGES:
        if language.code == code:
            return language
    raise KeyError(f"unknown language {code!r}; expected one of {[lang.code for lang in LANGUAGES]}")
