import json
from pathlib import Path
from typing import Dict, List

import pytest

from src.bible_generate_json.bible_dataset_service import (
    BibleLanguage,
    CatholicEnglishBibleBook,
    CatholicReadingBookVerse,
    parse_bible_verse,
    retrieve_bible_passage,
)


@pytest.mark.unit()
def test_parse_bible_verse() -> None:
    expected_test_bible_verses_objects: Dict[str, List[CatholicReadingBookVerse]] = {
        "2 Timothy 1:1": [
            CatholicReadingBookVerse(book=CatholicEnglishBibleBook.SECOND_TIMOTHY, chapter=1, verse=v)
            for v in range(1, 2)
        ],
        "Matthew 5:3-12": [
            CatholicReadingBookVerse(book=CatholicEnglishBibleBook.MATTHEW, chapter=5, verse=v) for v in range(3, 13)
        ],
        "Ezekiel 34:11-12, 15-17": [
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.EZEKIEL, chapter=34, verse=v)
                for v in range(11, 13)
            ],
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.EZEKIEL, chapter=34, verse=v)
                for v in range(15, 18)
            ],
        ],
        "Revelation 18:1-2, 21-23; 19:4a-7b, 9": [
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=18, verse=v)
                for v in range(1, 3)
            ],
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=18, verse=v)
                for v in range(21, 24)
            ],
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=19, verse=v)
                for v in range(4, 8)
            ],
            CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=19, verse=9),
        ],
        "Revelation 18:1-2, 21-23; 19:1-3, 9a": [
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=18, verse=v)
                for v in range(1, 3)
            ],
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=18, verse=v)
                for v in range(21, 24)
            ],
            *[
                CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=19, verse=v)
                for v in range(1, 4)
            ],
            CatholicReadingBookVerse(book=CatholicEnglishBibleBook.REVELATION, chapter=19, verse=9),
        ],
    }

    for test_bible_verse, expected_result in expected_test_bible_verses_objects.items():
        print(test_bible_verse)
        actual_results = parse_bible_verse(test_bible_verse)
        assert len(actual_results) > 0, "ERROR: Expected 'actual_result' list to be non-empty"

        for i, actual_result_value in enumerate(actual_results):
            assert actual_result_value in expected_result, (
                "ERROR: Expected 'actual_result_value' to be one of the valid list entries in 'expected_result'"
            )
            assert actual_result_value == expected_result[i], (
                "ERROR: Expected 'actual_result_value' to be equal to the chronological list entry in 'expected_result'"
            )

            assert actual_result_value.book in CatholicEnglishBibleBook, (
                "ERROR: Expected 'actual_result_value.book' to be a recognized/valid 'CatholicEnglishBibleBook'"
            )
            assert actual_result_value.chapter > 0, "ERROR: Expected 'actual_result_value.chapter' to be non-negative"
            assert actual_result_value.verse > 0, "ERROR: Expected 'actual_result_value.verse' to be non-negative"


@pytest.mark.unit()
def test_retrieve_bible_passage() -> None:
    expected_passages: Dict[str, str] = {
        "2 Timothy 1:1": (
            "\n[1] Paul, an apostle of Christ Jesus by the will of God for the promise of life in Christ Jesus, \n"
        ),
        "Matthew 5:3-12": (
            "\n"
            "[3] “Blessed are the poor in spirit, for theirs is the kingdom of heaven. \n"
            "[4] Blessed are they who mourn, for they will be comforted. \n"
            "[5] Blessed are the meek, for they will inherit the land. \n"
            "[6] Blessed are they who hunger and thirst for righteousness, for they will be satisfied. \n"
            "[7] Blessed are the merciful, for they will be shown mercy. \n"
            "[8] Blessed are the clean of heart, for they will see God. \n"
            "[9] Blessed are the peacemakers, for they will be called children of God. \n"
            "[10] Blessed are they who are persecuted for the sake of righteousness, for theirs is the kingdom of heaven. \n"
            "[11] Blessed are you when they insult you and persecute you and utter every kind of evil against you [falsely] because of me. \n"
            "[12] Rejoice and be glad, for your reward will be great in heaven. Thus they persecuted the prophets who were before you. \n"
        ),
        "Ezekiel 34:11-12, 15-17": (
            "\n"
            "[11] For thus says the Lord God: Look! I myself will search for my sheep and examine them. \n"
            "[12] As a shepherd examines his flock while he himself is among his scattered sheep, so will I examine my sheep. I will deliver them from every place where they were scattered on the day of dark clouds. \n"
            "[15] I myself will pasture my sheep; I myself will give them rest—oracle of the Lord God. \n"
            "[16] The lost I will search out, the strays I will bring back, the injured I will bind up, and the sick I will heal; but the sleek and the strong I will destroy. I will shepherd them in judgment. \n"
            "[17] As for you, my flock, thus says the Lord God: I will judge between one sheep and another, between rams and goats. \n"
        ),
        "Revelation 18:1-2, 21-23; 19:4a-7b, 9": (
            "\n"
            "[1] After this I saw another angel coming down from heaven, having great authority, and the earth became illumined by his splendor. \n"
            "[2] He cried out in a mighty voice: “Fallen, fallen is Babylon the great. She has become a haunt for demons. She is a cage for every unclean spirit, a cage for every unclean bird, [a cage for every unclean] and disgusting [beast]. \n"
            "[21] A mighty angel picked up a stone like a huge millstone and threw it into the sea and said: “With such force will Babylon the great city be thrown down, and will never be found again. \n"
            "[22] No melodies of harpists and musicians, flutists and trumpeters, will ever be heard in you again. No craftsmen in any trade will ever be found in you again. No sound of the millstone will ever be heard in you again. \n"
            "[23] No light from a lamp will ever be seen in you again. No voices of bride and groom will ever be heard in you again. Because your merchants were the great ones of the world, all nations were led astray by your magic potion. \n"
            "[4] The twenty-four elders and the four living creatures fell down and worshiped God who sat on the throne, saying, “Amen. Alleluia.” \n"
            "[5] A voice coming from the throne said: “Praise our God, all you his servants, [and] you who revere him, small and great.” \n"
            "[6] Then I heard something like the sound of a great multitude or the sound of rushing water or mighty peals of thunder, as they said: “Alleluia! The Lord has established his reign, [our] God, the almighty. \n"
            "[7] Let us rejoice and be glad and give him glory. For the wedding day of the Lamb has come, his bride has made herself ready. \n"
            "[9] Then the angel said to me, “Write this: Blessed are those who have been called to the wedding feast of the Lamb.” And he said to me, “These words are true; they come from God.” \n"
        ),
    }

    for reference, expected_passage in expected_passages.items():
        verses = parse_bible_verse(reference)
        actual_passage = retrieve_bible_passage(verses)
        assert isinstance(actual_passage, str)
        assert actual_passage == expected_passage


@pytest.mark.unit()
def test_retrieve_bible_passage_multiple_books_returns_empty() -> None:
    mixed_verses = [
        CatholicReadingBookVerse(book=CatholicEnglishBibleBook.GENESIS, chapter=1, verse=1),
        CatholicReadingBookVerse(book=CatholicEnglishBibleBook.MATTHEW, chapter=1, verse=1),
    ]
    assert retrieve_bible_passage(mixed_verses) == ""


@pytest.mark.unit()
def test_retrieve_bible_passage_uses_bible_language(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    books_dir = tmp_path / "src" / "bible_generate_json" / "vietnamese" / "generated_data" / "books"
    books_dir.mkdir(parents=True)
    book_payload = {
        "book": "2 Ti-mô-thê",
        "chapters": [
            {
                "chapter": 1,
                "verses": [
                    {
                        "verse": 1,
                        "text": "Tôi là Phao-lô, Tông Đồ của Đức Ki-tô Giê-su.",
                    }
                ],
            }
        ],
    }
    (books_dir / "2Timothy.json").write_text(json.dumps(book_payload, ensure_ascii=False), encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    verses = [CatholicReadingBookVerse(book=CatholicEnglishBibleBook.SECOND_TIMOTHY, chapter=1, verse=1)]
    actual_passage = retrieve_bible_passage(verses, bible_language=BibleLanguage.VIETNAMESE)
    assert actual_passage == "\n[1] Tôi là Phao-lô, Tông Đồ của Đức Ki-tô Giê-su. \n"
