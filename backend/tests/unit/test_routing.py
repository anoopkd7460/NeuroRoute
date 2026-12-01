import pytest

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest,
    Modality
)

from app.core.config import Settings

from app.core.exceptions import (
    BudgetExceededError,
    InvalidRequestError
)

from app.intelligence.request_analyzer import (
    RequestAnalyzer
)

from app.models.capabilities import ModelTier

from app.models.registry import build_registry

from app.planner.routing_policy import (
    RoutingPolicy
)


@pytest.fixture
def policy():

    registry = build_registry(
        Settings(
            _env_file=None,
            FAST_MODEL_ID="test-fast",
            STRONG_MODEL_ID="test-strong",
            FAST_INPUT_PRICE_PER_MILLION=0.17,
            FAST_OUTPUT_PRICE_PER_MILLION=0.36,
            STRONG_INPUT_PRICE_PER_MILLION=0.33,
            STRONG_OUTPUT_PRICE_PER_MILLION=0.71
        )
    )

    return RoutingPolicy(registry)


def analyze(prompt, **kwargs):

    return RequestAnalyzer().analyze(
        InferenceRequest(
            prompt=prompt,
            **kwargs
        )
    )


def test_simple_route(policy):

    result = policy.select(
        analyze("What is AI?")
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.FAST
    )


def test_moderate_route(policy):

    result = policy.select(
        analyze("Explain machine learning.")
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.FAST
    )


def test_complex_route(policy):

    result = policy.select(
        analyze(
            "Design and optimize a distributed "
            "system architecture."
        )
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.STRONG
    )


def test_high_risk_route(policy):

    result = policy.select(
        analyze("Give me legal advice.")
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.STRONG
    )


def test_escalation_candidate(policy):

    result = policy.select(
        analyze("What is AI?")
    )

    assert result.escalation_model is not None

    assert (
        result.escalation_model.model_tier
        == ModelTier.STRONG
    )


def test_escalation_disabled(policy):

    result = policy.select(
        analyze(
            "What is AI?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert result.escalation_model is None


def test_zero_budget(policy):

    with pytest.raises(BudgetExceededError):

        policy.select(
            analyze(
                "Explain AI.",
                constraints=ExecutionConstraints(
                    max_cost_usd=0
                )
            )
        )


def test_unsupported_modality(policy):

    with pytest.raises(InvalidRequestError):

        policy.select(
            analyze(
                "Describe the image.",
                modality=Modality.IMAGE
            )
        )


def test_disabled_fast_model(policy):

    policy.registry.set_enabled(
        "test-fast",
        False
    )

    result = policy.select(
        analyze("What is AI?")
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.STRONG
    )


def test_budget_downgrade(policy):

    result = policy.select(
        analyze(
            "Optimize a distributed architecture.",
            constraints=ExecutionConstraints(
                max_cost_usd=0.0005
            )
        )
    )

    assert (
        result.selected_model.model_tier
        == ModelTier.FAST
    )

    assert result.escalation_model is None


def test_high_risk_budget_rejected(policy):

    with pytest.raises(BudgetExceededError):

        policy.select(
            analyze(
                "Give me legal advice.",
                constraints=ExecutionConstraints(
                    max_cost_usd=0.0005
                )
            )
        )


def test_estimated_cost_within_budget(policy):

    analysis = analyze("What is AI?")

    result = policy.select(analysis)

    total = (
        result.estimated_cost
        + result.escalation_estimated_cost
    )

    assert total <= (
        analysis.constraints.max_cost_usd
    )