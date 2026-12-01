import pytest

from app.api.schemas.inference import TokenUsage
from app.models.base_provider import ModelMessage
from app.models.capabilities import (
    ModelCapability,
    ModelSpec,
    ModelTier
)
from app.optimization.cost_estimator import CostEstimator


@pytest.fixture
def estimator():
    return CostEstimator()


@pytest.fixture
def model():
    return ModelSpec(
        model_id="test-fast",
        display_name="Test Fast",
        model_tier=ModelTier.FAST,
        capabilities={ModelCapability.TEXT},
        context_limit=131072,
        max_completion_tokens=65536,
        input_token_price=0.17 / 1_000_000,
        output_token_price=0.36 / 1_000_000
    )


def test_token_estimation(estimator):
    messages = [
        ModelMessage(
            role="user",
            content="Explain machine learning."
        )
    ]

    assert estimator.estimate_input_tokens(messages) > 0


def test_longer_messages_more_tokens(estimator):
    short = [
        ModelMessage(
            role="user",
            content="Hello"
        )
    ]

    long = [
        ModelMessage(
            role="user",
            content="Hello " * 100
        )
    ]

    assert (
        estimator.estimate_input_tokens(long)
        > estimator.estimate_input_tokens(short)
    )


def test_cost_calculation(estimator, model):
    result = estimator.calculate_cost(
        model,
        input_tokens=1_000_000,
        output_tokens=1_000_000
    )

    assert result == pytest.approx(0.53)


def test_actual_usage_cost(estimator, model):
    usage = TokenUsage(
        input_tokens=100,
        output_tokens=200,
        total_tokens=300
    )

    cost = estimator.calculate_usage_cost(
        model,
        usage
    )

    assert cost == pytest.approx(0.000089)


def test_negative_token_rejected(estimator, model):
    with pytest.raises(ValueError):
        estimator.calculate_cost(
            model,
            input_tokens=-1,
            output_tokens=100
        )


def test_output_allowance_affects_cost(estimator, model):
    messages = [
        ModelMessage(
            role="user",
            content="Explain AI"
        )
    ]

    small = estimator.estimate_request_cost(
        model,
        messages,
        256
    )

    large = estimator.estimate_request_cost(
        model,
        messages,
        1024
    )

    assert large > small