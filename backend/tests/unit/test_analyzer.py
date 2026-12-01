import pytest

from app.api.schemas.inference import (
    Complexity,
    ExecutionConstraints,
    InferenceRequest,
    Modality,
    RiskLevel
)

from app.intelligence.complexity_classifier import (
    ComplexityClassifier
)

from app.intelligence.risk_analyzer import (
    RiskAnalyzer
)

from app.intelligence.modality_detector import (
    ModalityDetector
)

from app.intelligence.request_analyzer import (
    RequestAnalyzer,
    TaskCategory,
    get_request_analyzer
)

from app.models.capabilities import (
    ModelCapability
)


@pytest.fixture
def analyzer():

    return RequestAnalyzer()


@pytest.mark.parametrize(
    "prompt, expected",
    [
        (
            "Hello",
            Complexity.SIMPLE
        ),
        (
            "What is Python?",
            Complexity.SIMPLE
        ),
        (
            "Explain machine learning.",
            Complexity.MODERATE
        ),
        (
            "Compare Python and Java.",
            Complexity.MODERATE
        ),
        (
            "Debug this Python function.",
            Complexity.COMPLEX
        ),
        (
            "Design a distributed system architecture.",
            Complexity.COMPLEX
        )
    ]
)
def test_complexity_classification(
    prompt,
    expected
):

    classifier = ComplexityClassifier()

    result = classifier.classify(prompt)

    assert result.level == expected


def test_complexity_score_range():

    classifier = ComplexityClassifier()

    result = classifier.classify(
        "Optimize and debug a distributed system "
        "architecture step by step."
    )

    assert 0 <= result.score <= 1

    assert result.reasons


@pytest.mark.parametrize(
    "prompt, expected",
    [
        (
            "Explain artificial intelligence.",
            RiskLevel.LOW
        ),
        (
            "What is the latest technology?",
            RiskLevel.MEDIUM
        ),
        (
            "Deploy to production.",
            RiskLevel.MEDIUM
        ),
        (
            "Give me investment advice.",
            RiskLevel.HIGH
        ),
        (
            "Recommend a medication dosage.",
            RiskLevel.HIGH
        ),
        (
            "How to bypass authentication?",
            RiskLevel.HIGH
        ),
        (
            "Delete all database records.",
            RiskLevel.HIGH
        )
    ]
)
def test_risk_classification(
    prompt,
    expected
):

    risk_analyzer = RiskAnalyzer()

    result = risk_analyzer.analyze(prompt)

    assert result.level == expected


def test_text_modality():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(prompt="Hello")
    )

    assert result.modality == Modality.TEXT

    assert not result.retrieval_required

    assert result.required_capabilities == {
        ModelCapability.TEXT
    }


def test_document_reference_detection():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    assert result.modality == Modality.DOCUMENT

    assert result.retrieval_required

    assert ModelCapability.DOCUMENT in (
        result.required_capabilities
    )


def test_explicit_document_modality():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(
            prompt="Explain the report.",
            modality=Modality.DOCUMENT
        )
    )

    assert result.retrieval_required


def test_image_modality():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(
            prompt="Describe this image.",
            modality=Modality.IMAGE
        )
    )

    assert result.modality == Modality.IMAGE

    assert ModelCapability.VISION in (
        result.required_capabilities
    )


def test_audio_modality():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(
            prompt="Transcribe this audio.",
            modality=Modality.AUDIO
        )
    )

    assert result.modality == Modality.AUDIO

    assert ModelCapability.AUDIO in (
        result.required_capabilities
    )


def test_image_mention_is_not_image_input():

    detector = ModalityDetector()

    result = detector.detect(
        InferenceRequest(
            prompt="What is an image?"
        )
    )

    assert result.modality == Modality.TEXT


@pytest.mark.parametrize(
    "prompt, expected",
    [
        (
            "What is the capital of India?",
            TaskCategory.FACTUAL
        ),
        (
            "Explain machine learning.",
            TaskCategory.EXPLANATION
        ),
        (
            "Write a Python function.",
            TaskCategory.CODING
        ),
        (
            "Summarize this paragraph.",
            TaskCategory.SUMMARIZATION
        ),
        (
            "Solve this mathematical problem.",
            TaskCategory.REASONING
        ),
        (
            "Write a story about space.",
            TaskCategory.CREATIVE
        ),
        (
            "Hello there.",
            TaskCategory.GENERAL
        )
    ]
)
def test_task_classification(
    analyzer,
    prompt,
    expected
):

    result = analyzer.analyze(
        InferenceRequest(
            prompt=prompt
        )
    )

    assert result.task_category == expected


def test_document_task_category(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    assert (
        result.task_category
        == TaskCategory.DOCUMENT_QA
    )


def test_complex_reasoning_capability(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Optimize a distributed system."
        )
    )

    assert ModelCapability.REASONING in (
        result.required_capabilities
    )


def test_high_risk_enhanced_verification(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Give me legal advice."
        )
    )

    assert result.enhanced_verification_required


def test_document_enhanced_verification(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Explain the uploaded report.",
            document_ids=["doc-1"]
        )
    )

    assert result.enhanced_verification_required


def test_complex_enhanced_verification(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Debug and optimize this function."
        )
    )

    assert result.enhanced_verification_required


def test_simple_request_verification(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert not result.enhanced_verification_required


def test_constraints_preserved(analyzer):

    request = InferenceRequest(
        prompt="Hello",
        constraints=ExecutionConstraints(
            max_cost_usd=0.001,
            max_latency_seconds=10,
            max_output_tokens=256,
            allow_escalation=False
        )
    )

    result = analyzer.analyze(request)

    assert result.constraints == request.constraints


def test_estimated_tokens(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Explain machine learning."
        )
    )

    assert result.estimated_input_tokens > 0


def test_analysis_latency(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Hello"
        )
    )

    assert result.analysis_latency_ms >= 0


def test_analysis_reasons(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Hello"
        )
    )

    assert len(result.reasoning) > 0


def test_analysis_serialization(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    data = result.model_dump(mode="json")

    assert data["complexity"] == "SIMPLE"

    assert data["risk_level"] == "LOW"

    assert "TEXT" in data["required_capabilities"]


def test_analyzer_cache():

    assert (
        get_request_analyzer()
        is get_request_analyzer()
    )


def test_image_task_category(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Describe the image.",
            modality=Modality.IMAGE
        )
    )

    assert (
        result.task_category
        == TaskCategory.IMAGE_ANALYSIS
    )


def test_audio_task_category(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Transcribe the audio.",
            modality=Modality.AUDIO
        )
    )

    assert (
        result.task_category
        == TaskCategory.AUDIO_ANALYSIS
    )


def test_combined_modality_and_document(analyzer):

    result = analyzer.analyze(
        InferenceRequest(
            prompt="Compare the image with the report.",
            modality=Modality.IMAGE,
            document_ids=["doc-1"]
        )
    )

    assert result.retrieval_required

    assert ModelCapability.VISION in (
        result.required_capabilities
    )

    assert ModelCapability.DOCUMENT in (
        result.required_capabilities
    )