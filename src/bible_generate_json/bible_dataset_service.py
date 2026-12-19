import json
import os
import re
from enum import StrEnum
from typing import List, cast

from pydantic import BaseModel, field_validator

from src.bible_generate_json.english.english_catholic_bible_books import (
    CatholicEnglishBibleBook,
    normalize_english_book_name,
)


class BibleLanguage(StrEnum):
    ENGLISH = "english"
    VIETNAMESE = "vietnamese"


class CatholicReadingBookVerse(BaseModel):
    book: CatholicEnglishBibleBook
    chapter: int
    verse: int

    @field_validator("book", mode="before")
    @classmethod
    def validate_and_normalize_book(cls, value: str) -> str:
        if isinstance(value, str):
            return normalize_english_book_name(value)
        return value


def _extract_verse_num(verse_str: str) -> int:
    verse_num_match = re.match(r"^\d+", verse_str.strip())
    if verse_num_match is None:
        return 0
    return int(verse_num_match.group())


def parse_bible_verse(english_verse: str) -> List[CatholicReadingBookVerse]:
    catholic_reading_book_verses: List[CatholicReadingBookVerse] = []

    print("Original Bible Verse:", english_verse)
    # Separate book title from chapter/verse reference
    verse_parts = cast(List[str], re.split(r"\s+(?=\d+(?:[:\-—–]|$))", english_verse.strip(), maxsplit=1))
    english_book = verse_parts[0]
    remaining_reference = ""
    if len(verse_parts) > 1:
        remaining_reference = verse_parts[1]

    # Tokenize the chapter and verse subsections
    remaining_english_bible_parts = cast(List[str], re.split(r"[,;\s]+", remaining_reference.strip()))
    print("Book:", english_book)
    print("Remaining Bible Parts:", remaining_english_bible_parts)

    prev_english_chapter = -1
    for remaining_english_bible_part in remaining_english_bible_parts:
        print(remaining_english_bible_part)

        remaining_english_bible_part_subsections = remaining_english_bible_part.split(":")
        if len(remaining_english_bible_part_subsections) > 2:
            print(
                "Error: There should be at most two parts - <chapter>:<verse(s)>, so we will NOT parse this sub-section without this requirement"
            )
            continue
        elif len(remaining_english_bible_part_subsections) == 2:
            prev_english_chapter = int(remaining_english_bible_part_subsections[0])
            print("Current English Chapter:", prev_english_chapter)

            if "-" not in remaining_english_bible_part_subsections[1]:  # Single-Verse
                catholic_reading_book_verses.append(
                    CatholicReadingBookVerse(
                        book=english_book,
                        chapter=prev_english_chapter,
                        verse=_extract_verse_num(remaining_english_bible_part_subsections[1]),
                    )
                )
                continue

            english_bible_verses_for_chapter: List[int] = list(
                map(_extract_verse_num, remaining_english_bible_part_subsections[1].split("-"))
            )
            print(english_bible_verses_for_chapter)
            lower_verse_num, upper_verse_num = english_bible_verses_for_chapter[0], english_bible_verses_for_chapter[1]
            for verse_num in range(lower_verse_num, upper_verse_num + 1):
                catholic_reading_book_verses.append(
                    CatholicReadingBookVerse(book=english_book, chapter=prev_english_chapter, verse=verse_num)
                )
        else:  # len(remaining_english_bible_part_subsections) == 1
            if prev_english_chapter <= 0:
                print(
                    "Error: There should be a previously associated English Bible chapter here, so we will NOT parse this sub-section without this requirement"
                )
                continue
            print(remaining_english_bible_part_subsections[0])

            if "-" not in remaining_english_bible_part_subsections[0]:  # Single-Verse
                catholic_reading_book_verses.append(
                    CatholicReadingBookVerse(
                        book=english_book,
                        chapter=prev_english_chapter,
                        verse=_extract_verse_num(remaining_english_bible_part_subsections[0]),
                    )
                )
                continue

            english_bible_verses_for_chapter = list(
                map(_extract_verse_num, remaining_english_bible_part_subsections[0].split("-"))
            )
            print(english_bible_verses_for_chapter)
            lower_verse_num, upper_verse_num = english_bible_verses_for_chapter[0], english_bible_verses_for_chapter[1]
            for verse_num in range(lower_verse_num, upper_verse_num + 1):
                catholic_reading_book_verses.append(
                    CatholicReadingBookVerse(book=english_book, chapter=prev_english_chapter, verse=verse_num)
                )
    return catholic_reading_book_verses


def retrieve_bible_passage(
    all_bible_verses: List[CatholicReadingBookVerse],
    bible_language: BibleLanguage = BibleLanguage.ENGLISH,
) -> str:
    bible_passage_output = ""

    unique_books = dict.fromkeys(v.book for v in all_bible_verses)
    if len(unique_books.items()) > 1:
        print(
            "Error: There should only be one book referenced per bible passage, so we will NOT retrieve the bible passage without this requirement"
        )
        return bible_passage_output

    unique_bible_passage_book = list(unique_books.keys())[0]
    with open(
        f"{os.getcwd()}/src/bible_generate_json/{bible_language}/generated_data/books/{unique_bible_passage_book.json_filename}",
        mode="r",
        encoding="utf-8",
    ) as book_file:
        data = json.load(book_file)
        bible_passage_output += "\n"
        for bible_verse_content in all_bible_verses:
            chapter, verse = bible_verse_content.chapter, bible_verse_content.verse
            bible_verse = str(data["chapters"][chapter - 1]["verses"][verse - 1]["text"])
            print(f"Bible Verse ({unique_bible_passage_book} {chapter}:{verse}):", bible_verse)
            bible_passage_output += f"[{verse}] {bible_verse} \n"

    return bible_passage_output
