import json

import httpx

from .models import LLMEnrichment
from .settings import Settings


SYSTEM_PROMPT = """Ты классификатор русскоязычных обращений клиентов.
Верни только JSON с полями:
- category: support | sales | billing | complaint | other
- summary: краткая нейтральная суть обращения, максимум 2 предложения
- confidence: число от 0 до 1
Не добавляй фактов, которых нет в исходном тексте.
"""


class OpenAICompatibleEnricher:
    """Небольшой клиент для любого OpenAI-compatible chat completions API."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def enrich(self, text: str) -> LLMEnrichment:
        endpoint = self._settings.openai_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self._settings.openai_model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self._settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=self._settings.ai_timeout_seconds) as client:
            response = await client.post(endpoint, headers=headers, json=payload)
            response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]
        return LLMEnrichment.model_validate(json.loads(content))
