import argparse
import sys
from datetime import date
from typing import List, Optional

from pydantic import BaseModel

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.liturgy_of_the_word.bible_reading_retrieval.bible_reading_retrieval_service import (
    MassReadingPassages,
    retrieve_reading_passages_for_date,
)
from src.liturgy_of_the_word.ordo.liturgical_calendar_api import LiturgicalCalendarAPIWrapper


class LiturgyOfTheWordContent(BaseModel):
    """Bilingual Liturgy of the Word readings and Ordo celebrations for a specific date."""

    reading_date: date
    celebrations: List[str]
    english_passages: List[MassReadingPassages]
    vietnamese_passages: List[MassReadingPassages]


def _parse_named_cli_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    today = date.today()

    parser = argparse.ArgumentParser(
        description="Fetch Catholic Liturgy of the Word information for a specified date - daily readings and Liturgical Calendar (Ordo) info."
    )
    parser.add_argument("-d", "--day", type=int, default=today.day, help="Day of the month (default: today)")
    parser.add_argument("-m", "--month", type=int, default=today.month, help="Month of the year (default: today)")
    parser.add_argument("-y", "--year", type=int, default=today.year, help="Four-digit year (default: today)")

    return parser.parse_args(argv)


def generate_liturgy_of_the_word_section_content(day: int, month: int, year: int) -> LiturgyOfTheWordContent:
    """Fetch bilingual daily readings and Ordo celebrations for the given date."""
    desired_date = date(month=month, day=day, year=year)
    english_passages = retrieve_reading_passages_for_date(
        reading_date=desired_date,
        bible_language=BibleLanguage.ENGLISH,
    )

    lit_cal_api = LiturgicalCalendarAPIWrapper(year=year)
    catholic_daily_ordo_liturgical_calendar_info = lit_cal_api.get_daily_ordo_liturgical_calendar_info(
        target_date=desired_date
    )

    celebrations_for_day = [
        str(entry["name"]) for entry in catholic_daily_ordo_liturgical_calendar_info if entry.get("name") is not None
    ]
    print()
    if celebrations_for_day:
        print(f"Today [Date: {desired_date.strftime('%m/%d/%Y')}]: We celebrate {celebrations_for_day[0]}")
        if len(celebrations_for_day) > 1:
            bulleted_list = "\n- " + "\n- ".join(celebrations_for_day[1:])
            print(f"Additionally we also celebrate the following celebrations today: {bulleted_list}")
    else:
        print(f"Today [Date: {desired_date.strftime('%m/%d/%Y')}]: No liturgical celebrations found.")
    print()

    vietnamese_passages = retrieve_reading_passages_for_date(
        reading_date=desired_date,
        bible_language=BibleLanguage.VIETNAMESE,
    )

    print(english_passages)
    print("Length of English Entry(ies):", len(english_passages))
    print(vietnamese_passages)
    print("Length of Vietnamese Entry(ies):", len(vietnamese_passages))

    return LiturgyOfTheWordContent(
        reading_date=desired_date,
        celebrations=celebrations_for_day,
        english_passages=english_passages,
        vietnamese_passages=vietnamese_passages,
    )


if __name__ == "__main__":
    print("ARGS:", sys.argv)
    print(len(sys.argv))

    cli_args = _parse_named_cli_args()
    generate_liturgy_of_the_word_section_content(day=cli_args.day, month=cli_args.month, year=cli_args.year)
