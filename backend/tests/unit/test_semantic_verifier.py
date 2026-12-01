import pytest

from app.verification.semantic_verifier import (
    SemanticEvaluation,
    SemanticVerifier
)


def test_correct_grounded_answer():

    evaluation = SemanticEvaluation(
        relevance=1.0,
        correctness=1.0,
        grounding=1.0,
        reasons=["Supported by evidence"]
    )

    assert SemanticVerifier.calculate_score(
        evaluation,
        has_evidence=True
    ) == 1.0


def test_unsupported_answer():

    evaluation = SemanticEvaluation(
        relevance=1.0,
        correctness=1.0,
        grounding=0.0,
        reasons=["Unsupported claim"]
    )

    assert SemanticVerifier.calculate_score(
        evaluation,
        has_evidence=True
    ) < 0.75


def test_incorrect_answer():

    evaluation = SemanticEvaluation(
        relevance=1.0,
        correctness=0.2,
        grounding=1.0,
        reasons=["Incorrect answer"]
    )

    assert SemanticVerifier.calculate_score(
        evaluation,
        has_evidence=True
    ) < 0.75


def test_text_without_evidence():

    evaluation = SemanticEvaluation(
        relevance=1.0,
        correctness=0.9,
        grounding=0.0,
        reasons=["Relevant answer"]
    )

    assert SemanticVerifier.calculate_score(
        evaluation,
        has_evidence=False
    ) == pytest.approx(0.94)


def test_valid_json_response():

    response = SemanticVerifier.parse_response(
        '{"relevance": 1.0, '
        '"correctness": 0.9, '
        '"grounding": 1.0, '
        '"reasons": ["Correct answer"]}'
    )

    assert response.correctness == 0.9


def test_invalid_json_response():

    with pytest.raises(ValueError):

        SemanticVerifier.parse_response(
            "Invalid response"
        )


def test_invalid_score():

    with pytest.raises(ValueError):

        SemanticVerifier.parse_response(
            '{"relevance": 2.0, '
            '"correctness": 1.0, '
            '"grounding": 1.0, '
            '"reasons": []}'
        )


def test_failed_verification():

    result = SemanticVerifier.failed_result(
        "Provider unavailable"
    )

    assert result.passed is False
    assert result.confidence_score == 0.0
    assert result.escalation_required is True