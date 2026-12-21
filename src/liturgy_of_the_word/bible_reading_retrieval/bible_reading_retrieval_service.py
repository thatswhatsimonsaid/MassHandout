import json
from datetime import date
from typing import Dict, List, NotRequired, Sequence, Tuple, Type, TypedDict, Union

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.liturgy_of_the_word.bible_reading_retrieval.catholic_readings_models import (
    DailyReading,
    HolySaturdayAdditionalReadings,
)
from src.liturgy_of_the_word.bible_reading_retrieval.english import english_catholic_readings_api
from src.liturgy_of_the_word.bible_reading_retrieval.vietnamese import vietnamese_catholic_readings_api
from src.liturgy_of_the_word.liturgy_of_the_word_models import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)

LiturgyOfTheWordSection = Union[LiturgyOfTheWordSectionEnglish, LiturgyOfTheWordSectionVietnamese]
LiturgyOfTheWordSectionEnum = Union[Type[LiturgyOfTheWordSectionEnglish], Type[LiturgyOfTheWordSectionVietnamese]]

_ADDITIONAL_READING_ORDINALS: Tuple[str, ...] = ("third", "fourth", "fifth", "sixth", "seventh")


class PsalmPassage(TypedDict):
    refrain: str
    verses: List[str]


class MassReadingPassages(TypedDict):
    title: str
    readings: Dict[LiturgyOfTheWordSection, str]
    citations: Dict[LiturgyOfTheWordSection, str]
    psalm: PsalmPassage
    additionalReadings: NotRequired[Dict[LiturgyOfTheWordSection, str]]


def _format_psalm_passage(refrain: str, verses: Sequence[str]) -> str:
    parts: List[str] = []
    if refrain:
        parts.append(refrain)
    parts.extend(verses)
    return "\n".join(parts)


def _build_sections_for_reading(
    entry: DailyReading,
    section_enum: LiturgyOfTheWordSectionEnum,
) -> Dict[LiturgyOfTheWordSection, str]:
    sections: Dict[LiturgyOfTheWordSection, str] = {
        section_enum.FIRST_READING: entry.firstReadingText,
        section_enum.RESPONSORIAL_PSALM: _format_psalm_passage(
            entry.responsorialPsalmRefrain,
            entry.responsorialPsalmVerses,
        ),
    }
    if entry.secondReadingText is not None:
        sections[section_enum.SECOND_READING] = entry.secondReadingText
    sections[section_enum.GOSPEL_ACCLAMATION] = entry.gospelAcclamationText
    sections[section_enum.GOSPEL] = entry.gospelReadingText
    return sections


def _build_citations_for_reading(
    entry: DailyReading,
    section_enum: LiturgyOfTheWordSectionEnum,
) -> Dict[LiturgyOfTheWordSection, str]:
    citations: Dict[LiturgyOfTheWordSection, str] = {
        section_enum.FIRST_READING: entry.firstReadingBibleReference,
        section_enum.RESPONSORIAL_PSALM: entry.responsorialPsalmBibleReference,
        section_enum.GOSPEL: entry.gospelReadingBibleReference,
    }
    if entry.secondReadingBibleReference is not None:
        citations[section_enum.SECOND_READING] = entry.secondReadingBibleReference
    if entry.gospelAcclamationBibleReference is not None:
        citations[section_enum.GOSPEL_ACCLAMATION] = entry.gospelAcclamationBibleReference
    return citations


def _build_additional_reading_sections(
    additional: HolySaturdayAdditionalReadings,
    section_enum: LiturgyOfTheWordSectionEnum,
) -> Dict[LiturgyOfTheWordSection, str]:
    sections: Dict[LiturgyOfTheWordSection, str] = {
        section_enum.SECOND_RESPONSORIAL_PSALM: _format_psalm_passage(
            additional.secondReadingResponsorialPsalmRefrain,
            additional.secondReadingResponsorialPsalmVerses,
        )
    }

    for ordinal in _ADDITIONAL_READING_ORDINALS:
        reading_key: LiturgyOfTheWordSection = section_enum[f"{ordinal.upper()}_READING"]
        psalm_key: LiturgyOfTheWordSection = section_enum[f"{ordinal.upper()}_RESPONSORIAL_PSALM"]
        sections[reading_key] = str(getattr(additional, f"{ordinal}ReadingText"))
        sections[psalm_key] = _format_psalm_passage(
            str(getattr(additional, f"{ordinal}ReadingResponsorialPsalmRefrain")),
            list(getattr(additional, f"{ordinal}ReadingResponsorialPsalmVerses")),
        )

    sections[section_enum.EPISTLE] = additional.epistleText
    return sections


def retrieve_reading_passages_for_date(
    reading_date: date,
    bible_language: BibleLanguage = BibleLanguage.ENGLISH,
) -> List[MassReadingPassages]:
    """Fetch daily Mass readings for the given date and map each Mass into a titled section dictionary."""
    if bible_language == BibleLanguage.ENGLISH:
        reading_entries = english_catholic_readings_api.fetch_english_daily_readings(reading_date)
        section_enum: LiturgyOfTheWordSectionEnum = LiturgyOfTheWordSectionEnglish
    else:
        reading_entries = vietnamese_catholic_readings_api.fetch_vietnamese_daily_readings(reading_date)
        section_enum = LiturgyOfTheWordSectionVietnamese

    results: List[MassReadingPassages] = []
    for entry in reading_entries:
        mass_passages: MassReadingPassages = {
            "title": entry.title,
            "readings": _build_sections_for_reading(entry, section_enum),
            "citations": _build_citations_for_reading(entry, section_enum),
            "psalm": {
                "refrain": entry.responsorialPsalmRefrain,
                "verses": list(entry.responsorialPsalmVerses),
            },
        }
        if entry.additionalReadings is not None:
            mass_passages["additionalReadings"] = _build_additional_reading_sections(
                entry.additionalReadings,
                section_enum,
            )
        results.append(mass_passages)
    return results


if __name__ == "__main__":
    desired_date = date(year=2026, month=12, day=24)
    for language in (BibleLanguage.ENGLISH, BibleLanguage.VIETNAMESE):
        passages = retrieve_reading_passages_for_date(reading_date=desired_date, bible_language=language)
        print(f"=== {language.value.upper()} ({desired_date}) - {len(passages)} Mass(es) ===")
        serializable = [
            {
                "title": mass["title"],
                "readings": {section.value: text for section, text in mass["readings"].items()},
                **(
                    {
                        "additionalReadings": {
                            section.value: text for section, text in mass["additionalReadings"].items()
                        }
                    }
                    if "additionalReadings" in mass
                    else {}
                ),
            }
            for mass in passages
        ]
        print(json.dumps(serializable, indent=2, ensure_ascii=False))
