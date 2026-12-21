from datetime import date
from typing import Dict, List, Optional

import requests


# GitHub Repository (External Dependency): https://github.com/Liturgical-Calendar/LiturgicalCalendarAPI
# OpenAPI Specification: https://litcal.johnromanodorazio.com/dist/
# Frontend Website (for Testing): https://litcal.johnromanodorazio.com/
class LiturgicalCalendarAPIWrapper:
    __year: int
    __yearly_cache: Dict[int, List[Dict[str, object]]]

    def __init__(self, year: int):
        self.__year = year
        self.__yearly_cache = {}

    def get_year(self) -> int:
        return self.__year

    def get_yearly_ordo_liturgical_calendar_info(self, year: Optional[int] = None) -> List[Dict[str, object]]:
        requested_year = year if year is not None else self.__year
        if requested_year in self.__yearly_cache:
            return self.__yearly_cache[requested_year]

        req_headers = {"accept": "application/json", "Accept-Language": "en-US"}
        lit_cal_url = f"https://litcal.johnromanodorazio.com:443/api/v5/calendar/{requested_year}?year_type=CIVIL"
        res = requests.get(lit_cal_url, headers=req_headers, timeout=10)
        res.raise_for_status()
        lit_cal_all_data = dict(res.json())

        raw_entries = lit_cal_all_data.get("litcal", [])
        litcal_yearly_info = [dict(entry) for entry in raw_entries if isinstance(entry, dict)]
        self.__yearly_cache[requested_year] = litcal_yearly_info
        return litcal_yearly_info

    def _filter_litcal_entries_by_date(
        self, litcal_yearly_info: List[Dict[str, object]], target_date: date
    ) -> List[Dict[str, object]]:
        return [
            entry
            for entry in litcal_yearly_info
            if entry.get("month") == target_date.month
            and entry.get("day") == target_date.day
            and entry.get("year") == target_date.year
        ]

    def get_daily_ordo_liturgical_calendar_info(self, target_date: date) -> List[Dict[str, object]]:
        litcal_yearly_info = self.get_yearly_ordo_liturgical_calendar_info(target_date.year)
        return self._filter_litcal_entries_by_date(litcal_yearly_info, target_date)
