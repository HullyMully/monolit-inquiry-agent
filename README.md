# AI-агент для обработки текстовых обращений

Тестовое задание для позиции «Инженер по автоматизации (Junior)» в «Монолит Истейт». Выбран **кейс 1**.

Агент принимает текст, определяет тип и приоритет обращения, кратко суммирует его и возвращает валидированный JSON. Базовый сценарий полностью работает локально без внешних сервисов. При наличии API-ключа можно включить LLM-обогащение; если модель недоступна, сервис автоматически возвращается к rule-based обработке.

![Схема flow](docs/flow.svg)

Исходник схемы для diagrams.net: [`docs/flow.drawio`](docs/flow.drawio).

## Что реализовано

- REST API на FastAPI: `POST /v1/process` и `GET /health`;
- CLI для быстрой локальной проверки;
- категории `support`, `sales`, `billing`, `complaint`, `other`;
- приоритеты `low`, `normal`, `high`, `urgent`;
- краткая суммаризация и список сработавших сигналов;
- `requires_human` для жалоб, срочных и неуверенно распознанных обращений;
- опциональный OpenAI-compatible LLM с валидацией ответа через Pydantic;
- устойчивый fallback, если LLM недоступна;
- unit-тесты ключевых сценариев.

## Быстрый запуск

Требуется Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
uvicorn inquiry_agent.api:app --reload
```

Swagger UI: <http://127.0.0.1:8000/docs>

Проверка API:

```bash
curl -X POST http://127.0.0.1:8000/v1/process \
  -H 'Content-Type: application/json' \
  -d @examples/request.json
```

Проверка через CLI:

```bash
inquiry-agent --text 'С карты дважды списали оплату за тариф. Нужен возврат.'
```

Тесты:

```bash
pytest -q
```

## Пример входа

```json
{
  "request_id": "demo-001",
  "text": "После обновления личный кабинет не открывается, появляется ошибка 500. Срочно помогите: сотрудники не могут работать."
}
```

## Пример выхода

```json
{
  "request_id": "demo-001",
  "category": "support",
  "priority": "urgent",
  "summary": "После обновления личный кабинет не открывается, появляется ошибка 500. Срочно помогите: сотрудники не могут работать.",
  "confidence": 0.92,
  "requires_human": true,
  "signals": [
    "support:ошибк",
    "support:не открывается",
    "priority:urgent"
  ],
  "meta": {
    "mode": "rule_based",
    "duration_ms": 0,
    "degraded": false,
    "note": null
  }
}
```

Полные примеры: [`examples/request.json`](examples/request.json) и [`examples/response.json`](examples/response.json).

## Где используется AI

LLM оправдана для неоднозначной семантической классификации и более качественной краткой суммаризации. Детерминированные части — валидация, приоритет, сигналы эскалации и JSON-контракт — остаются в коде: это делает поведение проверяемым и устойчивым.

По умолчанию `AI_ENABLED=false`, поэтому проект запускается без ключей. Для LLM-режима:

```env
AI_ENABLED=true
OPENAI_API_KEY=...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4.1-mini
```

Поддерживается любой совместимый endpoint `chat/completions`. Секреты не хранятся в репозитории.

## Что реально работает и что упрощено

Реально работают API, CLI, классификация, приоритизация, суммаризация, JSON-валидация, эскалация и fallback. LLM-вызов также реализован, но выключен по умолчанию, чтобы проверяющий мог запустить проект без внешнего аккаунта.

CRM, очередь сообщений и долговременное хранение не подключены: для тестового кейса они не требовались. Точки расширения очевидны — результат `InquiryResult` можно отправить в CRM/БД/очередь без изменения логики агента.

## Структура

```text
src/inquiry_agent/
├── agent.py       # оркестрация и fallback
├── api.py         # FastAPI
├── cli.py         # CLI
├── llm.py         # OpenAI-compatible клиент
├── models.py      # входной/выходной JSON-контракт
├── rules.py       # детерминированная классификация
└── settings.py    # конфигурация из окружения
```
