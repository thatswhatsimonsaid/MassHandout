import re
from datetime import date
from typing import Dict, List, Mapping, Optional, Tuple

from pydantic import BaseModel

_EN_REFRAIN_PATTERN = re.compile(r"^R\.\s*(?:\([^)]*\)\s*)?")
_VI_REFRAIN_PATTERN = re.compile(r"^(?:Đáp|Đ)\s*[:.]\s*", re.IGNORECASE)
_OR_MARKER_PATTERN = re.compile(r"^or:?$", re.IGNORECASE)
_HOLY_SATURDAY_ORDINALS: Tuple[str, ...] = ("third", "fourth", "fifth", "sixth", "seventh")


class HolySaturdayAdditionalReadings(BaseModel):
    secondReadingResponsorialPsalmBibleReference: str
    secondReadingResponsorialPsalmRefrain: str
    secondReadingResponsorialPsalmVerses: List[str]

    thirdReadingBibleReference: str
    thirdReadingText: str
    thirdReadingResponsorialPsalmBibleReference: str
    thirdReadingResponsorialPsalmRefrain: str
    thirdReadingResponsorialPsalmVerses: List[str]

    fourthReadingBibleReference: str
    fourthReadingText: str
    fourthReadingResponsorialPsalmBibleReference: str
    fourthReadingResponsorialPsalmRefrain: str
    fourthReadingResponsorialPsalmVerses: List[str]

    fifthReadingBibleReference: str
    fifthReadingText: str
    fifthReadingResponsorialPsalmBibleReference: str
    fifthReadingResponsorialPsalmRefrain: str
    fifthReadingResponsorialPsalmVerses: List[str]

    sixthReadingBibleReference: str
    sixthReadingText: str
    sixthReadingResponsorialPsalmBibleReference: str
    sixthReadingResponsorialPsalmRefrain: str
    sixthReadingResponsorialPsalmVerses: List[str]

    seventhReadingBibleReference: str
    seventhReadingText: str
    seventhReadingResponsorialPsalmBibleReference: str
    seventhReadingResponsorialPsalmRefrain: str
    seventhReadingResponsorialPsalmVerses: List[str]

    epistleBibleReference: str
    epistleText: str


class DailyReading(BaseModel):
    date: date
    title: str
    associatedLink: str

    firstReadingBibleReference: str
    firstReadingText: str
    responsorialPsalmBibleReference: str
    responsorialPsalmRefrain: str
    responsorialPsalmVerses: List[str]
    secondReadingBibleReference: Optional[str] = None
    secondReadingText: Optional[str] = None
    additionalReadings: Optional[HolySaturdayAdditionalReadings] = None
    gospelAcclamationBibleReference: Optional[str] = None
    gospelAcclamationText: str
    gospelReadingBibleReference: str
    gospelReadingText: str


def _as_str(value: object, default: str = "") -> str:
    if isinstance(value, str):
        return value
    return default


def _as_optional_str(value: object) -> Optional[str]:
    if isinstance(value, str):
        return value
    return None


def _as_mapping(value: object) -> Mapping[str, object]:
    if isinstance(value, Mapping):
        return value
    raise ValueError(f"Expected JSON object mapping, got {type(value).__name__}")


def _extract_psalm_refrain(psalm_text: str) -> str:
    for raw_line in psalm_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if _EN_REFRAIN_PATTERN.match(line) is not None:
            return _EN_REFRAIN_PATTERN.sub("", line, count=1).strip()
        if _VI_REFRAIN_PATTERN.match(line) is not None:
            return _VI_REFRAIN_PATTERN.sub("", line, count=1).strip()
    return ""


def _parse_psalm_verses(psalm_text: str) -> List[str]:
    lines = [line.strip() for line in psalm_text.splitlines() if line.strip()]
    if any(_EN_REFRAIN_PATTERN.match(line) is not None for line in lines):
        verses: List[str] = []
        current_verse_lines: List[str] = []
        has_just_seen_refrain = False

        for line in lines:
            if _EN_REFRAIN_PATTERN.match(line) is not None:
                if current_verse_lines:
                    verses.append(" ".join(current_verse_lines))
                    current_verse_lines = []
                has_just_seen_refrain = True
                continue
            if has_just_seen_refrain and _OR_MARKER_PATTERN.fullmatch(line) is not None:
                continue
            has_just_seen_refrain = False
            current_verse_lines.append(line)

        if current_verse_lines:
            verses.append(" ".join(current_verse_lines))
        return verses

    return [line for line in lines if _VI_REFRAIN_PATTERN.match(line) is None]


def _build_psalm_fields(raw_readings: Mapping[str, object], prefix: str) -> Tuple[str, str, List[str]]:
    reference = _as_str(raw_readings.get(prefix))
    psalm_text = _as_str(raw_readings.get(f"{prefix}Text"))
    refrain = _as_optional_str(raw_readings.get(f"{prefix}Refrain"))
    if refrain is None:
        refrain = _extract_psalm_refrain(psalm_text)
    verses = _parse_psalm_verses(psalm_text)
    return reference, refrain, verses


def _convert_additional_readings(raw_additional: Mapping[str, object]) -> HolySaturdayAdditionalReadings:
    second_ref, second_refrain, second_verses = _build_psalm_fields(raw_additional, "secondPsalm")
    fields: Dict[str, object] = {
        "secondReadingResponsorialPsalmBibleReference": second_ref,
        "secondReadingResponsorialPsalmRefrain": second_refrain,
        "secondReadingResponsorialPsalmVerses": second_verses,
        "epistleBibleReference": _as_str(raw_additional.get("epistle")),
        "epistleText": _as_str(raw_additional.get("epistleText")),
    }

    for ordinal in _HOLY_SATURDAY_ORDINALS:
        psalm_ref, psalm_refrain, psalm_verses = _build_psalm_fields(raw_additional, f"{ordinal}Psalm")
        fields[f"{ordinal}ReadingBibleReference"] = _as_str(raw_additional.get(f"{ordinal}Reading"))
        fields[f"{ordinal}ReadingText"] = _as_str(raw_additional.get(f"{ordinal}ReadingText"))
        fields[f"{ordinal}ReadingResponsorialPsalmBibleReference"] = psalm_ref
        fields[f"{ordinal}ReadingResponsorialPsalmRefrain"] = psalm_refrain
        fields[f"{ordinal}ReadingResponsorialPsalmVerses"] = psalm_verses

    return HolySaturdayAdditionalReadings.model_validate(fields)


def _convert_raw_json_to_daily_reading(
    raw_json: Mapping[str, object],
    readings_override: Optional[Mapping[str, object]] = None,
    title_override: Optional[str] = None,
) -> DailyReading:
    """Convert a raw English or Vietnamese daily reading JSON payload into a DailyReading."""
    raw_readings = readings_override if readings_override is not None else _as_mapping(raw_json.get("readings"))
    psalm_ref, psalm_refrain, psalm_verses = _build_psalm_fields(raw_readings, "psalm")

    raw_additional = raw_readings.get("additionalReadings")
    additional_readings = (
        _convert_additional_readings(_as_mapping(raw_additional)) if raw_additional is not None else None
    )

    associated_link = (
        _as_optional_str(raw_json.get("usccbLink"))
        or _as_optional_str(raw_json.get("sourceLink"))
        or _as_optional_str(raw_json.get("thanhlinhLink"))
        or ""
    )
    title = title_override if title_override is not None else _as_str(raw_json.get("title"))

    return DailyReading.model_validate(
        {
            "date": raw_json.get("date"),
            "title": title,
            "associatedLink": associated_link,
            "firstReadingBibleReference": _as_str(raw_readings.get("firstReading")),
            "firstReadingText": _as_str(raw_readings.get("firstReadingText")),
            "responsorialPsalmBibleReference": psalm_ref,
            "responsorialPsalmRefrain": psalm_refrain,
            "responsorialPsalmVerses": psalm_verses,
            "secondReadingBibleReference": _as_optional_str(raw_readings.get("secondReading")),
            "secondReadingText": _as_optional_str(raw_readings.get("secondReadingText")),
            "additionalReadings": additional_readings,
            "gospelAcclamationBibleReference": _as_optional_str(raw_readings.get("gospelAcclamation")),
            "gospelAcclamationText": _as_str(raw_readings.get("gospelAcclamationText")),
            "gospelReadingBibleReference": _as_str(raw_readings.get("gospel")),
            "gospelReadingText": _as_str(raw_readings.get("gospelText")),
        }
    )


def convert_raw_json_to_daily_readings(raw_json: Mapping[str, object]) -> List[DailyReading]:
    """Convert a raw daily reading JSON payload (including any additionalMasses) into DailyReading items."""
    readings_list: List[DailyReading] = [_convert_raw_json_to_daily_reading(raw_json)]
    raw_additional_masses = raw_json.get("additionalMasses")
    if isinstance(raw_additional_masses, list):
        for raw_mass in raw_additional_masses:
            mass_mapping = _as_mapping(raw_mass)
            mass_readings = _as_mapping(mass_mapping.get("readings"))
            mass_name = _as_optional_str(mass_mapping.get("name"))
            readings_list.append(
                _convert_raw_json_to_daily_reading(
                    raw_json,
                    readings_override=mass_readings,
                    title_override=mass_name,
                )
            )
    return readings_list
