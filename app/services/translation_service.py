from __future__ import annotations

import copy
import hashlib
import json
from typing import Any

from redis import Redis

from app.core.config import settings
from app.utils.sarvam_client import sarvam_client


def cache_key(text: str, source_lang: str, target_lang: str) -> str:
    digest = hashlib.sha256(f"{source_lang}:{target_lang}:{text}".encode("utf-8")).hexdigest()
    return f"trans:{digest[:40]}"


async def get_cached_translation(
    text: str,
    target_lang: str,
    source_lang: str,
    redis: Redis,
) -> tuple[str, bool]:
    if not text or not text.strip() or source_lang == target_lang:
        return text, False

    key = cache_key(text, source_lang, target_lang)
    cached = redis.get(key)
    if cached is not None:
        return cached, True

    translated = await sarvam_client.translate(
        text=text,
        target_lang=target_lang,
        source_lang=source_lang,
    )
    redis.setex(key, settings.SARVAM_TRANSLATION_CACHE_TTL, translated)
    return translated, False


async def translate_text(
    text: str,
    target_lang: str,
    source_lang: str,
    redis: Redis,
) -> str:
    translated, _ = await get_cached_translation(text, target_lang, source_lang, redis)
    return translated


async def translate_texts(
    texts: list[str],
    target_lang: str,
    source_lang: str,
    redis: Redis,
) -> list[tuple[str, bool]]:
    if not texts:
        return []

    keys: list[str | None] = []
    misses: list[str] = []
    miss_indexes: list[int] = []
    results: list[tuple[str, bool] | None] = [None] * len(texts)

    for index, text in enumerate(texts):
        if not text or not text.strip() or source_lang == target_lang:
            results[index] = (text, False)
            keys.append(None)
            continue

        key = cache_key(text, source_lang, target_lang)
        keys.append(key)
        cached = redis.get(key)
        if cached is not None:
            results[index] = (cached, True)
        else:
            misses.append(text)
            miss_indexes.append(index)

    if misses:
        translated_misses = await sarvam_client.translate_batch(
            texts=misses,
            target_lang=target_lang,
            source_lang=source_lang,
        )
        for index, translated in zip(miss_indexes, translated_misses):
            key = keys[index]
            if key is not None:
                redis.setex(key, settings.SARVAM_TRANSLATION_CACHE_TTL, translated)
            results[index] = (translated, False)

    return [(text, cached) for text, cached in results if text is not None or cached is not None]


async def translate_survey(survey_detail: dict[str, Any], target_lang: str, redis: Redis) -> dict[str, Any]:
    survey_id = survey_detail.get("id")
    survey_cache_key = f"survey_trans:{survey_id}:{target_lang}"
    cached = redis.get(survey_cache_key)
    if cached is not None:
        return json.loads(cached)

    translated_survey = copy.deepcopy(survey_detail)
    texts: list[str] = []
    locations: list[tuple[str, int | None, int | None]] = []

    texts.append(translated_survey.get("title", ""))
    locations.append(("title", None, None))
    texts.append(translated_survey.get("description") or "")
    locations.append(("description", None, None))

    for question_index, question in enumerate(translated_survey.get("questions", [])):
        texts.append(question.get("question_text", ""))
        locations.append(("question_text", question_index, None))
        for option_index, option in enumerate(question.get("options", [])):
            texts.append(option.get("option_text", ""))
            locations.append(("option_text", question_index, option_index))

    translated_texts = await translate_texts(
        texts=texts,
        target_lang=target_lang,
        source_lang=settings.SARVAM_DEFAULT_SOURCE,
        redis=redis,
    )

    for (translated_text, _cached), (field_name, question_index, option_index) in zip(
        translated_texts, locations
    ):
        if question_index is None:
            translated_survey[field_name] = translated_text
            continue
        if option_index is None:
            translated_survey["questions"][question_index][field_name] = translated_text
            continue
        translated_survey["questions"][question_index]["options"][option_index][field_name] = translated_text

    redis.setex(
        survey_cache_key,
        settings.SARVAM_TRANSLATION_CACHE_TTL,
        json.dumps(translated_survey),
    )
    return translated_survey


async def translate_response_answers(
    answers: list[dict[str, Any]],
    target_lang: str,
    redis: Redis,
) -> list[dict[str, Any]]:
    translated_answers = copy.deepcopy(answers)
    texts: list[str] = []
    indexes: list[int] = []
    translatable_types = {"text_short", "text_long", "open_ended"}

    for index, answer in enumerate(translated_answers):
        question_type = ((answer.get("question") or {}).get("type")) or answer.get("type")
        answer_text = answer.get("answer_text")
        if question_type in translatable_types and isinstance(answer_text, str) and answer_text.strip():
            texts.append(answer_text)
            indexes.append(index)

    translated_texts = await translate_texts(
        texts=texts,
        target_lang=target_lang,
        source_lang=settings.SARVAM_DEFAULT_SOURCE,
        redis=redis,
    )

    for index, (translated_text, _cached) in zip(indexes, translated_texts):
        translated_answers[index]["answer_text"] = translated_text

    return translated_answers


async def detect_and_translate(text: str, target_lang: str, redis: Redis) -> dict[str, str]:
    detected_language = await sarvam_client.detect_language(text)
    translated = await translate_text(
        text=text,
        target_lang=target_lang,
        source_lang=detected_language,
        redis=redis,
    )
    return {
        "original": text,
        "translated": translated,
        "detected_source": detected_language,
    }
