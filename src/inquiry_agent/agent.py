from time import perf_counter

from .llm import OpenAICompatibleEnricher
from .models import (
    Category,
    InquiryRequest,
    InquiryResult,
    ProcessingMeta,
    ProcessingMode,
)
from .rules import classify_with_rules, summarize_with_rules
from .settings import Settings


class InquiryAgent:
    """Оркестратор: надёжные правила + опциональное LLM-обогащение."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings()
        self._enricher = (
            OpenAICompatibleEnricher(self.settings) if self.settings.can_use_ai else None
        )

    async def process(self, request: InquiryRequest) -> InquiryResult:
        started = perf_counter()
        decision = classify_with_rules(request.text)
        category = decision.category
        summary = summarize_with_rules(request.text)
        confidence = decision.confidence
        mode = ProcessingMode.RULE_BASED
        degraded = False
        note: str | None = None

        if self._enricher is not None:
            try:
                enrichment = await self._enricher.enrich(request.text)
                category = enrichment.category
                summary = enrichment.summary
                confidence = enrichment.confidence
                mode = ProcessingMode.LLM_ENRICHED
            except Exception as exc:  # API недоступен — сервис продолжает работать.
                mode = ProcessingMode.LLM_FALLBACK
                degraded = True
                note = f"LLM недоступен, использован rule-based fallback: {type(exc).__name__}"

        requires_human = (
            category is Category.COMPLAINT
            or decision.priority.value in {"high", "urgent"}
            or confidence < 0.6
        )
        duration_ms = max(0, int((perf_counter() - started) * 1000))

        return InquiryResult(
            request_id=request.request_id,
            category=category,
            priority=decision.priority,
            summary=summary,
            confidence=round(confidence, 2),
            requires_human=requires_human,
            signals=decision.signals,
            meta=ProcessingMeta(
                mode=mode,
                duration_ms=duration_ms,
                degraded=degraded,
                note=note,
            ),
        )
