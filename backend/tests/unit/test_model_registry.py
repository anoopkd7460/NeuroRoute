import pytest

from app.core.config import Settings
from app.models.capabilities import (
    ModelCapability,
    ModelTier
)

from app.models.registry import build_registry


@pytest.fixture
def registry():
    settings = Settings(
        _env_file=None,
        FAST_MODEL_ID="test-fast",
        STRONG_MODEL_ID="test-strong",
        FAST_INPUT_PRICE_PER_MILLION=0.17,
        FAST_OUTPUT_PRICE_PER_MILLION=0.36
    )

    return build_registry(settings)


def test_registry_count(registry):
    assert len(registry) == 2


def test_fast_model(registry):
    model = registry.get("test-fast")

    assert model.model_tier == ModelTier.FAST


def test_strong_model(registry):
    model = registry.get("test-strong")

    assert model.model_tier == ModelTier.STRONG


def test_unknown_model(registry):
    with pytest.raises(KeyError):
        registry.get("unknown")


def test_duplicate_registration(registry):
    with pytest.raises(ValueError):
        registry.register(
            registry.get("test-fast")
        )


def test_filter_by_tier(registry):
    models = registry.get_by_tier(
        ModelTier.FAST
    )

    assert len(models) == 1
    assert models[0].model_id == "test-fast"


def test_text_capability(registry):
    models = registry.find_eligible(
        {ModelCapability.TEXT}
    )

    assert len(models) == 2


def test_unsupported_vision(registry):
    models = registry.find_eligible(
        {ModelCapability.VISION}
    )

    assert models == []


def test_disable_model(registry):
    registry.set_enabled(
        "test-fast",
        False
    )

    assert len(registry.list_models()) == 1

    assert len(
        registry.list_models(enabled_only=False)
    ) == 2


def test_disabled_model_not_eligible(registry):
    registry.set_enabled(
        "test-fast",
        False
    )

    eligible = registry.find_eligible(
        {ModelCapability.TEXT}
    )

    assert len(eligible) == 1
    assert eligible[0].model_id == "test-strong"


def test_estimated_cost(registry):
    model = registry.get("test-fast")

    cost = model.estimate_cost(
        input_tokens=1_000_000,
        output_tokens=1_000_000
    )

    assert cost == pytest.approx(0.53)


def test_negative_token_count(registry):
    model = registry.get("test-fast")

    with pytest.raises(ValueError):
        model.estimate_cost(-1, 100)


def test_empty_configuration():
    settings = Settings(
        _env_file=None,
        FAST_MODEL_ID="",
        STRONG_MODEL_ID=""
    )

    assert len(build_registry(settings)) == 0