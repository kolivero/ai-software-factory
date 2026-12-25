from fastapi.testclient import TestClient

from factory.receiver.app import app


def test_health_check_answers() -> None:
    response = TestClient(app).get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
