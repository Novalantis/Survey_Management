from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class SarvamClient:
    def __init__(self) -> None:
        self.base_url = settings.SARVAM_BASE_URL.rstrip("/")
        self.api_key = settings.SARVAM_API_KEY
        self.session = httpx.AsyncClient(timeout=10.0)
        self.enabled = bool(settings.SARVAM_API_KEY)

    async def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        if not self.enabled:
            return None

        try:
            response = await self.session.post(
                f"{self.base_url}{path}",
                headers={"api-subscription-key": self.api_key},
                json=payload,
            )
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            logger.warning("Sarvam API request failed for %s: %s", path, exc)
            return None

    async def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = settings.SARVAM_DEFAULT_SOURCE,
    ) -> str:
        if not self.enabled:
            return text
        if not text or not text.strip():
            return text
        if source_lang == target_lang:
            return text

        payload = {
            "input": text,
            "source_language_code": source_lang,
            "target_language_code": target_lang,
            "speaker_gender": settings.SARVAM_SPEAKER_GENDER,
            "mode": settings.SARVAM_TRANSLATION_MODE,
            "model": "mayura:v1",
            "enable_preprocessing": True,
        }
        data = await self._post("/translate", payload)
        return data.get("translated_text", text) if data else text

    async def translate_batch(
        self,
        texts: list[str],
        target_lang: str,
        source_lang: str = settings.SARVAM_DEFAULT_SOURCE,
    ) -> list[str]:
        tasks = [
            self.translate(text=text, target_lang=target_lang, source_lang=source_lang)
            for text in texts
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        translated: list[str] = []
        for original, result in zip(texts, results):
            if isinstance(result, Exception):
                logger.warning("Sarvam batch translation failed: %s", result)
                translated.append(original)
            else:
                translated.append(result)
        return translated

    async def detect_language_details(self, text: str) -> dict[str, Any]:
        if not self.enabled or not text or not text.strip():
            return {
                "language_code": settings.SARVAM_DEFAULT_SOURCE,
                "confidence": None,
            }

        data = await self._post(
            "/text-analytics/detect-language",
            {"input": text},
        )
        if not data:
            return {
                "language_code": settings.SARVAM_DEFAULT_SOURCE,
                "confidence": None,
            }
        return {
            "language_code": data.get("language_code", settings.SARVAM_DEFAULT_SOURCE),
            "confidence": data.get("confidence"),
        }

    async def detect_language(self, text: str) -> str:
        details = await self.detect_language_details(text)
        return details["language_code"]

    async def transliterate(self, text: str, source_lang: str, target_lang: str) -> str:
        if not self.enabled or not text or not text.strip():
            return text
        if source_lang == target_lang:
            return text

        data = await self._post(
            "/transliterate",
            {
                "input": text,
                "source_language_code": source_lang,
                "target_language_code": target_lang,
            },
        )
        return data.get("transliterated_text", text) if data else text

    async def close(self) -> None:
        await self.session.aclose()


sarvam_client = SarvamClient()
