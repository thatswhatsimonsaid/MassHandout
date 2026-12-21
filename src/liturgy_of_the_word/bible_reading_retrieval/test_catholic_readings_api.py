from datetime import date
from typing import Dict, List

import pytest

from src.liturgy_of_the_word.bible_reading_retrieval.catholic_readings_models import (
    DailyReading,
    HolySaturdayAdditionalReadings,
)
from src.liturgy_of_the_word.bible_reading_retrieval.english import english_catholic_readings_api
from src.liturgy_of_the_word.bible_reading_retrieval.vietnamese import vietnamese_catholic_readings_api


class _DummyResponse:
    def __init__(self, payload: Dict[str, object]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> Dict[str, object]:
        return self._payload


def _build_holy_saturday_additional_readings_payload() -> Dict[str, object]:
    return {
        "secondPsalm": "Psalm 16:5, 8, 9-10, 11",
        "secondPsalmRefrain": "You are my inheritance, O Lord.",
        "secondPsalmText": (
            "R. (1) You are my inheritance, O Lord.\n"
            "O LORD, my allotted portion and my cup,\n"
            "you it is who hold fast my lot.\n"
            "R. You are my inheritance, O Lord.\n"
            "Therefore my heart is glad."
        ),
        "thirdReading": "Exodus 14:15—15:1",
        "thirdReadingText": "The LORD said to Moses...",
        "thirdPsalm": "Exodus 15:1-2, 3-4",
        "thirdPsalmRefrain": "Let us sing to the Lord.",
        "thirdPsalmText": "R. (1b) Let us sing to the Lord.\nI will sing to the LORD.",
        "fourthReading": "Isaiah 54:5-14",
        "fourthReadingText": "The One who has become your husband...",
        "fourthPsalm": "Psalm 30:2, 4, 5-6",
        "fourthPsalmRefrain": "I will praise you, Lord.",
        "fourthPsalmText": "R. (2a) I will praise you, Lord.\nI will extol you, O LORD.",
        "fifthReading": "Isaiah 55:1-11",
        "fifthReadingText": "Thus says the LORD: All you who are thirsty...",
        "fifthPsalm": "Isaiah 12:2-3, 4, 5-6",
        "fifthPsalmRefrain": "You will draw water joyfully.",
        "fifthPsalmText": "R. (3) You will draw water joyfully.\nGod indeed is my savior.",
        "sixthReading": "Baruch 3:9-15, 32-4:4",
        "sixthReadingText": "Hear, O Israel...",
        "sixthPsalm": "Psalm 19:8, 9, 10, 11",
        "sixthPsalmRefrain": "Lord, you have the words.",
        "sixthPsalmText": "R. Lord, you have the words.\nThe law of the LORD is perfect.",
        "seventhReading": "Ezekiel 36:16-17a, 18-28",
        "seventhReadingText": "The word of the LORD came to me...",
        "seventhPsalm": "Psalm 42:3, 5; 43:3, 4",
        "seventhPsalmRefrain": "My soul longs for you, my God.",
        "seventhPsalmText": "R. (42:2) My soul longs for you, my God.\nAthirst is my soul for God.",
        "epistle": "Romans 6:3-11",
        "epistleText": "Brothers and sisters...",
    }


@pytest.mark.unit()
def test_convert_raw_english_json_regular_day() -> None:
    raw_json: Dict[str, object] = {
        "date": "2026-12-19",
        "monthDay": "12/19",
        "season": "Advent",
        "source": "usccb",
        "title": "Saturday of the Third Week of Advent",
        "lectionary": "195",
        "readings": {
            "firstReading": "Judges 13:2-7, 24-25a",
            "firstReadingText": "There was a certain man from Zorah.",
            "psalm": "Psalm 71:3-4a, 5-6ab, 16-17",
            "psalmRefrain": "My mouth shall be filled with your praise!",
            "psalmText": (
                "R. (see 8) My mouth shall be filled with your praise!\n"
                "Be my rock of refuge,\n"
                "a stronghold to give me safety.\n"
                "R. My mouth shall be filled with your praise!\n"
                "For you are my hope, O LORD;\n"
                "my trust, O God, from my youth."
            ),
            "gospelAcclamationText": "R. Alleluia, alleluia.",
            "gospel": "Luke 1:5-25",
            "gospelText": "In the days of Herod...",
        },
        "sourceLink": "https://bible.usccb.org/bible/readings/121926.cfm",
    }

    readings = english_catholic_readings_api._parse_english_daily_readings(raw_json)
    assert len(readings) == 1
    reading = readings[0]
    assert isinstance(reading, DailyReading)
    assert reading.date == date(2026, 12, 19)
    assert reading.title == "Saturday of the Third Week of Advent"
    assert reading.associatedLink == "https://bible.usccb.org/bible/readings/121926.cfm"
    assert reading.firstReadingBibleReference == "Judges 13:2-7, 24-25a"
    assert reading.firstReadingText == "There was a certain man from Zorah."
    assert reading.responsorialPsalmBibleReference == "Psalm 71:3-4a, 5-6ab, 16-17"
    assert reading.responsorialPsalmRefrain == "My mouth shall be filled with your praise!"
    assert reading.responsorialPsalmVerses == [
        "Be my rock of refuge, a stronghold to give me safety.",
        "For you are my hope, O LORD; my trust, O God, from my youth.",
    ]
    assert reading.secondReadingBibleReference is None
    assert reading.secondReadingText is None
    assert reading.additionalReadings is None
    assert reading.gospelAcclamationBibleReference is None
    assert reading.gospelAcclamationText == "R. Alleluia, alleluia."
    assert reading.gospelReadingBibleReference == "Luke 1:5-25"
    assert reading.gospelReadingText == "In the days of Herod..."


@pytest.mark.unit()
def test_convert_raw_english_json_refrain_fallback_without_space() -> None:
    raw_json: Dict[str, object] = {
        "date": "2025-02-24",
        "title": "Monday of the Seventh Week in Ordinary Time",
        "sourceLink": "https://bible.usccb.org/bible/readings/022425.cfm",
        "readings": {
            "firstReading": "Sirach 1:1-10",
            "firstReadingText": "All wisdom comes from the LORD.",
            "psalm": "Psalm 93:1ab, 1cd-2, 5",
            "psalmText": (
                "R.(1a) The Lord is king; he is robed in majesty.\n"
                "The LORD is king, in splendor robed.\n"
                "R.The Lord is king; he is robed in majesty.\n"
                "And he has made the world firm."
            ),
            "gospelAcclamation": "2 Timothy 1:10",
            "gospelAcclamationText": "R. Alleluia, alleluia.",
            "gospel": "Mark 9:14-29",
            "gospelText": "As Jesus came down from the mountain...",
        },
    }

    readings = english_catholic_readings_api._parse_english_daily_readings(raw_json)
    assert len(readings) == 1
    reading = readings[0]
    assert reading.responsorialPsalmRefrain == "The Lord is king; he is robed in majesty."
    assert reading.responsorialPsalmVerses == [
        "The LORD is king, in splendor robed.",
        "And he has made the world firm.",
    ]
    assert reading.gospelAcclamationBibleReference == "2 Timothy 1:10"


@pytest.mark.unit()
def test_convert_raw_english_json_holy_saturday() -> None:
    raw_json: Dict[str, object] = {
        "date": "2026-04-04",
        "title": "Holy Saturday At the Easter Vigil in the Holy Night of Easter",
        "sourceLink": "https://bible.usccb.org/bible/readings/040426.cfm",
        "readings": {
            "firstReading": "Genesis 1:1—2:2",
            "firstReadingText": "In the beginning...",
            "psalm": "Psalm 104:1-2",
            "psalmRefrain": "Lord, send out your Spirit.",
            "psalmText": "R. (30) Lord, send out your Spirit.\nBless the LORD, O my soul!",
            "secondReading": "Genesis 22:1-18",
            "secondReadingText": "God put Abraham to the test.",
            "additionalReadings": _build_holy_saturday_additional_readings_payload(),
            "gospelAcclamation": "Psalm 118:1-2",
            "gospelAcclamationText": "R. Alleluia, alleluia, alleluia.",
            "gospel": "Matthew 28:1-10",
            "gospelText": "After the sabbath...",
        },
    }

    readings = english_catholic_readings_api._parse_english_daily_readings(raw_json)
    assert len(readings) == 1
    reading = readings[0]
    assert reading.secondReadingBibleReference == "Genesis 22:1-18"
    assert reading.secondReadingText == "God put Abraham to the test."
    assert isinstance(reading.additionalReadings, HolySaturdayAdditionalReadings)
    additional = reading.additionalReadings
    assert additional.secondReadingResponsorialPsalmBibleReference == "Psalm 16:5, 8, 9-10, 11"
    assert additional.secondReadingResponsorialPsalmRefrain == "You are my inheritance, O Lord."
    assert additional.secondReadingResponsorialPsalmVerses == [
        "O LORD, my allotted portion and my cup, you it is who hold fast my lot.",
        "Therefore my heart is glad.",
    ]
    assert additional.thirdReadingBibleReference == "Exodus 14:15—15:1"
    assert additional.fourthReadingBibleReference == "Isaiah 54:5-14"
    assert additional.fifthReadingBibleReference == "Isaiah 55:1-11"
    assert additional.sixthReadingBibleReference == "Baruch 3:9-15, 32-4:4"
    assert additional.seventhReadingBibleReference == "Ezekiel 36:16-17a, 18-28"
    assert additional.epistleBibleReference == "Romans 6:3-11"
    assert additional.epistleText == "Brothers and sisters..."


@pytest.mark.unit()
def test_convert_raw_vietnamese_json_regular_and_additional_masses() -> None:
    raw_json: Dict[str, object] = {
        "date": "2026-12-24",
        "monthDay": "12/24",
        "season": "Advent",
        "source": "ktcgkpv",
        "readings": {
            "firstReading": "2 Sm 7,1-5.8b-12.14a.16",
            "firstReadingText": "Vương quyền của Đa-vít...",
            "psalm": "Tv 88,2-3.4-5.27 và 29",
            "psalmRefrain": "Lạy Chúa, tình thương Chúa, đời đời con ca tụng.",
            "psalmText": (
                "Đáp: Lạy Chúa, tình thương Chúa, đời đời con ca tụng.\n"
                "1. Tình thương Chúa, đời đời con ca tụng.\n"
                "2. Xưa Chúa phán."
            ),
            "gospelAcclamationText": "Ha-lê-lui-a.",
            "gospel": "Lc 1,67-79",
            "gospelText": "Chúc tụng Đức Chúa...",
        },
        "sourceLink": "https://ktcgkpv.org/readings/mass-reading",
        "thanhlinhLink": "https://thanhlinh.net/loi-chua-725",
        "additionalMasses": [
            {
                "name": "LỄ GIÁNG SINH - Thánh lễ Vọng",
                "readings": {
                    "firstReading": "Is 62,1-5",
                    "firstReadingText": "Ngươi sẽ được Đức Chúa đem lòng sủng ái.",
                    "psalm": "Tv 88,4-5.16-17",
                    "psalmRefrain": "Lạy Chúa, tình thương Chúa.",
                    "psalmText": "Đáp: Lạy Chúa, tình thương Chúa.\n1. Xưa Chúa phán.",
                    "secondReading": "Cv 13,16-17.22-25",
                    "secondReadingText": "Thánh Phao-lô làm chứng...",
                    "gospelAcclamationText": "Ha-lê-lui-a.",
                    "gospel": "Mt 1,1-25",
                    "gospelText": "Gia phả Đức Giê-su Ki-tô.",
                },
            }
        ],
    }

    readings = vietnamese_catholic_readings_api._parse_vietnamese_daily_readings(raw_json)
    assert len(readings) == 2

    morning_mass, vigil_mass = readings
    assert morning_mass.date == date(2026, 12, 24)
    assert morning_mass.title == ""
    assert morning_mass.associatedLink == "https://ktcgkpv.org/readings/mass-reading"
    assert morning_mass.responsorialPsalmVerses == [
        "1. Tình thương Chúa, đời đời con ca tụng.",
        "2. Xưa Chúa phán.",
    ]
    assert morning_mass.secondReadingBibleReference is None

    assert vigil_mass.title == "LỄ GIÁNG SINH - Thánh lễ Vọng"
    assert vigil_mass.secondReadingBibleReference == "Cv 13,16-17.22-25"
    assert vigil_mass.secondReadingText == "Thánh Phao-lô làm chứng..."
    assert vigil_mass.responsorialPsalmVerses == ["1. Xưa Chúa phán."]


@pytest.mark.unit()
def test_convert_raw_vietnamese_json_holy_saturday() -> None:
    raw_json: Dict[str, object] = {
        "date": "2026-04-04",
        "sourceLink": "https://thanhlinh.net/loi-chua-461",
        "readings": {
            "firstReading": "St 1, 1 – 2, 2",
            "firstReadingText": "Từ nguyên thuỷ...",
            "psalm": "Tv 32, 4-5",
            "psalmRefrain": "Địa cầu đầy ân sủng Chúa",
            "psalmText": "Đáp: Địa cầu đầy ân sủng Chúa\n1. Vì lời Chúa là lời chân chính.",
            "secondReading": "St 22, 1-18",
            "secondReadingText": "Trong những ngày ấy...",
            "additionalReadings": {
                "secondPsalm": "Tv 15, 5",
                "secondPsalmRefrain": "Lạy Chúa, xin bảo toàn con",
                "secondPsalmText": "Đáp: Lạy Chúa, xin bảo toàn con\n1. Chúa là phần gia nghiệp.",
                "thirdReading": "Xh 14, 15 – 15, 1",
                "thirdReadingText": "Trong những ngày ấy...",
                "thirdPsalm": "Xh 15, 1-2",
                "thirdPsalmRefrain": "Tôi sẽ ca tụng Chúa",
                "thirdPsalmText": "Đáp: Tôi sẽ ca tụng Chúa\n1. Tôi sẽ ca tụng Chúa.",
                "fourthReading": "Is 54, 5-14",
                "fourthReadingText": "Đấng đã tạo thành ngươi...",
                "fourthPsalm": "Tv 29, 2",
                "fourthPsalmRefrain": "Lạy Chúa, con ca tụng Chúa",
                "fourthPsalmText": "Đáp: Lạy Chúa, con ca tụng Chúa\n1. Lạy Chúa...",
                "fifthReading": "Is 55, 1-11",
                "fifthReadingText": "Đây Chúa phán...",
                "fifthPsalm": "Is 12, 2-3",
                "fifthPsalmRefrain": "Các ngươi sẽ hân hoan",
                "fifthPsalmText": "Đáp: Các ngươi sẽ hân hoan\n1. Đây Thiên Chúa...",
                "sixthReading": "Br 3, 9-15",
                "sixthReadingText": "Hỡi Ít-ra-en...",
                "sixthPsalm": "Tv 18, 8",
                "sixthPsalmRefrain": "Lạy Chúa, Chúa có lời",
                "sixthPsalmText": "Đáp: Lạy Chúa, Chúa có lời\n1. Luật pháp Chúa.\nXướng: Lòng tôn sợ Chúa.",
                "seventhReading": "Ed 36, 16-17a",
                "seventhReadingText": "Đây lời Chúa phán...",
                "seventhPsalm": "Tv 41, 3",
                "seventhPsalmRefrain": "Như nai rừng khát mong",
                "seventhPsalmText": "Đáp: Như nai rừng khát mong\n1. Hồn con khát Chúa Trời.",
                "epistle": "Rm 6, 3-11",
                "epistleText": "Anh em thân mến...",
            },
            "gospelAcclamation": "Tv 117, 1-2",
            "gospelAcclamationText": "Đáp: Alleluia, alleluia, alleluia.",
            "gospel": "Mt 28, 1-10",
            "gospelText": "Qua chiều ngày Sa-bat...",
        },
    }

    readings = vietnamese_catholic_readings_api._parse_vietnamese_daily_readings(raw_json)
    assert len(readings) == 1
    reading = readings[0]
    assert reading.additionalReadings is not None
    assert reading.additionalReadings.sixthReadingResponsorialPsalmVerses == [
        "1. Luật pháp Chúa.",
        "Xướng: Lòng tôn sợ Chúa.",
    ]
    assert reading.additionalReadings.epistleBibleReference == "Rm 6, 3-11"


@pytest.mark.unit()
def test_fetch_english_and_vietnamese_daily_reading_formats_zero_padded_urls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requested_urls: List[str] = []

    def fake_get(url: str, timeout: int) -> _DummyResponse:
        requested_urls.append(url)
        assert timeout == 30
        if "english" in url:
            return _DummyResponse(
                {
                    "date": "2026-04-05",
                    "title": "Easter Sunday",
                    "sourceLink": "https://bible.usccb.org/bible/readings/040526.cfm",
                    "readings": {
                        "firstReading": "Acts 10:34a",
                        "firstReadingText": "Peter proceeded to speak.",
                        "psalm": "Psalm 118:1-2",
                        "psalmRefrain": "This is the day.",
                        "psalmText": "R. This is the day.\nGive thanks to the LORD.",
                        "gospelAcclamationText": "Alleluia.",
                        "gospel": "John 20:1-9",
                        "gospelText": "On the first day of the week...",
                    },
                }
            )
        return _DummyResponse(
            {
                "date": "2026-04-05",
                "sourceLink": "https://ktcgkpv.org/readings/mass-reading",
                "readings": {
                    "firstReading": "Cv 10,34a",
                    "firstReadingText": "Ông Phê-rô lên tiếng.",
                    "psalm": "Tv 117,1-2",
                    "psalmRefrain": "Đây là ngày Chúa đã làm ra.",
                    "psalmText": "Đáp: Đây là ngày Chúa đã làm ra.\n1. Hãy cảm tạ Chúa.",
                    "gospelAcclamationText": "Ha-lê-lui-a.",
                    "gospel": "Ga 20,1-9",
                    "gospelText": "Ngày thứ nhất trong tuần...",
                },
            }
        )

    monkeypatch.setattr(english_catholic_readings_api.requests, "get", fake_get)
    monkeypatch.setattr(vietnamese_catholic_readings_api.requests, "get", fake_get)

    target_date = date(2026, 4, 5)
    en_readings = english_catholic_readings_api.fetch_english_daily_readings(target_date)
    vi_readings = vietnamese_catholic_readings_api.fetch_vietnamese_daily_readings(target_date)

    assert requested_urls == [
        "https://andrewtran03.github.io/catholic-readings-english-api/readings/2026/04-05.json",
        "https://andrewtran03.github.io/catholic-readings-vietnamese-api/readings/2026/04-05.json",
    ]
    assert len(en_readings) == 1
    assert len(vi_readings) == 1
    assert en_readings[0].title == "Easter Sunday"
    assert vi_readings[0].firstReadingBibleReference == "Cv 10,34a"
