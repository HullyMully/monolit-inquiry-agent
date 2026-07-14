import re
from dataclasses import dataclass

from .models import Category, Priority


CATEGORY_KEYWORDS: dict[Category, tuple[str, ...]] = {
    Category.COMPLAINT: (
        "жалоб",
        "недоволен",
        "недовольна",
        "обман",
        "претензи",
        "верните деньги",
    ),
    Category.BILLING: (
        "оплат",
        "счет",
        "счёт",
        "платеж",
        "платёж",
        "списал",
        "возврат",
        "чек",
    ),
    Category.SUPPORT: (
        "ошибк",
        "не работает",
        "не открывается",
        "сломал",
        "доступ",
        "парол",
        "авторизац",
        "поддержк",
    ),
    Category.SALES: (
        "купить",
        "стоимость",
        "цена",
        "тариф",
        "демо",
        "подключить",
        "заказать",
        "консультац",
    ),
}

URGENT_MARKERS = (
    "срочно",
    "немедленно",
    "критично",
    "авария",
    "прямо сейчас",
)

HIGH_MARKERS = (
    "как можно скорее",
    "сегодня",
    "не могу работать",
    "остановлена работа",
)


@dataclass(frozen=True)
class RuleDecision:
    category: Category
    priority: Priority
    confidence: float
    signals: list[str]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def classify_with_rules(text: str) -> RuleDecision:
    normalized = normalize(text)
    scores: dict[Category, int] = {}
    matched: list[str] = []

    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = [keyword for keyword in keywords if keyword in normalized]
        scores[category] = len(hits)
        matched.extend(f"{category.value}:{keyword}" for keyword in hits)

    precedence = (
        Category.COMPLAINT,
        Category.BILLING,
        Category.SUPPORT,
        Category.SALES,
    )
    best = max(precedence, key=lambda category: (scores[category], -precedence.index(category)))
    best_score = scores[best]
    category = best if best_score else Category.OTHER

    if any(marker in normalized for marker in URGENT_MARKERS):
        priority = Priority.URGENT
        matched.append("priority:urgent")
    elif any(marker in normalized for marker in HIGH_MARKERS) or category is Category.COMPLAINT:
        priority = Priority.HIGH
        matched.append("priority:high")
    elif category is Category.OTHER:
        priority = Priority.LOW
    else:
        priority = Priority.NORMAL

    if best_score == 0:
        confidence = 0.45
    else:
        runner_up = sorted(scores.values(), reverse=True)[1]
        margin = best_score - runner_up
        confidence = min(0.97, 0.62 + 0.1 * best_score + 0.05 * margin)

    return RuleDecision(
        category=category,
        priority=priority,
        confidence=round(confidence, 2),
        signals=matched,
    )


def summarize_with_rules(text: str, max_length: int = 240) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    summary = " ".join(sentences[:2]).strip()
    if len(summary) <= max_length:
        return summary
    return summary[: max_length - 1].rstrip(" ,;:-") + "…"
