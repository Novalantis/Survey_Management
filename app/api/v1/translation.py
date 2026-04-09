from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user, get_db, get_redis, require_role
from app.schemas.common import ResponseEnvelope, success_response
from app.schemas.response import ResponseDetailOut
from app.schemas.survey import SurveyDetailOut
from app.schemas.translation import (
    BatchTranslateRequest,
    BatchTranslateResponse,
    DetectLanguageRequest,
    DetectLanguageResponse,
    LANGUAGE_NAMES,
    LanguageInfo,
    SupportedLanguagesResponse,
    TranslateRequest,
    TranslateResponse,
    TransliterateRequest,
    TransliterateResponse,
)
from app.services import response_service, survey_service, translation_service
from app.utils.sarvam_client import sarvam_client

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Translation"])


def _supported_languages_payload() -> SupportedLanguagesResponse:
    languages = [
        LanguageInfo(code=code, name=name, native_name=native_name)
        for code, (name, native_name) in LANGUAGE_NAMES.items()
    ]
    return SupportedLanguagesResponse(languages=languages)


@router.get(
    "/languages",
    response_model=ResponseEnvelope[SupportedLanguagesResponse],
    summary="List supported translation languages",
)
async def get_supported_languages() -> dict:
    return success_response(_supported_languages_payload())


@router.post(
    "/translate",
    response_model=ResponseEnvelope[TranslateResponse],
    summary="Translate text",
)
async def translate_text(
    body: TranslateRequest,
    current_user: Any = Depends(get_current_user),
    redis: Redis = Depends(get_redis),
) -> dict:
    del current_user
    source_language = body.source_language
    if source_language is None:
        source_language = await sarvam_client.detect_language(body.text)

    translated_text, cached = await translation_service.get_cached_translation(
        text=body.text,
        target_lang=body.target_language,
        source_lang=source_language,
        redis=redis,
    )
    return success_response(
        TranslateResponse(
            original_text=body.text,
            translated_text=translated_text,
            source_language=source_language,
            target_language=body.target_language,
            cached=cached,
        )
    )


@router.post(
    "/translate/batch",
    response_model=ResponseEnvelope[BatchTranslateResponse],
    summary="Translate a batch of texts",
)
async def translate_text_batch(
    body: BatchTranslateRequest,
    current_user: Any = Depends(get_current_user),
    redis: Redis = Depends(get_redis),
) -> dict:
    del current_user
    source_language = body.source_language
    if source_language is None:
        source_language = settings.SARVAM_DEFAULT_SOURCE

    translations = await translation_service.translate_texts(
        texts=body.texts,
        target_lang=body.target_language,
        source_lang=source_language,
        redis=redis,
    )
    payload = BatchTranslateResponse(
        translations=[
            TranslateResponse(
                original_text=original_text,
                translated_text=translated_text,
                source_language=source_language,
                target_language=body.target_language,
                cached=cached,
            )
            for original_text, (translated_text, cached) in zip(body.texts, translations)
        ],
        target_language=body.target_language,
    )
    return success_response(payload)


@router.post(
    "/detect",
    response_model=ResponseEnvelope[DetectLanguageResponse],
    summary="Detect input language",
)
async def detect_language(body: DetectLanguageRequest, current_user: Any = Depends(get_current_user)) -> dict:
    del current_user
    details = await sarvam_client.detect_language_details(body.text)
    language_code = details["language_code"]
    language_name = LANGUAGE_NAMES.get(language_code, (language_code, language_code))[0]
    return success_response(
        DetectLanguageResponse(
            detected_language=language_code,
            language_name=language_name,
            confidence=details.get("confidence"),
        )
    )


@router.post(
    "/transliterate",
    response_model=ResponseEnvelope[TransliterateResponse],
    summary="Transliterate text",
)
async def transliterate_text(
    body: TransliterateRequest,
    current_user: Any = Depends(get_current_user),
) -> dict:
    del current_user
    transliterated = await sarvam_client.transliterate(
        text=body.text,
        source_lang=body.source_language,
        target_lang=body.target_language,
    )
    return success_response(
        TransliterateResponse(
            original_text=body.text,
            transliterated_text=transliterated,
        )
    )


@router.get(
    "/surveys/{survey_id}/translate",
    response_model=ResponseEnvelope[SurveyDetailOut],
    summary="Get translated survey detail",
)
async def translate_survey(
    survey_id: UUID,
    lang: str = Query(...),
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> dict:
    del current_user
    if lang not in settings.SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language")

    import asyncio

    loop = asyncio.get_running_loop()
    survey = await loop.run_in_executor(None, survey_service.get_survey_detail, survey_id, db)
    survey_payload = SurveyDetailOut.from_orm_instance(survey).model_dump(mode="json")
    translated = await translation_service.translate_survey(survey_payload, lang, redis)
    return success_response(translated)


@router.post(
    "/responses/{response_id}/translate-answers",
    response_model=ResponseEnvelope[ResponseDetailOut],
    summary="Translate open-ended response answers",
)
async def translate_response_answers(
    response_id: UUID,
    lang: str = Query(...),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "survey_supervisor")),
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> dict:
    if lang not in settings.SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language")

    import asyncio

    loop = asyncio.get_running_loop()
    response = await loop.run_in_executor(
        None,
        response_service.get_response_detail,
        response_id,
        current_user,
        db,
    )
    response_payload = ResponseDetailOut.from_orm_instance(response).model_dump(mode="json")
    response_payload["answers"] = await translation_service.translate_response_answers(
        response_payload.get("answers", []),
        lang,
        redis,
    )
    return success_response(response_payload)
