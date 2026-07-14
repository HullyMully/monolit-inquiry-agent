from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, Field


class Category(StrEnum):
    SUPPORT = "support"
    SALES = "sales"
    BILLING = "billing"
    COMPLAINT = "complaint"
    OTHER = "other"


class Priority(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class ProcessingMode(StrEnum):
    RULE_BASED = "rule_based"
    LLM_ENRICHED = "llm_enriched"
    LLM_FALLBACK = "llm_fallback"


class InquiryRequest(BaseModel):
    text: str = Field(min_length=3, max_length=10_000)
    request_id: str = Field(default_factory=lambda: str(uuid4()))


class ProcessingMeta(BaseModel):
    mode: ProcessingMode
    duration_ms: int = Field(ge=0)
    degraded: bool = False
    note: str | None = None


class InquiryResult(BaseModel):
    request_id: str
    category: Category
    priority: Priority
    summary: str
    confidence: float = Field(ge=0, le=1)
    requires_human: bool
    signals: list[str] = Field(default_factory=list)
    meta: ProcessingMeta


class LLMEnrichment(BaseModel):
    category: Category
    summary: str = Field(min_length=1, max_length=500)
    confidence: float = Field(ge=0, le=1)
