from datetime import date
from typing import List

import pytest

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.liturgy_of_the_word.bible_reading_retrieval import bible_reading_retrieval_service
from src.liturgy_of_the_word.bible_reading_retrieval.catholic_readings_models import (
    DailyReading,
    HolySaturdayAdditionalReadings,
)
from src.liturgy_of_the_word.liturgy_of_the_word_models import (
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
    additional_readings: HolySaturdayAdditionalReadings | None = None,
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
        additionalReadings=additional_readings,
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
            "title": "Saturday of the Third Week of Advent",
            "readings": {
                LiturgyOfTheWordSectionEnglish.FIRST_READING: "First reading text.",
                LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Refrain text.\nVerse 1.\nVerse 2.",
                LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Alleluia.",
                LiturgyOfTheWordSectionEnglish.GOSPEL: "Gospel text.",
            },
            "citations": {
                LiturgyOfTheWordSectionEnglish.FIRST_READING: "Gen 1:1",
                LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Ps 1:1",
                LiturgyOfTheWordSectionEnglish.GOSPEL: "Jn 1:1",
            },
            "psalm": {
                "refrain": "Refrain text.",
                "verses": ["Verse 1.", "Verse 2."],
            },
        }
    ]


@pytest.mark.unit()
def test_retrieve_reading_passages_for_date_vietnamese_multiple_masses(monkeypatch: pytest.MonkeyPatch) -> None:
    target_date = date(2026, 12, 24)
    morning_entry = _make_daily_reading(
        reading_date=target_date,
        title="Ngày 24 tháng 12 - Thánh lễ Ban Sáng",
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
            "title": "Ngày 24 tháng 12 - Thánh lễ Ban Sáng",
            "readings": {
                LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Bài đọc 1 sáng.",
                LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Đáp sáng.\n1. Câu sáng.",
                LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Ha-lê-lui-a sáng.",
                LiturgyOfTheWordSectionVietnamese.GOSPEL: "Tin Mừng sáng.",
            },
            "citations": {
                LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Gen 1:1",
                LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Ps 1:1",
                LiturgyOfTheWordSectionVietnamese.GOSPEL: "Jn 1:1",
            },
            "psalm": {
                "refrain": "Đáp sáng.",
                "verses": ["1. Câu sáng."],
            },
        },
        {
            "title": "LỄ GIÁNG SINH - Thánh lễ Vọng",
            "readings": {
                LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Bài đọc 1 vọng.",
                LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Đáp vọng.\n1. Câu vọng.",
                LiturgyOfTheWordSectionVietnamese.SECOND_READING: "Bài đọc 2 vọng.",
                LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Ha-lê-lui-a vọng.",
                LiturgyOfTheWordSectionVietnamese.GOSPEL: "Tin Mừng vọng.",
            },
            "citations": {
                LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Gen 1:1",
                LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Ps 1:1",
                LiturgyOfTheWordSectionVietnamese.SECOND_READING: "Cv 13,16-17",
                LiturgyOfTheWordSectionVietnamese.GOSPEL: "Jn 1:1",
            },
            "psalm": {
                "refrain": "Đáp vọng.",
                "verses": ["1. Câu vọng."],
            },
        },
    ]


@pytest.mark.unit()
def test_retrieve_reading_passages_for_date_holy_saturday_additional_readings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target_date = date(2026, 4, 4)
    additional = HolySaturdayAdditionalReadings(
        secondReadingResponsorialPsalmBibleReference="Ps 16",
        secondReadingResponsorialPsalmRefrain="Psalm 2 refrain.",
        secondReadingResponsorialPsalmVerses=["Psalm 2 verse."],
        thirdReadingBibleReference="Ex 14",
        thirdReadingText="Third reading text.",
        thirdReadingResponsorialPsalmBibleReference="Ex 15",
        thirdReadingResponsorialPsalmRefrain="Psalm 3 refrain.",
        thirdReadingResponsorialPsalmVerses=["Psalm 3 verse."],
        fourthReadingBibleReference="Is 54",
        fourthReadingText="Fourth reading text.",
        fourthReadingResponsorialPsalmBibleReference="Ps 30",
        fourthReadingResponsorialPsalmRefrain="Psalm 4 refrain.",
        fourthReadingResponsorialPsalmVerses=["Psalm 4 verse."],
        fifthReadingBibleReference="Is 55",
        fifthReadingText="Fifth reading text.",
        fifthReadingResponsorialPsalmBibleReference="Is 12",
        fifthReadingResponsorialPsalmRefrain="Psalm 5 refrain.",
        fifthReadingResponsorialPsalmVerses=["Psalm 5 verse."],
        sixthReadingBibleReference="Bar 3",
        sixthReadingText="Sixth reading text.",
        sixthReadingResponsorialPsalmBibleReference="Ps 19",
        sixthReadingResponsorialPsalmRefrain="Psalm 6 refrain.",
        sixthReadingResponsorialPsalmVerses=["Psalm 6 verse."],
        seventhReadingBibleReference="Ez 36",
        seventhReadingText="Seventh reading text.",
        seventhReadingResponsorialPsalmBibleReference="Ps 42",
        seventhReadingResponsorialPsalmRefrain="Psalm 7 refrain.",
        seventhReadingResponsorialPsalmVerses=["Psalm 7 verse."],
        epistleBibleReference="Rom 6",
        epistleText="Epistle text.",
    )
    vigil_entry = _make_daily_reading(
        reading_date=target_date,
        title="Holy Saturday At the Easter Vigil in the Holy Night of Easter",
        second_ref="Gen 22:1-18",
        second_text="Second reading text.",
        additional_readings=additional,
    )

    monkeypatch.setattr(
        bible_reading_retrieval_service.english_catholic_readings_api,
        "fetch_english_daily_readings",
        lambda d: [vigil_entry] if d == target_date else [],
    )

    result = bible_reading_retrieval_service.retrieve_reading_passages_for_date(
        reading_date=target_date,
        bible_language=BibleLanguage.ENGLISH,
    )

    assert result == [
        {
            "title": "Holy Saturday At the Easter Vigil in the Holy Night of Easter",
            "readings": {
                LiturgyOfTheWordSectionEnglish.FIRST_READING: "First reading text.",
                LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Refrain text.\nVerse 1.\nVerse 2.",
                LiturgyOfTheWordSectionEnglish.SECOND_READING: "Second reading text.",
                LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Alleluia.",
                LiturgyOfTheWordSectionEnglish.GOSPEL: "Gospel text.",
            },
            "citations": {
                LiturgyOfTheWordSectionEnglish.FIRST_READING: "Gen 1:1",
                LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Ps 1:1",
                LiturgyOfTheWordSectionEnglish.SECOND_READING: "Gen 22:1-18",
                LiturgyOfTheWordSectionEnglish.GOSPEL: "Jn 1:1",
            },
            "psalm": {
                "refrain": "Refrain text.",
                "verses": ["Verse 1.", "Verse 2."],
            },
            "additionalReadings": {
                LiturgyOfTheWordSectionEnglish.SECOND_RESPONSORIAL_PSALM: "Psalm 2 refrain.\nPsalm 2 verse.",
                LiturgyOfTheWordSectionEnglish.THIRD_READING: "Third reading text.",
                LiturgyOfTheWordSectionEnglish.THIRD_RESPONSORIAL_PSALM: "Psalm 3 refrain.\nPsalm 3 verse.",
                LiturgyOfTheWordSectionEnglish.FOURTH_READING: "Fourth reading text.",
                LiturgyOfTheWordSectionEnglish.FOURTH_RESPONSORIAL_PSALM: "Psalm 4 refrain.\nPsalm 4 verse.",
                LiturgyOfTheWordSectionEnglish.FIFTH_READING: "Fifth reading text.",
                LiturgyOfTheWordSectionEnglish.FIFTH_RESPONSORIAL_PSALM: "Psalm 5 refrain.\nPsalm 5 verse.",
                LiturgyOfTheWordSectionEnglish.SIXTH_READING: "Sixth reading text.",
                LiturgyOfTheWordSectionEnglish.SIXTH_RESPONSORIAL_PSALM: "Psalm 6 refrain.\nPsalm 6 verse.",
                LiturgyOfTheWordSectionEnglish.SEVENTH_READING: "Seventh reading text.",
                LiturgyOfTheWordSectionEnglish.SEVENTH_RESPONSORIAL_PSALM: "Psalm 7 refrain.\nPsalm 7 verse.",
                LiturgyOfTheWordSectionEnglish.EPISTLE: "Epistle text.",
            },
        }
    ]
