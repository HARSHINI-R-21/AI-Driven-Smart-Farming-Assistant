
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List, Optional, Literal
from uuid import UUID
import unicodedata


class QuestionRequest(BaseModel):
    """Request model for farmer questions."""

    question: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Farmer's agricultural question"
    )

    language: str = Field(
        default="en",
        description="Selected language: en, ta, hi, kn"
    )

    language_hint: Optional[str] = Field(
        default=None,
        description="Optional language hint from voice transcription"
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    @field_validator("question", mode="before")
    @classmethod
    def sanitize_question(cls, value):
        """Remove unwanted control characters and normalize spaces."""

        if not isinstance(value, str):
            return value

        cleaned = "".join(
            " " if unicodedata.category(char) == "Cc" else char
            for char in value
        )

        return " ".join(cleaned.split())

    @field_validator("language")
    @classmethod
    def validate_language(cls, value):
        """Allow only supported languages."""

        value = value.lower().strip()

        allowed_languages = {"en", "ta", "hi", "kn"}

        if value not in allowed_languages:
            raise ValueError(
                "Unsupported language. Choose en, ta, hi, or kn."
            )

        return value

    @field_validator("language_hint")
    @classmethod
    def validate_language_hint(cls, value):
        """Validate an optional detected language hint."""

        if value is None:
            return None

        value = value.lower().strip()

        allowed_languages = {"en", "ta", "hi", "kn"}

        if value not in allowed_languages:
            raise ValueError(
                "Unsupported language hint. Choose en, ta, hi, or kn."
            )

        return value


class CitationResponse(BaseModel):
    """Structured agricultural source citation."""

    rank: int
    chunk_id: str
    crop: str
    topic: str
    source: str
    source_pdf_page: str
    section: Optional[str] = None


class QuestionResponse(BaseModel):
    """Response returned by the Smart Farming API."""

    success: bool
    response_id: UUID
    question: str
    language: str
    language_name: str
    detected_crop: Optional[str] = None
    answer: str
    citations: List[CitationResponse] = Field(
        default_factory=list
    )
    retrieved_chunks: int
    review_status: Literal[
        "needs_review",
        "no_review_needed"
    ]
    review_reasons: List[str] = Field(
        default_factory=list
    )
    message: Optional[str] = None
class FeedbackRequest(BaseModel):
    """Request model for farmer response feedback."""

    response_id: UUID = Field(
        ...,
        description="Unique ID of the AI response"
    )

    rating: Literal["helpful", "not_helpful"] = Field(
        ...,
        description="Farmer's feedback rating"
    )