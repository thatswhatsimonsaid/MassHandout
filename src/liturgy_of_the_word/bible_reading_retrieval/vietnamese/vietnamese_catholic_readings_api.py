from dataclasses import dataclass
from datetime import date
from typing import List, Mapping

import requests

from src.liturgy_of_the_word.bible_reading_retrieval.catholic_readings_models import (
    DailyReading,
    convert_raw_json_to_daily_readings,
)


@dataclass
class CONSTANTS:
    VIETNAMESE_READINGS_BASE_URL = "https://andrewtran03.github.io/catholic-readings-vietnamese-api/readings"
    REQUEST_TIMEOUT_SECONDS = 30


def _fetch_vietnamese_readings_json(reading_date: date) -> Mapping[str, object]:
    url = f"{CONSTANTS.VIETNAMESE_READINGS_BASE_URL}/{reading_date.year}/{reading_date.month:02d}-{reading_date.day:02d}.json"
    res = requests.get(url, timeout=CONSTANTS.REQUEST_TIMEOUT_SECONDS)
    res.raise_for_status()
    return dict(res.json())


def _parse_vietnamese_daily_readings(raw_json: Mapping[str, object]) -> List[DailyReading]:
    """Convert raw catholic-readings-vietnamese-api JSON (including additionalMasses) into DailyReading items."""
    return convert_raw_json_to_daily_readings(raw_json)


def fetch_vietnamese_daily_readings(reading_date: date) -> List[DailyReading]:
    """Fetch and parse all Vietnamese daily Mass readings (including additionalMasses) for the given date."""
    return _parse_vietnamese_daily_readings(_fetch_vietnamese_readings_json(reading_date))
