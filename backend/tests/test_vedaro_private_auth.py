import pytest
from fastapi import HTTPException
from app.api.routes.inference import require_private_service


@pytest.mark.parametrize("header", [None, "Bearer wrong", "Basic " + "a" * 32])
def test_invalid_service_token(monkeypatch, header):
    monkeypatch.setenv("VEDARO_SERVICE_TOKEN", "a" * 32)
    with pytest.raises(HTTPException) as exc:
        require_private_service(header)
    assert exc.value.status_code == 401


def test_missing_configuration(monkeypatch):
    monkeypatch.delenv("VEDARO_SERVICE_TOKEN", raising=False)
    with pytest.raises(HTTPException) as exc:
        require_private_service(None)
    assert exc.value.status_code == 503


def test_valid_service_token(monkeypatch):
    monkeypatch.setenv("VEDARO_SERVICE_TOKEN", "a" * 32)
    assert require_private_service("Bearer " + "a" * 32) is None


def test_private_router_end_to_end(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api.routes.inference import router, get_inference_service
    from unittest.mock import Mock
    monkeypatch.setenv("VEDARO_SERVICE_TOKEN", "a" * 32)
    app = FastAPI()
    app.include_router(router, prefix="/api")
    service = Mock()
    app.dependency_overrides[get_inference_service] = lambda: service
    client = TestClient(app)
    payload = {"prompt": "Synthetic sales", "modality": "TEXT"}
    assert client.post("/api/inference", json=payload).status_code == 401
    service.execute.assert_not_called()
    # A sentinel exception confirms authenticated dispatch without invoking Groq.
    service.execute.side_effect = HTTPException(status_code=418, detail="Synthetic dispatch")
    response = client.post("/api/inference", json=payload,
                           headers={"Authorization": "Bearer " + "a" * 32})
    assert response.status_code == 418
    service.execute.assert_called_once()
