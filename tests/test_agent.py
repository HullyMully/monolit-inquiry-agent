import asyncio

from inquiry_agent import InquiryAgent, InquiryRequest
from inquiry_agent.models import Category, Priority, ProcessingMode
from inquiry_agent.settings import Settings


def process(text: str):
    agent = InquiryAgent(Settings(ai_enabled=False))
    return asyncio.run(agent.process(InquiryRequest(text=text, request_id="test-1")))


def test_support_request_is_classified_and_escalated() -> None:
    result = process(
        "После обновления личный кабинет не открывается, появляется ошибка 500. "
        "Срочно помогите: сотрудники не могут работать."
    )

    assert result.category is Category.SUPPORT
    assert result.priority is Priority.URGENT
    assert result.requires_human is True
    assert result.meta.mode is ProcessingMode.RULE_BASED
    assert result.request_id == "test-1"


def test_billing_request_has_structured_result() -> None:
    result = process("С карты дважды списали оплату за тариф. Нужен возврат и чек.")

    assert result.category is Category.BILLING
    assert result.priority is Priority.NORMAL
    assert result.confidence >= 0.7
    assert any(signal.startswith("billing:") for signal in result.signals)


def test_complaint_is_sent_to_human() -> None:
    result = process("Я недоволен качеством услуги и хочу оставить жалобу.")

    assert result.category is Category.COMPLAINT
    assert result.priority is Priority.HIGH
    assert result.requires_human is True


def test_unknown_request_uses_safe_fallback() -> None:
    result = process("Хотел уточнить информацию по нашему вчерашнему разговору.")

    assert result.category is Category.OTHER
    assert result.priority is Priority.LOW
    assert result.requires_human is True
    assert result.summary
