import pytest

from app.core.config import Settings

from app.models.capabilities import (
    BillingUnit,
    ModelCapability
)

from app.models.registry import build_registry

from app.multimodal.config import (
    VISION_MODEL_ID,
    AUDIO_MODEL_ID
)


def make_settings(
    multimodal=True,
    **overrides
):

    values = {
        "FAST_MODEL_ID": "test-fast",
        "STRONG_MODEL_ID": "test-strong",
        "VISION_MODEL_ID": (
            VISION_MODEL_ID
            if multimodal
            else ""
        ),
        "AUDIO_MODEL_ID": (
            AUDIO_MODEL_ID
            if multimodal
            else ""
        )
    }

    values.update(overrides)

    return Settings(
        _env_file=None,
        **values
    )


@pytest.fixture
def registry():

    return build_registry(
        make_settings()
    )


def test_legacy_registry():

    registry = build_registry(
        make_settings(
            multimodal=False
        )
    )

    assert len(registry) == 2

    assert registry.get(
        "test-fast"
    ).billing_unit == BillingUnit.TOKENS


def test_multimodal_models_registered(
    registry
):

    assert len(registry) == 4

    assert registry.get(
        VISION_MODEL_ID
    ).enabled

    assert registry.get(
        AUDIO_MODEL_ID
    ).enabled


def test_vision_capability_isolated(
    registry
):

    eligible = registry.find_eligible({
        ModelCapability.VISION
    })

    assert len(eligible) == 1

    assert eligible[0].model_id == (
        VISION_MODEL_ID
    )

    assert ModelCapability.TEXT not in (
        eligible[0].capabilities
    )


def test_audio_capability_isolated(
    registry
):

    eligible = registry.find_eligible({
        ModelCapability.AUDIO
    })

    assert len(eligible) == 1

    assert eligible[0].model_id == (
        AUDIO_MODEL_ID
    )

    assert ModelCapability.TEXT not in (
        eligible[0].capabilities
    )


def test_disabled_vision_not_eligible(
    registry
):

    registry.set_enabled(
        VISION_MODEL_ID,
        False
    )

    eligible = registry.find_eligible({
        ModelCapability.VISION
    })

    assert eligible == []


def test_vision_token_billing(
    registry
):

    model = registry.get(
        VISION_MODEL_ID
    )

    assert model.billing_unit == (
        BillingUnit.TOKENS
    )

    assert model.image_estimated_tokens == 2048

    assert model.estimate_cost(
        input_tokens=1314,
        output_tokens=13
    ) == pytest.approx(
        0.0011032
    )


def test_audio_duration_billing(
    registry
):

    model = registry.get(
        AUDIO_MODEL_ID
    )

    assert model.billing_unit == (
        BillingUnit.AUDIO_SECONDS
    )

    assert model.estimate_audio_cost(
        3.579
    ) == pytest.approx(
        10 / 3600 * 0.04
    )

    assert model.estimate_audio_cost(
        60
    ) == pytest.approx(
        60 / 3600 * 0.04
    )


def test_audio_rejects_token_billing(
    registry
):

    model = registry.get(
        AUDIO_MODEL_ID
    )

    with pytest.raises(ValueError):

        model.estimate_cost(
            input_tokens=100,
            output_tokens=50
        )


def test_text_rejects_audio_billing(
    registry
):

    model = registry.get(
        "test-fast"
    )

    with pytest.raises(ValueError):

        model.estimate_audio_cost(
            30
        )


def test_audio_has_no_token_limits(
    registry
):

    model = registry.get(
        AUDIO_MODEL_ID
    )

    assert model.context_limit is None

    assert model.max_completion_tokens is None

    assert model.input_token_price is None

    assert model.output_token_price is None


@pytest.mark.parametrize(
    "overrides",
    [
        {
            "VISION_MODEL_ID": "unverified-vision"
        },
        {
            "AUDIO_MODEL_ID": "unverified-audio"
        }
    ]
)
def test_unverified_model_ids_rejected(
    overrides
):

    settings = make_settings(
        **overrides
    )

    with pytest.raises(ValueError):

        build_registry(settings)