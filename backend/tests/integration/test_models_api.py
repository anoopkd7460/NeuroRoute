import pytest

from app.core.config import Settings
from app.models.registry import build_registry


@pytest.fixture(autouse=True)
def mock_registry(monkeypatch):
    settings = Settings(
        _env_file=None,
        FAST_MODEL_ID="test-fast",
        STRONG_MODEL_ID="test-strong"
    )

    registry = build_registry(settings)

    monkeypatch.setattr(
        "app.api.routes.models.get_model_registry",
        lambda: registry
    )


def test_models_endpoint(client):
    response = client.get("/api/models")

    assert response.status_code == 200


def test_models_count(client):
    response = client.get("/api/models")

    assert response.json()["count"] == 2


def test_model_response_structure(client):
    response = client.get("/api/models")

    model = response.json()["models"][0]

    assert "model_id" in model
    assert "provider" in model
    assert "model_tier" in model
    assert "capabilities" in model
    assert "input_token_price" in model
    assert "output_token_price" in model


def test_model_tiers(client):
    response = client.get("/api/models")

    tiers = {
        model["model_tier"]
        for model in response.json()["models"]
    }

    assert tiers == {"FAST", "STRONG"}