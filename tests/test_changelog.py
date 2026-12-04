from typing import LiteralString

import pytest
from tools.changelog import CHANGELOG, notes, problems

SAMPLE = """# Changelog

## [Unreleased]

### Added

- Something new.

## [1.1.0] - 2026-02-01

### Fixed

- A bug.

## [1.0.0] - 2026-01-01

### Added

- First release.

[Unreleased]: https://example.com/compare/v1.1.0...HEAD
[1.1.0]: https://example.com/compare/v1.0.0...v1.1.0
[1.0.0]: https://example.com/releases/tag/v1.0.0
"""


def test_notes_of_a_release() -> None:
    assert notes(text=SAMPLE, version="v1.1.0") == "### Fixed\n\n- A bug.\n"


def test_notes_of_the_last_section_exclude_the_links() -> None:
    assert "https://" not in notes(text=SAMPLE, version="1.0.0")


def test_unknown_version_is_an_error() -> None:
    with pytest.raises(expected_exception=ValueError, match=r"no section for 2\.0\.0"):
        notes(text=SAMPLE, version="v2.0.0")


def test_valid_changelog_has_no_problems() -> None:
    assert problems(text=SAMPLE) == []


def test_order_dates_links_and_categories_are_checked() -> None:
    broken: LiteralString = (
        SAMPLE.replace("## [1.1.0] - 2026-02-01", "## [1.1.0]")
        .replace("### Fixed", "### Bugs")
        .replace("[1.0.0]: https://example.com/releases/tag/v1.0.0\n", "")
    )
    found: list[str] = problems(text=broken)
    assert any("no date" in issue for issue in found)
    assert any("unknown category" in issue for issue in found)
    assert any("no link reference" in issue for issue in found)


def test_the_repository_changelog_is_valid() -> None:
    assert problems(text=CHANGELOG.read_text(encoding="utf-8")) == []


def test_a_link_to_the_wrong_tags_is_reported() -> None:
    wrong: LiteralString = SAMPLE.replace(
        "compare/v1.0.0...v1.1.0", "compare/v1.0.0...v1.2.0"
    )
    assert problems(text=wrong) == [
        "[1.1.0] link should end with /compare/v1.0.0...v1.1.0"
    ]


def test_unreleased_compares_with_the_latest_release() -> None:
    stale: LiteralString = SAMPLE.replace(
        "compare/v1.1.0...HEAD", "compare/v1.0.0...HEAD"
    )
    assert problems(text=stale) == [
        "[Unreleased] link should end with /compare/v1.1.0...HEAD"
    ]
