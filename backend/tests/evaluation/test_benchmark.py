import sys
from pathlib import Path
from unittest.mock import Mock

import pytest


ROOT = Path(__file__).resolve().parents[3]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from app.api.schemas.inference import (
    ExecutionConstraints,
    TokenUsage
)

from app.models.base_provider import ModelResponse

from app.models.registry import get_model_registry

from app.core.config import get_settings

from evaluation.baselines.static_inference import (
    run_static_inference
)

from evaluation.quality_evaluator import (
    QualityAssessment,
    calculate_quality,
    parse_quality_response,
    evaluate_answer
)


@pytest.fixture
def model():

    settings = get_settings()

    return get_model_registry().get(
        settings.FAST_MODEL_ID
    )


@pytest.fixture
def provider(model):

    provider = Mock()

    provider.generate.return_value = ModelResponse(
        model_id=model.model_id,
        provider="groq",
        content="Tokyo.",
        token_usage=TokenUsage(
            input_tokens=100,
            output_tokens=20,
            total_tokens=120
        ),
        latency_ms=50,
        finish_reason="stop"
    )

    return provider


@pytest.fixture
def constraints():

    return ExecutionConstraints(
        max_cost_usd=0.01,
        max_latency_seconds=60,
        max_output_tokens=1024,
        allow_escalation=False
    )


def test_static_inference_success(
    model,
    provider,
    constraints
):

    result = run_static_inference(
        provider,
        model,
        "Capital of Japan?",
        constraints
    )

    assert result["success"] is True

    assert result["answer"] == "Tokyo."

    assert result["total_tokens"] == 120

    assert result["total_attempts"] == 1

    assert result["estimated_cost_usd"] > 0

    provider.generate.assert_called_once()


def test_static_inference_zero_budget(
    model,
    provider
):

    result = run_static_inference(
        provider,
        model,
        "Capital of Japan?",
        ExecutionConstraints(
            max_cost_usd=0
        )
    )

    assert result["success"] is False

    assert result["total_attempts"] == 0

    provider.generate.assert_not_called()


def test_static_inference_incomplete_response(
    model,
    provider,
    constraints
):

    provider.generate.return_value.finish_reason = "length"

    result = run_static_inference(
        provider,
        model,
        "Explain machine learning.",
        constraints
    )

    assert result["success"] is False

    assert result["answer"] is None

    assert result["finish_reason"] == "length"

    assert result["estimated_cost_usd"] > 0


def test_static_inference_provider_failure(
    model,
    provider,
    constraints
):

    provider.generate.side_effect = RuntimeError(
        "Provider unavailable"
    )

    result = run_static_inference(
        provider,
        model,
        "Capital of Japan?",
        constraints
    )

    assert result["success"] is False

    assert result["cost_uncertain"] is True

    assert result["estimated_cost_usd"] is None

    assert result["accounted_cost_usd"] > 0


def test_static_inference_unknown_usage(
    model,
    provider,
    constraints
):

    provider.generate.return_value.token_usage = None

    result = run_static_inference(
        provider,
        model,
        "Capital of Japan?",
        constraints
    )

    assert result["success"] is True

    assert result["cost_uncertain"] is True

    assert result["estimated_cost_usd"] is None

    assert result["total_tokens"] is None


def test_quality_weighted_score():

    assessment = QualityAssessment(
        correctness=0.8,
        completeness=0.6,
        relevance=1.0,
        explanation="Test assessment"
    )

    assert calculate_quality(assessment) == 0.78


def test_quality_json_parsing():

    result = parse_quality_response(
        '{"correctness": 1.0, '
        '"completeness": 0.8, '
        '"relevance": 0.9, '
        '"explanation": "Correct answer"}'
    )

    assert result.correctness == 1.0

    assert result.completeness == 0.8


def test_quality_invalid_score_rejected():

    with pytest.raises(ValueError):

        parse_quality_response(
            '{"correctness": 1.5, '
            '"completeness": 1.0, '
            '"relevance": 1.0, '
            '"explanation": "Invalid score"}'
        )


def test_quality_missing_answer(
    model,
    provider
):

    result = evaluate_answer(
        provider,
        model,
        {
            "prompt": "Capital of Japan?",
            "reference_answer": "Tokyo.",
            "evaluation_criteria": [
                "Identifies Tokyo"
            ]
        },
        None
    )

    assert result["quality_score"] == 0

    assert result["evaluation_cost_usd"] == 0

    assert result["evaluation_status"] == "NO_ANSWER"

    provider.generate.assert_not_called()


def test_quality_provider_failure(
    model,
    provider
):

    provider.generate.side_effect = RuntimeError(
        "Evaluator unavailable"
    )

    result = evaluate_answer(
        provider,
        model,
        {
            "prompt": "Capital of Japan?",
            "reference_answer": "Tokyo.",
            "evaluation_criteria": [
                "Identifies Tokyo"
            ]
        },
        "Tokyo."
    )

    assert result["evaluation_success"] is False

    assert result["quality_score"] is None

from evaluation.benchmark_runner import (
    load_dataset,
    load_checkpoint,
    save_checkpoint,
    get_context
)

from evaluation.benchmark_report import improvement


def test_benchmark_dataset_distribution():

    from collections import Counter

    requests = load_dataset()

    distribution = Counter(
        item["category"]
        for item in requests
    )

    assert len(requests) == 40

    assert distribution == {
        "FACTUAL": 8,
        "EXPLANATION": 8,
        "REASONING": 8,
        "CODING": 8,
        "SUMMARIZATION": 4,
        "DOCUMENT_QA": 4
    }


def test_checkpoint_round_trip(tmp_path):

    path = tmp_path / "benchmark.jsonl"

    row = {
        "request_id": "BENCH-001",
        "strategy": "STATIC_FAST",
        "success": True
    }

    save_checkpoint(path, row)

    results = load_checkpoint(path)

    assert len(results) == 1

    assert results[
        ("BENCH-001", "STATIC_FAST")
    ] == row


def test_checkpoint_missing_file(tmp_path):

    path = tmp_path / "missing.jsonl"

    assert load_checkpoint(path) == {}


def test_document_context_selection():

    request = {
        "category": "DOCUMENT_QA",
        "context": None
    }

    assert get_context(
        request,
        "Revenue was INR 12 million."
    ) == "Revenue was INR 12 million."


def test_positive_cost_reduction():

    assert improvement(
        0.004,
        0.001
    ) == 75.0


def test_improvement_invalid_baseline():

    assert improvement(0, 0.001) is None

    assert improvement(None, 0.001) is None

    assert improvement(0.001, None) is None

    assert improvement(1, 2) == -100.0