import pytest
from pydantic import ValidationError

from app.api.schemas.inference import (
    ExecutionConstraints,
    ExecutionStatus,
    InferenceRequest,
    InferenceResponse,
    Modality,
    VerificationResult
)


def test_valid_request():
    request = InferenceRequest(
        prompt="Explain machine learning"
    )

    assert request.modality == Modality.TEXT


def test_default_constraints():
    request = InferenceRequest(
        prompt="Hello"
    )

    assert request.constraints.max_cost_usd == 0.01
    assert request.constraints.allow_escalation is True


def test_prompt_stripping():
    request = InferenceRequest(
        prompt="  Hello  "
    )

    assert request.prompt == "Hello"


@pytest.mark.parametrize(
    "prompt",
    ["", "   ", "\n\t"]
)
def test_empty_prompt_rejected(prompt):
    with pytest.raises(ValidationError):
        InferenceRequest(prompt=prompt)


def test_prompt_length_limit():
    with pytest.raises(ValidationError):
        InferenceRequest(prompt="x" * 20001)


def test_negative_budget_rejected():
    with pytest.raises(ValidationError):
        ExecutionConstraints(max_cost_usd=-1)


def test_invalid_modality():
    with pytest.raises(ValidationError):
        InferenceRequest(
            prompt="Hello",
            modality="INVALID"
        )


def test_invalid_timeout():
    with pytest.raises(ValidationError):
        ExecutionConstraints(max_latency_seconds=0)


def test_invalid_output_tokens():
    with pytest.raises(ValidationError):
        ExecutionConstraints(max_output_tokens=0)


def test_invalid_confidence():
    with pytest.raises(ValidationError):
        VerificationResult(
            passed=True,
            confidence_score=1.5
        )


def test_inference_response():
    response = InferenceResponse(
        success=True,
        execution_id="test-execution",
        status=ExecutionStatus.SUCCESS,
        answer="Test answer"
    )

    assert response.success is True
    assert response.answer == "Test answer"
    assert response.metrics is None