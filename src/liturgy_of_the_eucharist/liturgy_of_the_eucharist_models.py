from enum import StrEnum
from typing import List, Optional, TypedDict, Union

from pydantic import BaseModel


class LiturgyOfTheEucharistLanguage(StrEnum):
    ENGLISH = "English"
    VIETNAMESE = "Vietnamese"
    CUSTOM = "Custom"


class LiturgyOfTheEucharistTextByYear(TypedDict):
    A: str
    B: str
    C: str


class LiturgyOfTheEucharistCelebrantCongregationResponseSeparatedByLiturgicalYear(TypedDict):
    Celebrant: str
    Congregation: LiturgyOfTheEucharistTextByYear


class LiturgyOfTheEucharistCelebrantCongregationResponse(TypedDict):
    Celebrant: str
    Congregation: str


class LiturgyOfTheEucharistTitleContentResponse(TypedDict):
    title: str
    content: Union[
        str,
        LiturgyOfTheEucharistCelebrantCongregationResponse,
        LiturgyOfTheEucharistCelebrantCongregationResponseSeparatedByLiturgicalYear,
    ]


LiturgyOfTheEucharistResponse = Union[
    LiturgyOfTheEucharistTitleContentResponse,
    LiturgyOfTheEucharistCelebrantCongregationResponse,
]


class LiturgyOfTheEucharistSection(BaseModel):
    """Normalized Liturgy of the Eucharist section with an optional heading and formatted body text."""

    title: Optional[str] = None
    body: str


class LiturgyOfTheEucharistContent(BaseModel):
    """Ordered Liturgy of the Eucharist sections for Mass booklet generation."""

    language: LiturgyOfTheEucharistLanguage = LiturgyOfTheEucharistLanguage.VIETNAMESE
    sections: List[LiturgyOfTheEucharistSection]
