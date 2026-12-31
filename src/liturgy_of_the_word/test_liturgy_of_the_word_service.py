from datetime import date
from typing import Dict, List

import pytest

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.liturgy_of_the_word import liturgy_of_the_word_service
from src.liturgy_of_the_word.bible_reading_retrieval.bible_reading_retrieval_service import MassReadingPassages
from src.liturgy_of_the_word.liturgy_of_the_word_models import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)


def _make_english_passages(
    *,
    title: str,
    second_reading_text: str | None = None,
    second_reading_ref: str | None = None,
) -> MassReadingPassages:
    readings: Dict[LiturgyOfTheWordSectionEnglish | LiturgyOfTheWordSectionVietnamese, str] = {
        LiturgyOfTheWordSectionEnglish.FIRST_READING: "As I watched: Thrones were set up.",
        LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: (
            "In the sight of the angels I will sing your praises, Lord.\n"
            "I will give thanks to you, O LORD, with all my heart."
        ),
        LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Bless the LORD, all you angels.",
        LiturgyOfTheWordSectionEnglish.GOSPEL: "Jesus saw Nathanael coming toward him.",
    }
    citations: Dict[LiturgyOfTheWordSectionEnglish | LiturgyOfTheWordSectionVietnamese, str] = {
        LiturgyOfTheWordSectionEnglish.FIRST_READING: "Daniel 7:9-10, 13-14",
        LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Psalm 138:1-2ab, 2cde-3, 4-5",
        LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Psalm 103:21",
        LiturgyOfTheWordSectionEnglish.GOSPEL: "John 1:47-51",
    }
    if second_reading_text is not None:
        readings[LiturgyOfTheWordSectionEnglish.SECOND_READING] = second_reading_text
    if second_reading_ref is not None:
        citations[LiturgyOfTheWordSectionEnglish.SECOND_READING] = second_reading_ref
    return {
        "title": title,
        "readings": readings,
        "citations": citations,
        "psalm": {
            "refrain": "In the sight of the angels I will sing your praises, Lord.",
            "verses": ["I will give thanks to you, O LORD, with all my heart."],
        },
    }


def _make_vietnamese_passages(
    *,
    title: str,
    second_reading_text: str | None = None,
    second_reading_ref: str | None = None,
) -> MassReadingPassages:
    readings: Dict[LiturgyOfTheWordSectionEnglish | LiturgyOfTheWordSectionVietnamese, str] = {
        LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Trong thị kiến ban đêm...",
        LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: (
            "Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa.\n1. Lạy Chúa, con sẽ ca tụng Chúa hết lòng."
        ),
        LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Hãy chúc tụng Chúa đi.",
        LiturgyOfTheWordSectionVietnamese.GOSPEL: "Khi ấy, Đức Giê-su thấy ông Na-tha-na-en...",
    }
    citations: Dict[LiturgyOfTheWordSectionEnglish | LiturgyOfTheWordSectionVietnamese, str] = {
        LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Đn 7,9-10.13-14",
        LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Tv 137,1-2a.2bc-3.4-5",
        LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Tv 102,21",
        LiturgyOfTheWordSectionVietnamese.GOSPEL: "Ga 1,47-51",
    }
    if second_reading_text is not None:
        readings[LiturgyOfTheWordSectionVietnamese.SECOND_READING] = second_reading_text
    if second_reading_ref is not None:
        citations[LiturgyOfTheWordSectionVietnamese.SECOND_READING] = second_reading_ref
    return {
        "title": title,
        "readings": readings,
        "citations": citations,
        "psalm": {
            "refrain": "Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa.",
            "verses": ["1. Lạy Chúa, con sẽ ca tụng Chúa hết lòng."],
        },
    }


@pytest.mark.unit()
def test_generate_liturgy_of_the_word_section_content_single_celebration(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    target_date = date(2026, 9, 29)
    en_passages = _make_english_passages(title="Feast of Saints Michael, Gabriel, and Raphael, Archangels")
    vi_passages = _make_vietnamese_passages(title="Lễ các Tổng Lãnh Thiên Thần Mi-ca-en, Gáp-ri-en và Ra-pha-en")

    retrieval_calls: List[tuple[date, BibleLanguage]] = []

    def fake_retrieve_reading_passages(
        reading_date: date,
        bible_language: BibleLanguage = BibleLanguage.ENGLISH,
    ) -> List[MassReadingPassages]:
        retrieval_calls.append((reading_date, bible_language))
        if bible_language == BibleLanguage.ENGLISH:
            return [en_passages]
        return [vi_passages]

    class FakeLiturgicalCalendarAPIWrapper:
        def __init__(self, year: int) -> None:
            assert year == 2026

        def get_daily_ordo_liturgical_calendar_info(self, target_date: date) -> List[Dict[str, object]]:
            assert target_date == date(2026, 9, 29)
            return [{"name": "Saints Michael, Gabriel, and Raphael, Archangels"}]

    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "retrieve_reading_passages_for_date",
        fake_retrieve_reading_passages,
    )
    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "LiturgicalCalendarAPIWrapper",
        FakeLiturgicalCalendarAPIWrapper,
    )

    result = liturgy_of_the_word_service.generate_liturgy_of_the_word_section_content(day=29, month=9, year=2026)

    assert retrieval_calls == [
        (target_date, BibleLanguage.ENGLISH),
        (target_date, BibleLanguage.VIETNAMESE),
    ]
    assert result.reading_date == target_date
    assert result.celebrations == ["Saints Michael, Gabriel, and Raphael, Archangels"]
    assert result.english_passages == [en_passages]
    assert result.vietnamese_passages == [vi_passages]

    stdout = capsys.readouterr().out
    assert "Today [Date: 09/29/2026]: We celebrate Saints Michael, Gabriel, and Raphael, Archangels" in stdout
    assert "Additionally we also celebrate" not in stdout


@pytest.mark.unit()
def test_generate_liturgy_of_the_word_section_content_multiple_celebrations_and_second_reading(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    en_passages = _make_english_passages(
        title="Fourth Sunday of Advent",
        second_reading_text="Paul, a slave of Christ Jesus...",
        second_reading_ref="Romans 1:1-7",
    )
    vi_passages = _make_vietnamese_passages(
        title="Chúa Nhật IV Mùa Vọng",
        second_reading_text="Tôi là Phao-lô, tôi tớ của Đức Ki-tô Giê-su...",
        second_reading_ref="Rm 1,1-7",
    )

    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "retrieve_reading_passages_for_date",
        lambda reading_date, bible_language=BibleLanguage.ENGLISH: (
            [en_passages] if bible_language == BibleLanguage.ENGLISH else [vi_passages]
        ),
    )

    class FakeLiturgicalCalendarAPIWrapper:
        def __init__(self, year: int) -> None:
            self.year = year

        def get_daily_ordo_liturgical_calendar_info(self, target_date: date) -> List[Dict[str, object]]:
            return [
                {"name": "Fourth Sunday of Advent"},
                {"name": "Optional Memorial Example"},
                {"name": None},
            ]

    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "LiturgicalCalendarAPIWrapper",
        FakeLiturgicalCalendarAPIWrapper,
    )

    result = liturgy_of_the_word_service.generate_liturgy_of_the_word_section_content(day=20, month=12, year=2026)

    assert result.celebrations == ["Fourth Sunday of Advent", "Optional Memorial Example"]
    assert LiturgyOfTheWordSectionEnglish.SECOND_READING in result.english_passages[0]["readings"]
    assert LiturgyOfTheWordSectionVietnamese.SECOND_READING in result.vietnamese_passages[0]["readings"]

    stdout = capsys.readouterr().out
    assert "Today [Date: 12/20/2026]: We celebrate Fourth Sunday of Advent" in stdout
    assert "Additionally we also celebrate the following celebrations today: \n- Optional Memorial Example" in stdout


@pytest.mark.unit()
def test_generate_liturgy_of_the_word_section_content_empty_celebrations(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    en_passages = _make_english_passages(title="Thursday of the First Week in Ordinary Time")
    vi_passages = _make_vietnamese_passages(title="Thứ Năm tuần I Thường niên")

    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "retrieve_reading_passages_for_date",
        lambda reading_date, bible_language=BibleLanguage.ENGLISH: (
            [en_passages] if bible_language == BibleLanguage.ENGLISH else [vi_passages]
        ),
    )

    class FakeEmptyLiturgicalCalendarAPIWrapper:
        def __init__(self, year: int) -> None:
            self.year = year

        def get_daily_ordo_liturgical_calendar_info(self, target_date: date) -> List[Dict[str, object]]:
            return []

    monkeypatch.setattr(
        liturgy_of_the_word_service,
        "LiturgicalCalendarAPIWrapper",
        FakeEmptyLiturgicalCalendarAPIWrapper,
    )

    result = liturgy_of_the_word_service.generate_liturgy_of_the_word_section_content(day=15, month=1, year=2026)

    assert result.celebrations == []
    stdout = capsys.readouterr().out
    assert "Today [Date: 01/15/2026]: No liturgical celebrations found." in stdout


@pytest.mark.unit()
def test_parse_named_cli_args() -> None:
    explicit_args = liturgy_of_the_word_service._parse_named_cli_args(["-d", "25", "-m", "12", "-y", "2026"])
    assert explicit_args.day == 25
    assert explicit_args.month == 12
    assert explicit_args.year == 2026

    default_args = liturgy_of_the_word_service._parse_named_cli_args([])
    today = date.today()
    assert default_args.day == today.day
    assert default_args.month == today.month
    assert default_args.year == today.year
