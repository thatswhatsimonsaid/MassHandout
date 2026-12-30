import os
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from src.build_booklet.builder import build_booklet_template_data, create_booklet_docx
from src.config.single_config import SINGLE_CONFIG
from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_service import (
    generate_liturgy_of_the_eucharist_section_content,
)
from src.liturgy_of_the_word.liturgy_of_the_word_service import generate_liturgy_of_the_word_section_content

_READING_SECTIONS = ("reading1", "psalm", "reading2", "alleluia", "gospel")


class ReadingLanguageMode(StrEnum):
    ENGLISH = "English"
    VIETNAMESE = "Vietnamese"
    MIXED = "Mixed (Matches 'SINGLE_CONFIG'/'EXPERIMENT_CONFIG' defaults)"


@dataclass
class CONSTANTS:
    DEFAULT_CUSTOM_DATE = date.today()
    DEFAULT_CUSTOM_ORG = "VEYM Organization"
    DEFAULT_LANGUAGE_MODE = ReadingLanguageMode.MIXED


def _apply_reading_language_mode(user_inputs: dict[str, object], language_mode: ReadingLanguageMode):
    if language_mode == ReadingLanguageMode.MIXED:
        return
    target_lang = "eng" if language_mode == ReadingLanguageMode.ENGLISH else "viet"
    for section in _READING_SECTIONS:
        raw_conf = user_inputs.get(section)
        section_conf = dict(raw_conf) if isinstance(raw_conf, dict) else {}
        section_conf["lang"] = target_lang
        user_inputs[section] = section_conf


def internal_main(
    custom_date: date = CONSTANTS.DEFAULT_CUSTOM_DATE,
    custom_org: str = CONSTANTS.DEFAULT_CUSTOM_ORG,
    language_mode: ReadingLanguageMode = CONSTANTS.DEFAULT_LANGUAGE_MODE,
) -> str:
    """Generate a bilingual Mass booklet .docx for the given date, organization, and reading language mode."""
    user_inputs: dict[str, object] = dict(SINGLE_CONFIG)
    date_str = custom_date.strftime("%m%d%y")
    user_inputs["date"] = date_str
    user_inputs["organization"] = custom_org
    _apply_reading_language_mode(user_inputs, language_mode)

    liturgy_content = generate_liturgy_of_the_word_section_content(
        day=custom_date.day,
        month=custom_date.month,
        year=custom_date.year,
    )
    eucharist_content = generate_liturgy_of_the_eucharist_section_content()
    final_data = build_booklet_template_data(user_inputs, liturgy_content, eucharist_content=eucharist_content)

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"Mass_Booklet_{date_str}.docx")

    create_booklet_docx(user_inputs, final_data, filename=filename)
    print(f"Generated: {filename}")
    return filename


if __name__ == "__main__":
    internal_main()
