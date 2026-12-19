import json
from datetime import date
from typing import Dict, List, Type, Union

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.bible_reading_retrieval.catholic_readings_models import DailyReading
from src.bible_reading_retrieval.english import english_catholic_readings_api
from src.bible_reading_retrieval.liturgy_of_the_word_section import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)
from src.bible_reading_retrieval.vietnamese import vietnamese_catholic_readings_api

LiturgyOfTheWordSection = Union[LiturgyOfTheWordSectionEnglish, LiturgyOfTheWordSectionVietnamese]


def _format_psalm_passage(entry: DailyReading) -> str:
    parts: List[str] = []
    if entry.responsorialPsalmRefrain:
        parts.append(entry.responsorialPsalmRefrain)
    parts.extend(entry.responsorialPsalmVerses)
    return "\n".join(parts)


def _build_sections_for_reading(
    entry: DailyReading,
    section_enum: Union[Type[LiturgyOfTheWordSectionEnglish], Type[LiturgyOfTheWordSectionVietnamese]],
) -> Dict[LiturgyOfTheWordSection, str]:
    sections: Dict[LiturgyOfTheWordSection, str] = {
        section_enum.FIRST_READING: entry.firstReadingText,
        section_enum.RESPONSORIAL_PSALM: _format_psalm_passage(entry),
    }
    if entry.secondReadingText is not None:
        sections[section_enum.SECOND_READING] = entry.secondReadingText
    sections[section_enum.GOSPEL_ACCLAMATION] = entry.gospelAcclamationText
    sections[section_enum.GOSPEL] = entry.gospelReadingText
    return sections


def retrieve_reading_passages_for_date(
    reading_date: date,
    bible_language: BibleLanguage = BibleLanguage.ENGLISH,
) -> List[Dict[LiturgyOfTheWordSection, str]]:
    """Fetch daily Mass readings for the given date and map each Mass into Liturgy of the Word sections."""
    if bible_language == BibleLanguage.ENGLISH:
        reading_entries = english_catholic_readings_api.fetch_english_daily_readings(reading_date)
        section_enum: Union[Type[LiturgyOfTheWordSectionEnglish], Type[LiturgyOfTheWordSectionVietnamese]] = (
            LiturgyOfTheWordSectionEnglish
        )
    else:
        reading_entries = vietnamese_catholic_readings_api.fetch_vietnamese_daily_readings(reading_date)
        section_enum = LiturgyOfTheWordSectionVietnamese

    return [_build_sections_for_reading(entry, section_enum) for entry in reading_entries]


if __name__ == "__main__":
    desired_date = date(year=2026, month=12, day=24)
    for language in (BibleLanguage.ENGLISH, BibleLanguage.VIETNAMESE):
        passages = retrieve_reading_passages_for_date(reading_date=desired_date, bible_language=language)
        print(f"=== {language.value.upper()} ({desired_date}) - {len(passages)} Mass(es) ===")
        serializable = [{section.value: text for section, text in mass.items()} for mass in passages]
        print(json.dumps(serializable, indent=2, ensure_ascii=False))
