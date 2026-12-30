from typing import Callable, Tuple

from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_models import (
    LiturgyOfTheEucharistContent,
    LiturgyOfTheEucharistLanguage,
    LiturgyOfTheEucharistResponse,
    LiturgyOfTheEucharistSection,
)
from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_responses import (
    get_anima_christi_prayer_response_ca_hiep_le_section_english,
    get_chinh_nho_nguoi_response_tung_ho_section_vietnamese,
    get_chuc_binh_an_response_nghi_thuc_hiep_le_section_vietnamese,
    get_day_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese,
    get_lam_dau_thanh_gia_postmass_nghi_thuc_ket_le_section_vietnamese,
    get_lay_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese,
    get_loi_tien_tung_section_vietnamese,
    get_nghi_thuc_hiep_le_section_vietnamese,
    get_nghi_thuc_ket_le_section_vietnamese,
    get_tung_ho_section_vietnamese,
)

_VIETNAMESE_EUCHARIST_SECTION_GETTERS: Tuple[Callable[[], LiturgyOfTheEucharistResponse], ...] = (
    get_loi_tien_tung_section_vietnamese,
    get_tung_ho_section_vietnamese,
    get_chinh_nho_nguoi_response_tung_ho_section_vietnamese,
    get_nghi_thuc_hiep_le_section_vietnamese,
    get_chuc_binh_an_response_nghi_thuc_hiep_le_section_vietnamese,
    get_lay_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese,
    get_day_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese,
    get_anima_christi_prayer_response_ca_hiep_le_section_english,
    get_nghi_thuc_ket_le_section_vietnamese,
    get_lam_dau_thanh_gia_postmass_nghi_thuc_ket_le_section_vietnamese,
)


def _format_eucharist_response(response: LiturgyOfTheEucharistResponse) -> LiturgyOfTheEucharistSection:
    if "title" in response:
        title = response["title"]
        content = response["content"]
        if isinstance(content, str):
            return LiturgyOfTheEucharistSection(title=title, body=content.strip())

        celebrant = content["Celebrant"].strip()
        congregation = content["Congregation"]
        if isinstance(congregation, str):
            return LiturgyOfTheEucharistSection(title=title, body=f"{celebrant}\n{congregation.strip()}")

        options = [
            f"Cộng Đoàn ({option_key}):\n{congregation[option_key].strip()}"
            for option_key in ("A", "B", "C")
            if option_key in congregation
        ]
        body = "\n\n".join([celebrant, *options])
        return LiturgyOfTheEucharistSection(title=title, body=body)

    celebrant = response["Celebrant"].strip()
    congregation = response["Congregation"].strip()
    return LiturgyOfTheEucharistSection(title=None, body=f"{celebrant}\n{congregation}")


def generate_liturgy_of_the_eucharist_section_content() -> LiturgyOfTheEucharistContent:
    """Assemble the ordered Vietnamese Liturgy of the Eucharist sections for the Mass booklet."""
    sections = [_format_eucharist_response(getter()) for getter in _VIETNAMESE_EUCHARIST_SECTION_GETTERS]
    return LiturgyOfTheEucharistContent(
        language=LiturgyOfTheEucharistLanguage.VIETNAMESE,
        sections=sections,
    )
