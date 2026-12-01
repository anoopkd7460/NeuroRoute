from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.api.schemas.inference import (
    InferenceRequest,
    TokenUsage
)

from app.core.config import Settings

from app.intelligence.request_analyzer import (
    get_request_analyzer
)

from app.models.base_provider import ModelResponse
from app.models.registry import build_registry

from app.optimization.adaptive_policy import (
    AdaptivePolicy
)

from app.planner.routing_policy import RoutingPolicy

from app.storage.performance_store import (
    PerformanceObservation,
    PerformanceStore
)

from app.workflow.executor import GraphExecutor


@pytest.fixture
def settings():

    return Settings(
        _env_file=None,
        FAST_MODEL_ID="test-fast",
        STRONG_MODEL_ID="test-strong",
        VISION_MODEL_ID="",
        AUDIO_MODEL_ID="",
        MIN_OPTIMIZATION_OBSERVATIONS=5
    )


@pytest.fixture
def registry(settings):

    return build_registry(settings)


@pytest.fixture
def store(tmp_path):

    database = tmp_path / "performance.db"

    instance = PerformanceStore(
        f"sqlite:///{database.as_posix()}"
    )

    yield instance

    instance.close()


@pytest.fixture
def analysis():

    return get_request_analyzer().analyze(
        InferenceRequest(
            prompt="What is AI?"
        )
    )


def add_history(
    store,
    analysis,
    model_id,
    quality,
    reliable,
    cost,
    latency,
    count=5
):

    for _ in range(count):

        store.record(
            PerformanceObservation(
                execution_id=str(uuid4()),
                node_id="primary_inference",
                task_category=analysis.task_category.value,
                complexity=analysis.complexity.value,
                risk_level=analysis.risk_level.value,
                model_id=model_id,
                quality=quality,
                reliable=reliable,
                cost_usd=cost,
                latency_ms=latency,
                verification_type="SEMANTIC"
            )
        )


def test_cold_start_uses_baseline(
    store,
    registry,
    analysis
):

    policy = RoutingPolicy(
        registry,
        performance_store=store
    )

    decision = policy.select(analysis)

    assert decision.selected_model.model_id == "test-fast"


def test_insufficient_history(
    store,
    registry,
    analysis
):

    add_history(
        store,
        analysis,
        "test-fast",
        0.8,
        True,
        0.0001,
        100,
        count=4
    )

    policy = AdaptivePolicy(store)

    baseline = registry.get("test-fast")

    result = policy.choose(
        analysis,
        registry.list_models(),
        baseline
    )

    assert result is None


def test_adaptive_routing_selects_better_model(
    store,
    registry,
    analysis
):

    add_history(
        store,
        analysis,
        "test-fast",
        0.2,
        False,
        0.0001,
        100
    )

    add_history(
        store,
        analysis,
        "test-strong",
        1.0,
        True,
        0.0002,
        200
    )

    policy = RoutingPolicy(
        registry,
        performance_store=store
    )

    decision = policy.select(analysis)

    assert decision.selected_model.model_id == "test-strong"

    assert "Adaptive routing" in decision.reason


def test_budget_constraints_preserved(
    store,
    registry,
    analysis
):

    add_history(
        store,
        analysis,
        "test-fast",
        0.2,
        False,
        0.0001,
        100
    )

    add_history(
        store,
        analysis,
        "test-strong",
        1.0,
        True,
        0.0002,
        200
    )

    policy = RoutingPolicy(
        registry,
        performance_store=store
    )

    limited = analysis.model_copy(
        update={
            "constraints": analysis.constraints.model_copy(
                update={
                    "max_cost_usd": 0.0005
                }
            )
        }
    )

    decision = policy.select(limited)

    assert decision.selected_model.model_id == "test-fast"


def test_history_persistence(
    store,
    analysis
):

    add_history(
        store,
        analysis,
        "test-fast",
        0.8,
        True,
        0.0001,
        100
    )

    reopened = PerformanceStore(
        str(store.engine.url)
    )

    try:

        history = reopened.get_performance(
            analysis.task_category.value,
            analysis.complexity.value,
            analysis.risk_level.value
        )

        item = history["test-fast"]

        assert item.observations == 5
        assert item.quality == pytest.approx(0.8)
        assert item.reliability == 1.0

    finally:

        reopened.close()


def test_duplicate_observation_ignored(
    store,
    analysis
):

    observation = PerformanceObservation(
        execution_id=str(uuid4()),
        node_id="primary_inference",
        task_category=analysis.task_category.value,
        complexity=analysis.complexity.value,
        risk_level=analysis.risk_level.value,
        model_id="test-fast",
        quality=0.9,
        reliable=True,
        cost_usd=0.0001,
        latency_ms=100,
        verification_type="STRUCTURAL"
    )

    store.record(observation)
    store.record(observation)

    history = store.get_performance(
        analysis.task_category.value,
        analysis.complexity.value,
        analysis.risk_level.value
    )

    assert history["test-fast"].observations == 1


def test_executor_records_feedback(
    store,
    registry,
    analysis
):

    provider = MagicMock()

    provider.generate.return_value = ModelResponse(
        model_id="test-fast",
        provider="groq",
        content="AI means artificial intelligence.",
        token_usage=TokenUsage(
            input_tokens=20,
            output_tokens=30,
            total_tokens=50
        ),
        latency_ms=10,
        finish_reason="stop"
    )

    executor = GraphExecutor(
        provider=provider,
        registry=registry,
        performance_store=store
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.success

    history = store.get_performance(
        analysis.task_category.value,
        analysis.complexity.value,
        analysis.risk_level.value
    )

    assert history["test-fast"].observations == 1

    assert history["test-fast"].quality == pytest.approx(
        result.verification.confidence_score
    )

    assert history["test-fast"].average_cost_usd > 0


def test_history_unavailable_uses_baseline(
    registry,
    analysis
):

    store = MagicMock()

    store.get_performance.side_effect = RuntimeError(
        "Database unavailable"
    )

    policy = RoutingPolicy(
        registry,
        performance_store=store
    )

    decision = policy.select(analysis)

    assert decision.selected_model.model_id == "test-fast"