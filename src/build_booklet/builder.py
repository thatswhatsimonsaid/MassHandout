import re
from datetime import datetime
from typing import Dict, Mapping, Optional, Sequence

import docx
from docx import Document
from docx.document import Document as DocxDocument
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.section import Section
from docx.shared import Inches, Pt, RGBColor

from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_models import LiturgyOfTheEucharistContent
from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_service import (
    generate_liturgy_of_the_eucharist_section_content,
)
from src.liturgy_of_the_word.bible_reading_retrieval.bible_reading_retrieval_service import MassReadingPassages
from src.liturgy_of_the_word.liturgy_of_the_word_models import (
    LiturgyOfTheWordSectionEnglish,
    LiturgyOfTheWordSectionVietnamese,
)
from src.liturgy_of_the_word.liturgy_of_the_word_service import LiturgyOfTheWordContent

_SECTION_NAMES = ("reading1", "psalm", "reading2", "alleluia", "gospel")
_SECTION_ENGLISH_KEYS: Dict[str, LiturgyOfTheWordSectionEnglish] = {
    "reading1": LiturgyOfTheWordSectionEnglish.FIRST_READING,
    "psalm": LiturgyOfTheWordSectionEnglish.RESPONSORIAL_PSALM,
    "reading2": LiturgyOfTheWordSectionEnglish.SECOND_READING,
    "alleluia": LiturgyOfTheWordSectionEnglish.GOSPEL_ACCLAMATION,
    "gospel": LiturgyOfTheWordSectionEnglish.GOSPEL,
}
_SECTION_VIETNAMESE_KEYS: Dict[str, LiturgyOfTheWordSectionVietnamese] = {
    "reading1": LiturgyOfTheWordSectionVietnamese.FIRST_READING,
    "psalm": LiturgyOfTheWordSectionVietnamese.RESPONSORIAL_PSALM,
    "reading2": LiturgyOfTheWordSectionVietnamese.SECOND_READING,
    "alleluia": LiturgyOfTheWordSectionVietnamese.GOSPEL_ACCLAMATION,
    "gospel": LiturgyOfTheWordSectionVietnamese.GOSPEL,
}


def _select_mass_passages(
    passages_list: Sequence[MassReadingPassages],
    option_index: int,
) -> Optional[MassReadingPassages]:
    if not passages_list:
        return None
    if 0 <= option_index < len(passages_list):
        return passages_list[option_index]
    return passages_list[0]


def _format_psalm_dict(entry: MassReadingPassages, is_vietnamese: bool) -> Dict[str, object]:
    psalm = entry["psalm"]
    refrain = psalm["refrain"].strip()
    if refrain:
        if is_vietnamese:
            if not re.match(r"^(?:Đáp|Ðáp|R\.)", refrain, re.IGNORECASE):
                refrain = f"Đáp: {refrain}"
        elif not re.match(r"^R\.", refrain, re.IGNORECASE):
            refrain = f"R. {refrain}"

    verses: Dict[str, str] = {}
    for index, raw_verse in enumerate(psalm["verses"], start=1):
        verse_text = raw_verse.strip()
        if not verse_text:
            continue
        if re.match(r"^(?:\d+\.|Xướng:)", verse_text, re.IGNORECASE):
            verses[f"verse{index}"] = verse_text
        else:
            verses[f"verse{index}"] = f"{index}. {verse_text}"

    return {"response": refrain, "verses": verses}


def _resolve_section_citation(
    eng_entry: Optional[MassReadingPassages],
    viet_entry: Optional[MassReadingPassages],
    section: str,
    preferred_lang: str,
) -> str:
    eng_key = _SECTION_ENGLISH_KEYS[section]
    viet_key = _SECTION_VIETNAMESE_KEYS[section]
    ordered_pairs = (
        ((viet_entry, viet_key), (eng_entry, eng_key))
        if preferred_lang == "viet"
        else ((eng_entry, eng_key), (viet_entry, viet_key))
    )
    for entry, section_key in ordered_pairs:
        if entry is None:
            continue
        value = entry["citations"].get(section_key, "").strip()
        if value:
            return value
    return ""


def build_booklet_template_data(
    user_inputs: Mapping[str, object],
    liturgy_content: LiturgyOfTheWordContent,
    eucharist_content: Optional[LiturgyOfTheEucharistContent] = None,
) -> Dict[str, object]:
    """Build the template dictionary expected by create_booklet_docx from Liturgy of the Word and Eucharist content."""
    eng_first = liturgy_content.english_passages[0] if liturgy_content.english_passages else None
    viet_first = liturgy_content.vietnamese_passages[0] if liturgy_content.vietnamese_passages else None

    feast_day = "Mass Readings"
    if liturgy_content.celebrations:
        feast_day = liturgy_content.celebrations[0]
    elif eng_first is not None and eng_first["title"]:
        feast_day = eng_first["title"]
    elif viet_first is not None and viet_first["title"]:
        feast_day = viet_first["title"]

    citations: Dict[str, str] = {}
    eng_sections: Dict[str, object] = {}
    viet_sections: Dict[str, object] = {}

    for section in _SECTION_NAMES:
        raw_conf = user_inputs.get(section)
        section_conf = raw_conf if isinstance(raw_conf, Mapping) else {}
        raw_index = section_conf.get("option_index", 0)
        option_index = raw_index if isinstance(raw_index, int) else 0
        raw_lang = section_conf.get("lang", "eng")
        preferred_lang = raw_lang if isinstance(raw_lang, str) else "eng"

        eng_entry = _select_mass_passages(liturgy_content.english_passages, option_index)
        viet_entry = _select_mass_passages(liturgy_content.vietnamese_passages, option_index)

        citations[section] = _resolve_section_citation(eng_entry, viet_entry, section, preferred_lang)

        if section == "psalm":
            eng_sections["psalm"] = (
                _format_psalm_dict(eng_entry, is_vietnamese=False) if eng_entry is not None else None
            )
            viet_sections["psalm"] = (
                _format_psalm_dict(viet_entry, is_vietnamese=True) if viet_entry is not None else None
            )
        else:
            eng_key = _SECTION_ENGLISH_KEYS[section]
            viet_key = _SECTION_VIETNAMESE_KEYS[section]
            eng_sections[section] = eng_entry["readings"].get(eng_key) if eng_entry is not None else None
            viet_sections[section] = viet_entry["readings"].get(viet_key) if viet_entry is not None else None

    raw_hymns = user_inputs.get("hymns", {})
    hymns = dict(raw_hymns) if isinstance(raw_hymns, Mapping) else {}

    resolved_eucharist = (
        eucharist_content if eucharist_content is not None else generate_liturgy_of_the_eucharist_section_content()
    )
    eucharist_sections = [section.model_dump() for section in resolved_eucharist.sections]

    return {
        "feast_day": feast_day,
        "citations": citations,
        "eng": eng_sections,
        "viet": viet_sections,
        "hymns": hymns,
        "liturgy_of_the_eucharist": eucharist_sections,
        "warnings": [],
    }


### SET COLUMN SPACING ###
def set_col_spacing(section: Section, num_cols: int = 2, space_in_inches: float = 1.2):
    """Configures the number of columns and gutter spacing for a given document section."""
    sectPr = section._sectPr
    cols = sectPr.xpath("./w:cols")
    if cols:
        cols[0].set(qn("w:num"), str(num_cols))
        cols[0].set(qn("w:space"), str(int(space_in_inches * 1440)))


### ADD HEADING WITH CITATION ###
def add_heading_with_citation(doc: DocxDocument, label: str, citation: str):
    """Creates a heading line with the section label on the left and a right-aligned citation."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)

    p.paragraph_format.tab_stops.add_tab_stop(Inches(4.4), WD_TAB_ALIGNMENT.RIGHT)

    r_label = p.add_run(label)
    r_label.font.bold = True
    r_label.font.size = Pt(10.5)
    r_label.font.color.rgb = RGBColor(0, 0, 0)

    if len(citation) <= 0:
        return

    p.add_run("\t")
    r_cite = p.add_run(f"({citation})")
    r_cite.font.bold = False
    r_cite.font.italic = False
    r_cite.font.size = Pt(9.5)
    r_cite.font.color.rgb = RGBColor(80, 80, 80)


### ADD READING SECTION ###
def add_reading_section(doc: DocxDocument, label: str, citation: str, text: str):
    """Renders a standard scripture reading section with a right-aligned citation and body text."""
    if not text:
        return

    add_heading_with_citation(doc, label, citation)

    p_txt = doc.add_paragraph()
    p_txt.paragraph_format.space_after = Pt(3)
    r_txt = p_txt.add_run(text)
    r_txt.font.size = Pt(9.5)


### ADD PSALM SECTION ###
def add_psalm_section(doc: DocxDocument, final_data: Mapping[str, object], lang_choice: str):
    """Renders the responsorial psalm section including response text and formatted verses with response indicators."""
    raw_citations = final_data.get("citations")
    citations = raw_citations if isinstance(raw_citations, Mapping) else {}
    lang_key = "viet" if lang_choice == "viet" else "eng"
    raw_lang_sections = final_data.get(lang_key)
    lang_sections = raw_lang_sections if isinstance(raw_lang_sections, Mapping) else {}
    raw_psalm_data = lang_sections.get("psalm")

    if not isinstance(raw_psalm_data, Mapping) or not raw_psalm_data:
        return

    psalm_citation = str(citations.get("psalm") or "")
    add_heading_with_citation(doc, "RESPONSORIAL PSALM / ĐÁP CA", psalm_citation)

    raw_response = raw_psalm_data.get("response")
    response_text = raw_response if isinstance(raw_response, str) else ""
    if response_text:
        p_resp = doc.add_paragraph()
        p_resp.paragraph_format.space_after = Pt(4)
        r_run = p_resp.add_run(response_text)
        r_run.font.bold = True
        r_run.font.size = Pt(9.5)

    raw_verses = raw_psalm_data.get("verses")
    verses_dict = raw_verses if isinstance(raw_verses, Mapping) else {}
    for _, verse_text in verses_dict.items():
        if not isinstance(verse_text, str):
            continue
        p_v = doc.add_paragraph()
        p_v.paragraph_format.space_after = Pt(4)
        p_v.paragraph_format.space_before = Pt(0)
        p_v.paragraph_format.left_indent = Inches(0.15)

        v_run = p_v.add_run(verse_text + " ")
        v_run.font.size = Pt(9.5)

        r_run = p_v.add_run("R.")
        r_run.font.bold = True
        r_run.font.size = Pt(9.5)


### ADD HYMN SECTION ###
def add_hymn_section(doc: DocxDocument, label: str, hymn_data: Mapping[str, object]):
    """Renders a liturgical hymn section using either structured chorus/verses or vanilla text format."""
    title = hymn_data.get("title")
    if not hymn_data or not isinstance(title, str) or not title:
        return

    add_heading_with_citation(doc, label.upper(), "")

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run(f"Thánh Ca: {title}")
    r_title.font.bold = True
    r_title.font.size = Pt(9.5)

    if "text" in hymn_data:
        raw_text = hymn_data.get("text")
        if isinstance(raw_text, str):
            p_txt = doc.add_paragraph()
            p_txt.paragraph_format.space_after = Pt(4)
            r_txt = p_txt.add_run(raw_text)
            r_txt.font.size = Pt(9.5)
    else:
        raw_chorus = hymn_data.get("chorus")
        chorus = raw_chorus if isinstance(raw_chorus, str) else ""
        if chorus:
            p_ch = doc.add_paragraph()
            p_ch.paragraph_format.space_after = Pt(4)
            r_ch = p_ch.add_run(chorus)
            r_ch.font.bold = True
            r_ch.font.size = Pt(9.5)

        raw_verses = hymn_data.get("verses")
        verses = raw_verses if isinstance(raw_verses, Mapping) else {}
        for _, v_text in verses.items():
            if not isinstance(v_text, str):
                continue
            p_v = doc.add_paragraph()
            p_v.paragraph_format.space_after = Pt(4)
            p_v.paragraph_format.space_before = Pt(0)
            p_v.paragraph_format.left_indent = Inches(0.15)

            r_v = p_v.add_run(v_text)
            r_v.font.size = Pt(9.5)

    doc.add_paragraph()


_SPEAKER_PREFIX_PATTERN = re.compile(r"^((?:Chủ [Tt]ế|Cộng Đoàn(?:\s*\([ABC]\))?|X|Đ|Ð)\s*[:.])(\s*.*)$")


def _add_eucharist_body_block(doc: DocxDocument, block: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(0)

    lines = block.splitlines()
    for line_idx, line in enumerate(lines):
        match = _SPEAKER_PREFIX_PATTERN.match(line)
        if match:
            r_prefix = p.add_run(match.group(1))
            r_prefix.font.bold = True
            r_prefix.font.size = Pt(9.5)
            r_rest = p.add_run(match.group(2))
            r_rest.font.size = Pt(9.5)
        else:
            r_line = p.add_run(line)
            r_line.font.size = Pt(9.5)

        if line_idx < len(lines) - 1:
            p.add_run("\n").font.size = Pt(9.5)


def add_liturgy_of_the_eucharist_section(doc: DocxDocument, final_data: Mapping[str, object]):
    """Renders the Liturgy of the Eucharist sections below the Liturgy of the Word."""
    raw_sections = final_data.get("liturgy_of_the_eucharist")
    if not isinstance(raw_sections, Sequence) or isinstance(raw_sections, (str, bytes)) or not raw_sections:
        return

    p_header = doc.add_paragraph()
    p_header.paragraph_format.space_before = Pt(6)
    p_header.paragraph_format.space_after = Pt(2)
    r_header = p_header.add_run("LITURGY OF THE EUCHARIST / PHỤNG VỤ THÁNH THỂ")
    r_header.font.bold = True
    r_header.font.size = Pt(11)

    for raw_section in raw_sections:
        if not isinstance(raw_section, Mapping):
            continue
        raw_title = raw_section.get("title")
        if isinstance(raw_title, str) and raw_title.strip():
            add_heading_with_citation(doc, raw_title.strip(), "")

        raw_body = raw_section.get("body")
        if isinstance(raw_body, str) and raw_body.strip():
            for block in raw_body.strip().split("\n\n"):
                cleaned_block = block.strip()
                if cleaned_block:
                    _add_eucharist_body_block(doc, cleaned_block)


### CREATE BOOKLET DOCX ###
def create_booklet_docx(
    user_inputs: Mapping[str, object],
    final_data: Mapping[str, object],
    filename: Optional[str] = None,
):
    """Creates the Word document booklet, dynamically naming the file by date if not explicitly provided."""
    date_str = str(user_inputs.get("date") or "latest")
    if filename is None:
        filename = f"Mass_Booklet_{date_str}.docx"
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(11.0)
    section.page_height = Inches(8.5)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    set_col_spacing(section, num_cols=2, space_in_inches=1.2)

    raw_hymns = final_data.get("hymns")
    hymns = raw_hymns if isinstance(raw_hymns, Mapping) else {}
    raw_citations = final_data.get("citations")
    citations = raw_citations if isinstance(raw_citations, Mapping) else {}
    raw_eng = final_data.get("eng")
    eng_sections = raw_eng if isinstance(raw_eng, Mapping) else {}
    raw_viet = final_data.get("viet")
    viet_sections = raw_viet if isinstance(raw_viet, Mapping) else {}

    # --- PANEL 4: BACK COVER (Left side of Page 1) ---
    p_back_title = doc.add_paragraph()
    r_bt = p_back_title.add_run("CÂU NGUYỆN & KẾT LỄ\n")
    r_bt.font.bold = True
    r_bt.font.size = Pt(11)

    communion_hymn = hymns.get("communion")
    if isinstance(communion_hymn, Mapping):
        add_hymn_section(doc, "Communion Hymn / Thánh Ca Hiệp Lễ", communion_hymn)

    recessional_hymn = hymns.get("recessional")
    if isinstance(recessional_hymn, Mapping):
        add_hymn_section(doc, "Recessional Hymn / Thánh Ca Kết Lễ", recessional_hymn)

    doc.add_paragraph()

    p_break1 = doc.add_paragraph()
    p_break1.add_run().add_break(docx.enum.text.WD_BREAK.COLUMN)

    # --- PANEL 1: FRONT COVER (Right side of Page 1) ---
    p_front = doc.add_paragraph()
    p_front.alignment = WD_ALIGN_PARAGRAPH.CENTER

    org_text = str(user_inputs.get("organization") or "ORGANIZATION")
    r_org = p_front.add_run(f"{org_text}\n")
    r_org.font.size = Pt(12)
    r_org.font.bold = True
    r_org.font.color.rgb = RGBColor(100, 100, 100)

    event_text = str(user_inputs.get("event_name") or "Mass Booklet")
    r_event = p_front.add_run(f"{event_text}\n")
    r_event.font.size = Pt(14)
    r_event.font.bold = True

    feast_day_text = str(final_data.get("feast_day") or "Mass Readings")
    r_feast = p_front.add_run(f"{feast_day_text}\n")
    r_feast.font.size = Pt(11.5)

    formatted_date = datetime.strptime(date_str, "%m%d%y").strftime("%B %d, %Y")
    r_date = p_front.add_run(f"{formatted_date}\n\n")
    r_date.font.size = Pt(10)
    r_date.font.italic = True

    opening_hymn = hymns.get("opening")
    if isinstance(opening_hymn, Mapping):
        add_hymn_section(doc, "Opening Hymn / Thánh Ca Nhập Lễ", opening_hymn)

    p_break2 = doc.add_paragraph()
    p_break2.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)

    # --- PANEL 2: INSIDE LEFT (Page 2 of booklet) ---
    sections_left = [
        ("reading1", "READING 1 / BÀI ĐỌC I"),
        ("psalm", "RESPONSORIAL PSALM / ĐÁP CA"),
        ("reading2", "READING 2 / BÀI ĐỌC II"),
    ]

    for key, label in sections_left:
        raw_conf = user_inputs.get(key)
        conf = raw_conf if isinstance(raw_conf, Mapping) else {"lang": "eng"}
        raw_lang = conf.get("lang", "eng")
        lang = raw_lang if isinstance(raw_lang, str) else "eng"

        if key == "psalm":
            add_psalm_section(doc, final_data, lang)
        else:
            raw_text_body = viet_sections.get(key) if lang == "viet" else eng_sections.get(key)
            if isinstance(raw_text_body, str) and raw_text_body:
                add_reading_section(doc, label, str(citations.get(key) or ""), raw_text_body)
                doc.add_paragraph()

    p_break3 = doc.add_paragraph()
    p_break3.add_run().add_break(docx.enum.text.WD_BREAK.COLUMN)

    # --- PANEL 3: INSIDE RIGHT (Page 3 of booklet) ---
    sections_right = [("alleluia", "ALLELUIA"), ("gospel", "GOSPEL / TIN MỪNG")]

    for key, label in sections_right:
        raw_conf = user_inputs.get(key)
        conf = raw_conf if isinstance(raw_conf, Mapping) else {"lang": "eng"}
        raw_lang = conf.get("lang", "eng")
        lang = raw_lang if isinstance(raw_lang, str) else "eng"
        raw_text_body = viet_sections.get(key) if lang == "viet" else eng_sections.get(key)
        if isinstance(raw_text_body, str) and raw_text_body:
            display_label = label
            if key == "alleluia":
                raw_eng_all = eng_sections.get("alleluia")
                eng_all_text = raw_eng_all if isinstance(raw_eng_all, str) else ""
                if "alleluia" not in eng_all_text.lower():
                    display_label = "GOSPEL ACCLAMATION / TUNG HÔ TIN MỪNG"

            add_reading_section(doc, display_label, str(citations.get(key) or ""), raw_text_body)
            doc.add_paragraph()

    offertory_hymn = hymns.get("offertory")
    if isinstance(offertory_hymn, Mapping):
        add_hymn_section(doc, "Offertory Hymn / Thánh Ca Tiến Lễ", offertory_hymn)

    add_liturgy_of_the_eucharist_section(doc, final_data)

    doc.save(filename)
    print(f"Booklet handout successfully saved as {filename}!")
