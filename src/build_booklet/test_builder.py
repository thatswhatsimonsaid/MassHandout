from datetime import date
from pathlib import Path
from typing import Dict, List

import docx
import pytest

from src import main as main_module
from src.build_booklet.builder import build_booklet_template_data, create_booklet_docx
from src.liturgy_of_the_word.liturgy_of_the_word_models import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)
from src.liturgy_of_the_word.liturgy_of_the_word_service import LiturgyOfTheWordContent


def _build_sample_liturgy_content() -> LiturgyOfTheWordContent:
    target_date = date(2026, 9, 29)
    return LiturgyOfTheWordContent(
        reading_date=target_date,
        celebrations=["Saints Michael, Gabriel, and Raphael, Archangels"],
        english_passages=[
            {
                "title": "Feast of Saints Michael, Gabriel, and Raphael, Archangels",
                "readings": {
                    LiturgyOfTheWordSectionEnglish.FIRST_READING: "As I watched: Thrones were set up.",
                    LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: (
                        "In the sight of the angels I will sing your praises, Lord.\n"
                        "I will give thanks to you, O LORD, with all my heart.\n"
                        "I will worship at your holy temple."
                    ),
                    LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Bless the LORD, all you angels.",
                    LiturgyOfTheWordSectionEnglish.GOSPEL: "Jesus saw Nathanael coming toward him.",
                },
                "citations": {
                    LiturgyOfTheWordSectionEnglish.FIRST_READING: "Daniel 7:9-10, 13-14",
                    LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM: "Psalm 138:1-2ab, 2cde-3, 4-5",
                    LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION: "Psalm 103:21",
                    LiturgyOfTheWordSectionEnglish.GOSPEL: "John 1:47-51",
                },
                "psalm": {
                    "refrain": "In the sight of the angels I will sing your praises, Lord.",
                    "verses": [
                        "I will give thanks to you, O LORD, with all my heart.",
                        "I will worship at your holy temple.",
                    ],
                },
            }
        ],
        vietnamese_passages=[
            {
                "title": "Lễ các Tổng Lãnh Thiên Thần",
                "readings": {
                    LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Trong thị kiến ban đêm...",
                    LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: (
                        "Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa.\n"
                        "1. Lạy Chúa, con sẽ ca tụng Chúa hết lòng.\n"
                        "2. Và con sẽ ca tụng uy danh Chúa."
                    ),
                    LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Hãy chúc tụng Chúa đi.",
                    LiturgyOfTheWordSectionVietnamese.GOSPEL: "Khi ấy, Đức Giê-su thấy ông Na-tha-na-en...",
                },
                "citations": {
                    LiturgyOfTheWordSectionVietnamese.FIRST_READING: "Đn 7,9-10.13-14",
                    LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM: "Tv 137,1-2a.2bc-3.4-5",
                    LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION: "Tv 102,21",
                    LiturgyOfTheWordSectionVietnamese.GOSPEL: "Ga 1,47-51",
                },
                "psalm": {
                    "refrain": "Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa.",
                    "verses": [
                        "1. Lạy Chúa, con sẽ ca tụng Chúa hết lòng.",
                        "2. Và con sẽ ca tụng uy danh Chúa.",
                    ],
                },
            }
        ],
    )


@pytest.mark.unit()
def test_build_booklet_template_data_populates_bilingual_sections_and_citations() -> None:
    liturgy_content = _build_sample_liturgy_content()
    user_inputs: Dict[str, object] = {
        "date": "092926",
        "organization": "VEYM Chapter",
        "event_name": "Feast Day Mass",
        "hymns": {"opening": {"title": "Khúc Ca Mở Lễ", "text": "Opening lyrics"}},
        "reading1": {"lang": "eng", "option_index": 0},
        "psalm": {"lang": "viet", "option_index": 0},
        "reading2": {"lang": "eng", "option_index": 0},
        "alleluia": {"lang": "viet", "option_index": 0},
        "gospel": {"lang": "eng", "option_index": 0},
    }

    final_data = build_booklet_template_data(user_inputs, liturgy_content)

    assert final_data["feast_day"] == "Saints Michael, Gabriel, and Raphael, Archangels"
    assert final_data["citations"] == {
        "reading1": "Daniel 7:9-10, 13-14",
        "psalm": "Tv 137,1-2a.2bc-3.4-5",
        "reading2": "",
        "alleluia": "Tv 102,21",
        "gospel": "John 1:47-51",
    }
    assert final_data["eng"] == {
        "reading1": "As I watched: Thrones were set up.",
        "psalm": {
            "response": "R. In the sight of the angels I will sing your praises, Lord.",
            "verses": {
                "verse1": "1. I will give thanks to you, O LORD, with all my heart.",
                "verse2": "2. I will worship at your holy temple.",
            },
        },
        "reading2": None,
        "alleluia": "Bless the LORD, all you angels.",
        "gospel": "Jesus saw Nathanael coming toward him.",
    }
    assert final_data["viet"] == {
        "reading1": "Trong thị kiến ban đêm...",
        "psalm": {
            "response": "Đáp: Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa.",
            "verses": {
                "verse1": "1. Lạy Chúa, con sẽ ca tụng Chúa hết lòng.",
                "verse2": "2. Và con sẽ ca tụng uy danh Chúa.",
            },
        },
        "reading2": None,
        "alleluia": "Hãy chúc tụng Chúa đi.",
        "gospel": "Khi ấy, Đức Giê-su thấy ông Na-tha-na-en...",
    }
    assert final_data["hymns"] == {"opening": {"title": "Khúc Ca Mở Lễ", "text": "Opening lyrics"}}
    assert isinstance(final_data["liturgy_of_the_eucharist"], list)
    assert len(final_data["liturgy_of_the_eucharist"]) == 10
    assert final_data["liturgy_of_the_eucharist"][0]["title"] == "LỜI TIỀN TỤNG"


@pytest.mark.unit()
def test_create_booklet_docx_renders_readings_and_hymns(tmp_path: Path) -> None:
    liturgy_content = _build_sample_liturgy_content()
    user_inputs: Dict[str, object] = {
        "date": "092926",
        "organization": "VEYM Chapter",
        "event_name": "Feast Day Mass",
        "hymns": {"opening": {"title": "Khúc Ca Mở Lễ", "text": "Opening lyrics"}},
        "reading1": {"lang": "eng", "option_index": 0},
        "psalm": {"lang": "viet", "option_index": 0},
        "reading2": {"lang": "eng", "option_index": 0},
        "alleluia": {"lang": "eng", "option_index": 0},
        "gospel": {"lang": "eng", "option_index": 0},
    }
    final_data = build_booklet_template_data(user_inputs, liturgy_content)
    output_file = tmp_path / "Mass_Booklet_092926.docx"

    create_booklet_docx(user_inputs, final_data, filename=str(output_file))

    assert output_file.exists()
    document = docx.Document(str(output_file))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    joined = "\n".join(paragraphs)
    assert "VEYM Chapter" in joined
    assert "Saints Michael, Gabriel, and Raphael, Archangels" in joined
    assert "As I watched: Thrones were set up." in joined
    assert "Đáp: Lạy Chúa, trước mặt các thiên thần, con đàn ca mừng Chúa." in joined
    assert "Jesus saw Nathanael coming toward him." in joined
    assert "Thánh Ca: Khúc Ca Mở Lễ" in joined
    assert "LITURGY OF THE EUCHARIST / PHỤNG VỤ THÁNH THỂ" in joined
    assert "LỜI TIỀN TỤNG" in joined
    assert "TUNG HÔ" in joined
    assert "Cộng Đoàn (A):" in joined
    assert "Cộng Đoàn (B):" in joined
    assert "Cộng Đoàn (C):" in joined
    assert "NGHI THỨC KẾT LỄ" in joined
    assert joined.count("Soul of Christ, sanctify me.") == 1


@pytest.mark.unit()
def test_internal_main_generates_booklet_synchronously(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    liturgy_content = _build_sample_liturgy_content()
    recorded_calls: List[tuple[int, int, int]] = []

    def fake_generate_liturgy(day: int, month: int, year: int) -> LiturgyOfTheWordContent:
        recorded_calls.append((day, month, year))
        return liturgy_content

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(main_module, "generate_liturgy_of_the_word_section_content", fake_generate_liturgy)

    generated_path = main_module.internal_main(custom_date=date(2026, 9, 29), custom_org="Test Org")

    assert recorded_calls == [(29, 9, 2026)]
    assert generated_path == str(Path("output") / "Mass_Booklet_092926.docx")
    assert (tmp_path / generated_path).exists()


@pytest.mark.unit()
def test_internal_main_respects_reading_language_mode(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    liturgy_content = _build_sample_liturgy_content()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        main_module,
        "generate_liturgy_of_the_word_section_content",
        lambda day, month, year: liturgy_content,
    )

    eng_path = main_module.internal_main(
        custom_date=date(2026, 9, 29),
        custom_org="Test Org",
        language_mode=main_module.ReadingLanguageMode.ENGLISH,
    )
    eng_text = "\n".join(p.text for p in docx.Document(str(tmp_path / eng_path)).paragraphs)
    assert "As I watched: Thrones were set up." in eng_text
    assert "I will give thanks to you, O LORD, with all my heart." in eng_text
    assert "Lạy Chúa, con sẽ ca tụng Chúa hết lòng." not in eng_text

    viet_path = main_module.internal_main(
        custom_date=date(2026, 9, 29),
        custom_org="Test Org",
        language_mode=main_module.ReadingLanguageMode.VIETNAMESE,
    )
    viet_text = "\n".join(p.text for p in docx.Document(str(tmp_path / viet_path)).paragraphs)
    assert "Trong thị kiến ban đêm..." in viet_text
    assert "Lạy Chúa, con sẽ ca tụng Chúa hết lòng." in viet_text
    assert "As I watched: Thrones were set up." not in viet_text
