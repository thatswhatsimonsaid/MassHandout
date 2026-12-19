from datetime import date
from typing import List

import pytest

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.bible_reading_retrieval import bible_reading_retrieval_service
from src.bible_reading_retrieval.catholic_readings_models import DailyReading
from src.bible_reading_retrieval.liturgy_of_the_word_section import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)


def _make_daily_reading(
    *,
    reading_date: date,
    title: str = "",
    first_text: str = "First reading text.",
    psalm_refrain: str = "Refrain text.",
    psalm_verses: List[str] | None = None,
    second_ref: str | None = None,
    second_text: str | None = None,
    acclamation_text: str = "Alleluia.",
    gospel_text: str = "Gospel text.",
) -> DailyReading:
    return DailyReading(
        date=reading_date,
        title=title,
        associatedLink="https://example.org/reading",
        firstReadingBibleReference="Gen 1:1",
        firstReadingText=first_text,
        responsorialPsalmBibleReference="Ps 1:1",
        responsorialPsalmRefrain=psalm_refrain,
        responsorialPsalmVerses=psalm_verses if psalm_verses is not None else ["Verse 1.", "Verse 2."],
        secondReadingBibleReference=second_ref,
        secondReadingText=second_text,
        gospelAcclamationText=acclamation_text,
        gospelReadingBibleReference="Jn 1:1",
        gospelReadingText=gospel_text,
    )


@pytest.mark.unit()
def test_retrieve_reading_passages_for_date_english_weekday(monkeypatch: pytest.MonkeyPatch) -> None:
    target_date = date(2026, 12, 19)
    weekday_entry = _make_daily_reading(reading_date=target_date, title="Saturday of the Third Week of Advent")

    monkeypatch.setattr(
        bible_reading_retrieval_service.english_catholic_readings_api,
        "fetch_english_daily_readings",
        lambda d: [weekday_entry] if d == target_date else [],
    )

    result = bible_reading_retrieval_service.retrieve_reading_passages_for_date(
        reading_date=target_date,
        bible_language=BibleLanguage.ENGLISH,
    )

    assert result == [
        {
            LiturgyOfTheWordSectionEnglish.FIRST_READING: "First reading text.",
            LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Refrain text.\nVerse 1.\nVerse 2.",
            LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Alleluia.",
            LiturgyOfTheWordSectionEnglish.GOSPEL: "Gospel text.",
        }
    ]


@pytest.mark.unit()
def test_retrieve_reading_passages_for_date_vietnamese_multiple_masses(monkeypatch: pytest.MonkeyPatch) -> None:
    target_date = date(2026, 12, 24)
    morning_entry = _make_daily_reading(
        reading_date=target_date,
        first_text="Bài đọc 1 sáng.",
        psalm_refrain="Đáp sáng.",
        psalm_verses=["1. Câu sáng."],
        acclamation_text="Ha-lê-lui-a sáng.",
        gospel_text="Tin Mừng sáng.",
    )
    vigil_entry = _make_daily_reading(
        reading_date=target_date,
        title="LỄ GIÁNG SINH - Thánh lễ Vọng",
        first_text="Bài đọc 1 vọng.",
        psalm_refrain="Đáp vọng.",
        psalm_verses=["1. Câu vọng."],
        second_ref="Cv 13,16-17",
        second_text="Bài đọc 2 vọng.",
        acclamation_text="Ha-lê-lui-a vọng.",
        gospel_text="Tin Mừng vọng.",
    )

    monkeypatch.setattr(
        bible_reading_retrieval_service.vietnamese_catholic_readings_api,
        "fetch_vietnamese_daily_readings",
        lambda d: [morning_entry, vigil_entry] if d == target_date else [],
    )

    result = bible_reading_retrieval_service.retrieve_reading_passages_for_date(
        reading_date=target_date,
        bible_language=BibleLanguage.VIETNAMESE,
    )

    assert result == [
        {
            LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Bài đọc 1 sáng.",
            LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Đáp sáng.\n1. Câu sáng.",
            LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Ha-lê-lui-a sáng.",
            LiturgyOfTheWordSectionVietnamese.GOSPEL: "Tin Mừng sáng.",
        },
        {
            LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Bài đọc 1 vọng.",
            LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Đáp vọng.\n1. Câu vọng.",
            LiturgyOfTheWordSectionVietnamese.SECOND_READING: "Bài đọc 2 vọng.",
            LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Ha-lê-lui-a vọng.",
            LiturgyOfTheWordSectionVietnamese.GOSPEL: "Tin Mừng vọng.",
        },
    ]
