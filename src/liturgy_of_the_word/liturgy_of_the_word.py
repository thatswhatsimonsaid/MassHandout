import argparse
import sys
from datetime import date
from typing import List, Optional

from src.bible_generate_json.bible_dataset_service import BibleLanguage
from src.liturgy_of_the_word.bible_reading_retrieval.bible_reading_retrieval_service import (
    retrieve_reading_passages_for_date,
)
from src.liturgy_of_the_word.ordo.liturgical_calendar_api import LiturgicalCalendarAPIWrapper


def _parse_named_cli_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    today = date.today()

    parser = argparse.ArgumentParser(
        description="Fetch Catholic Liturgy of the Word information for a specified date - daily readings and Liturgical Calendar (Ordo) info."
    )
    parser.add_argument("-d", "--day", type=int, default=today.day, help="Day of the month (default: today)")
    parser.add_argument("-m", "--month", type=int, default=today.month, help="Month of the year (default: today)")
    parser.add_argument("-y", "--year", type=int, default=today.year, help="Four-digit year (default: today)")

    return parser.parse_args(argv)


def main(day: int, month: int, year: int):
    desired_date = date(month=month, day=day, year=year)
    catholic_english_daily_reading_references = retrieve_reading_passages_for_date(
        reading_date=desired_date,
        bible_language=BibleLanguage.ENGLISH,
    )

    lit_cal_api = LiturgicalCalendarAPIWrapper(year=year)
    # catholic_yearly_ordo_liturgical_calendar_info = lit_cal_api.get_yearly_ordo_liturgical_calendar_info()
    catholic_daily_ordo_liturgical_calendar_info = lit_cal_api.get_daily_ordo_liturgical_calendar_info(
        target_date=desired_date
    )

    celebrations_for_day = list(map(lambda entry: str(entry.get("name")), catholic_daily_ordo_liturgical_calendar_info))
    print()
    print(f"Today [Date: {date(year, month, day).strftime('%m/%d/%Y')}]: We celebrate {celebrations_for_day[0]}")
    if len(celebrations_for_day) > 1:
        bulleted_list = "\n- " + "\n- ".join(celebrations_for_day[1:])
        print(f"Additionally we also celebrate the following celebrations today: {bulleted_list}")
    print()

    catholic_vietnamese_daily_reading_references = retrieve_reading_passages_for_date(
        reading_date=desired_date,
        bible_language=BibleLanguage.VIETNAMESE,
    )

    print(catholic_english_daily_reading_references)
    print("Length of English Entry(ies):", len(catholic_english_daily_reading_references))
    print(catholic_vietnamese_daily_reading_references)
    print("Length of Vietnamese Entry(ies):", len(catholic_vietnamese_daily_reading_references))


if __name__ == "__main__":
    print("ARGS:", sys.argv)
    print(len(sys.argv))

    cli_args = _parse_named_cli_args()
    main(day=cli_args.day, month=cli_args.month, year=cli_args.year)
