from fastapi.testclient import TestClient

from inquiry_agent.api import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "ai_enabled": False}


def test_process_endpoint_returns_json_contract() -> None:
    response = client.post(
        "/v1/process",
        json={
            "request_id": "api-test",
            "text": "Подскажите стоимость тарифа и как заказать демонстрацию.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["request_id"] == "api-test"
    assert payload["category"] == "sales"
    assert payload["priority"] == "normal"
    assert payload["meta"]["mode"] == "rule_based"
