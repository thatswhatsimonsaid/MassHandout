import pytest

from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_models import LiturgyOfTheEucharistLanguage
from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_service import (
    generate_liturgy_of_the_eucharist_section_content,
)


@pytest.mark.unit()
def test_generate_liturgy_of_the_eucharist_section_content_returns_vietnamese_sections():
    content = generate_liturgy_of_the_eucharist_section_content()

    assert content.language == LiturgyOfTheEucharistLanguage.VIETNAMESE
    assert len(content.sections) == 10

    titles = [section.title for section in content.sections]
    assert titles == [
        "LỜI TIỀN TỤNG",
        "TUNG HÔ",
        None,
        "NGHI THỨC HIỆP LỄ",
        "CHÚC BÌNH AN",
        "LẠY CHIÊN THIÊN CHÚA",
        None,
        "ANIMA CHRISTI (PRAYER AFTER COMMUNION)",
        "NGHI THỨC KẾT LỄ",
        "LÀM DẤU THÁNH GIÁ",
    ]

    for section in content.sections:
        assert section.body
        assert not section.body.startswith(" ")


@pytest.mark.unit()
def test_generate_liturgy_of_the_eucharist_includes_all_tung_ho_options():
    content = generate_liturgy_of_the_eucharist_section_content()
    tung_ho = content.sections[1]

    assert tung_ho.title == "TUNG HÔ"
    assert "Chủ Tế: Đây là mầu nhiệm đức tin." in tung_ho.body
    assert "Cộng Đoàn (A):" in tung_ho.body
    assert "Cộng Đoàn (B):" in tung_ho.body
    assert "Cộng Đoàn (C):" in tung_ho.body
