from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from app.core.config import settings


LANGUAGE_NAMES = {
    "en-IN": ("English", "English"),
    "hi-IN": ("Hindi", "हिन्दी"),
    "bn-IN": ("Bengali", "বাংলা"),
    "gu-IN": ("Gujarati", "ગુજરાતી"),
    "kn-IN": ("Kannada", "ಕನ್ನಡ"),
    "ml-IN": ("Malayalam", "മലയാളം"),
    "mr-IN": ("Marathi", "मराठी"),
    "od-IN": ("Odia", "ଓଡ଼ିଆ"),
    "pa-IN": ("Punjabi", "ਪੰਜਾਬੀ"),
    "ta-IN": ("Tamil", "தமிழ்"),
    "te-IN": ("Telugu", "తెలుగు"),
}


def _validate_language_code(value: str) -> str:
    if value not in settings.SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language")
    return value


class TranslateRequest(BaseModel):
    text: str = Field(..., max_length=5000)
    target_language: str
    source_language: str | None = None

    @field_validator("target_language", "source_language")
    @classmethod
    def validate_language(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return _validate_language_code(value)


class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    cached: bool


class BatchTranslateRequest(BaseModel):
    texts: list[str] = Field(..., max_length=50)
    target_language: str
    source_language: str | None = None

    @field_validator("target_language", "source_language")
    @classmethod
    def validate_language(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return _validate_language_code(value)


class BatchTranslateResponse(BaseModel):
    translations: list[TranslateResponse]
    target_language: str


class DetectLanguageRequest(BaseModel):
    text: str


class DetectLanguageResponse(BaseModel):
    detected_language: str
    language_name: str
    confidence: float | None


class TransliterateRequest(BaseModel):
    text: str
    source_language: str
    target_language: str

    @field_validator("source_language", "target_language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        return _validate_language_code(value)


class TransliterateResponse(BaseModel):
    original_text: str
    transliterated_text: str


class LanguageInfo(BaseModel):
    code: str
    name: str
    native_name: str


class SupportedLanguagesResponse(BaseModel):
    languages: list[LanguageInfo]
