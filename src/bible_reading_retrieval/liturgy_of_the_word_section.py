import re
from enum import StrEnum
from typing import Dict


class LiturgyOfTheWordSectionEnglish(StrEnum):
    NONE = ""  # Fallback
    FIRST_READING = "READING 1"
    RESPONSORIAL_PSALM = "RESPONSORIAL PSALM"
    SECOND_READING = "READING 2"
    SECOND_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 2"
    THIRD_READING = "READING 3"
    THIRD_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 3"
    FOURTH_READING = "READING 4"
    FOURTH_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 4"
    FIFTH_READING = "READING 5"
    FIFTH_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 5"
    SIXTH_READING = "READING 6"
    SIXTH_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 6"
    SEVENTH_READING = "READING 7"
    SEVENTH_RESPONSORIAL_PSALM = "RESPONSORIAL PSALM 7"
    EPISTLE = "EPISTLE"
    GOSPEL_ACCLAMATION = "GOSPEL ACCLAMATION"
    GOSPEL = "GOSPEL"

    @staticmethod
    def _camelcase_to_snakecase(text: str) -> str:
        # Insert underscore between a lowercase/digit and an uppercase letter
        text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
        # Insert underscore between consecutive uppercase letters followed by lowercase
        text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", text)
        return text.lower()

    @staticmethod
    def to_liturgy_of_the_word_section(lit_word_section: str) -> "LiturgyOfTheWordSectionEnglish":
        lit_word_section_snakecase = LiturgyOfTheWordSectionEnglish._camelcase_to_snakecase(lit_word_section)
        return _ENGLISH_SECTION_BY_SNAKECASE.get(lit_word_section_snakecase, LiturgyOfTheWordSectionEnglish.NONE)


class LiturgyOfTheWordSectionVietnamese(StrEnum):
    NONE = ""  # Fallback
    FIRST_READING = "BÀI ĐỌC I"
    RESPONSORIAL_PSALM = "ĐÁP CA"
    SECOND_READING = "BÀI ĐỌC II"
    SECOND_RESPONSORIAL_PSALM = "ĐÁP CA II"
    THIRD_READING = "BÀI ĐỌC III"
    THIRD_RESPONSORIAL_PSALM = "ĐÁP CA III"
    FOURTH_READING = "BÀI ĐỌC IV"
    FOURTH_RESPONSORIAL_PSALM = "ĐÁP CA IV"
    FIFTH_READING = "BÀI ĐỌC V"
    FIFTH_RESPONSORIAL_PSALM = "ĐÁP CA V"
    SIXTH_READING = "BÀI ĐỌC VI"
    SIXTH_RESPONSORIAL_PSALM = "ĐÁP CA VI"
    SEVENTH_READING = "BÀI ĐỌC VII"
    SEVENTH_RESPONSORIAL_PSALM = "ĐÁP CA VII"
    EPISTLE = "THÁNH THƯ"
    GOSPEL_ACCLAMATION = "TUNG HÔ TIN MỪNG"
    GOSPEL = "TIN MỪNG"

    @staticmethod
    def to_liturgy_of_the_word_section(lit_word_section: str) -> "LiturgyOfTheWordSectionVietnamese":
        lit_word_section_snakecase = LiturgyOfTheWordSectionEnglish._camelcase_to_snakecase(lit_word_section)
        return _VIETNAMESE_SECTION_BY_SNAKECASE.get(lit_word_section_snakecase, LiturgyOfTheWordSectionVietnamese.NONE)


_SNAKECASE_TO_ENUM_NAME: Dict[str, str] = {
    "first_reading": "FIRST_READING",
    "psalm": "RESPONSORIAL_PSALM",
    "second_reading": "SECOND_READING",
    "second_psalm": "SECOND_RESPONSORIAL_PSALM",
    "third_reading": "THIRD_READING",
    "third_psalm": "THIRD_RESPONSORIAL_PSALM",
    "fourth_reading": "FOURTH_READING",
    "fourth_psalm": "FOURTH_RESPONSORIAL_PSALM",
    "fifth_reading": "FIFTH_READING",
    "fifth_psalm": "FIFTH_RESPONSORIAL_PSALM",
    "sixth_reading": "SIXTH_READING",
    "sixth_psalm": "SIXTH_RESPONSORIAL_PSALM",
    "seventh_reading": "SEVENTH_READING",
    "seventh_psalm": "SEVENTH_RESPONSORIAL_PSALM",
    "epistle": "EPISTLE",
    "gospel_acclamation": "GOSPEL_ACCLAMATION",
    "gospel": "GOSPEL",
}

_ENGLISH_SECTION_BY_SNAKECASE: Dict[str, LiturgyOfTheWordSectionEnglish] = {
    key: LiturgyOfTheWordSectionEnglish[member_name] for key, member_name in _SNAKECASE_TO_ENUM_NAME.items()
}
_VIETNAMESE_SECTION_BY_SNAKECASE: Dict[str, LiturgyOfTheWordSectionVietnamese] = {
    key: LiturgyOfTheWordSectionVietnamese[member_name] for key, member_name in _SNAKECASE_TO_ENUM_NAME.items()
}
