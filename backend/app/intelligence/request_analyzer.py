import re

from enum import Enum
from functools import lru_cache
from time import perf_counter

from pydantic import BaseModel, Field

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

from app.intelligence.modality_detector import (
    ModalityDetector
)

from app.intelligence.risk_analyzer import (
    RiskAnalyzer
)

from app.models.capabilities import (
    ModelCapability
)


class TaskCategory(str, Enum):

    FACTUAL = "FACTUAL"

    EXPLANATION = "EXPLANATION"

    REASONING = "REASONING"

    CODING = "CODING"

    SUMMARIZATION = "SUMMARIZATION"

    DOCUMENT_QA = "DOCUMENT_QA"

    CREATIVE = "CREATIVE"

    IMAGE_ANALYSIS = "IMAGE_ANALYSIS"

    AUDIO_ANALYSIS = "AUDIO_ANALYSIS"

    GENERAL = "GENERAL"


class RequestAnalysis(BaseModel):

    task_category: TaskCategory

    complexity: Complexity

    complexity_score: float = Field(
        ge=0,
        le=1
    )

    risk_level: RiskLevel

    risk_score: float = Field(
        ge=0,
        le=1
    )

    modality: Modality

    retrieval_required: bool

    required_capabilities: set[ModelCapability]

    estimated_input_tokens: int = Field(
        ge=0
    )

    enhanced_verification_required: bool

    constraints: ExecutionConstraints

    reasoning: list[str] = Field(
        default_factory=list
    )

    analysis_latency_ms: float = Field(
        ge=0
    )


class RequestAnalyzer:

    def __init__(self):

        self.complexity_classifier = (
            ComplexityClassifier()
        )

        self.risk_analyzer = RiskAnalyzer()

        self.modality_detector = ModalityDetector()

    def classify_task(
        self,
        prompt: str,
        modality: Modality
    ) -> TaskCategory:

        text = prompt.lower().strip()

        if modality == Modality.IMAGE:

            return TaskCategory.IMAGE_ANALYSIS

        if modality == Modality.AUDIO:

            return TaskCategory.AUDIO_ANALYSIS

        if modality == Modality.DOCUMENT:

            return TaskCategory.DOCUMENT_QA

        if re.search(
            r"\b("
            r"python|javascript|typescript|"
            r"programming|sql|debug|"
            r"function|algorithm|"
            r"code|implement|"
            r"api endpoint"
            r")\b",
            text
        ):

            return TaskCategory.CODING

        if re.search(
            r"\b("
            r"summariz\w*|"
            r"summary|"
            r"condense|"
            r"key points"
            r")\b",
            text
        ):

            return TaskCategory.SUMMARIZATION

        if re.search(
            r"\b("
            r"solve|derive|prove|"
            r"calculate|compare|"
            r"optimi[sz]\w*|"
            r"architect\w*|"
            r"reasoning|"
            r"analy[sz]\w*|"
            r"design a system"
            r")\b",
            text
        ):

            return TaskCategory.REASONING

        if re.search(
            r"\b("
            r"write a story|"
            r"write a poem|"
            r"creative writing|"
            r"brainstorm|"
            r"generate ideas"
            r")\b",
            text
        ):

            return TaskCategory.CREATIVE

        if re.search(
            r"\b("
            r"explain|describe|"
            r"how does|why does|"
            r"how do"
            r")\b",
            text
        ):

            return TaskCategory.EXPLANATION

        if re.match(
            r"^(what|who|when|where|which)\b",
            text
        ):

            return TaskCategory.FACTUAL

        return TaskCategory.GENERAL

    @staticmethod
    def estimate_input_tokens(
        prompt: str
    ) -> int:

        return max(
            1,
            (len(prompt.encode("utf-8")) + 3) // 4
        )

    def analyze(
        self,
        request: InferenceRequest
    ) -> RequestAnalysis:

        started_at = perf_counter()

        complexity = (
            self.complexity_classifier.classify(
                request.prompt
            )
        )

        risk = self.risk_analyzer.analyze(
            request.prompt
        )

        modality = self.modality_detector.detect(
            request
        )

        task_category = self.classify_task(
            request.prompt,
            modality.modality
        )

        required_capabilities = set(
            modality.required_capabilities
        )

        if (
            complexity.level == Complexity.COMPLEX
            or task_category == TaskCategory.REASONING
        ):

            required_capabilities.add(
                ModelCapability.REASONING
            )

        enhanced_verification_required = (
            complexity.level == Complexity.COMPLEX
            or risk.level == RiskLevel.HIGH
            or modality.retrieval_required
        )

        reasons = [
            f"Task category: {task_category.value}",
            *complexity.reasons,
            *risk.reasons,
            *modality.reasons
        ]

        if enhanced_verification_required:

            reasons.append(
                "Enhanced verification required"
            )

        latency_ms = (
            perf_counter() - started_at
        ) * 1000

        return RequestAnalysis(
            task_category=task_category,

            complexity=complexity.level,

            complexity_score=complexity.score,

            risk_level=risk.level,

            risk_score=risk.score,

            modality=modality.modality,

            retrieval_required=(
                modality.retrieval_required
            ),

            required_capabilities=(
                required_capabilities
            ),

            estimated_input_tokens=(
                self.estimate_input_tokens(
                    request.prompt
                )
            ),

            enhanced_verification_required=(
                enhanced_verification_required
            ),

            constraints=request.constraints,

            reasoning=reasons,

            analysis_latency_ms=latency_ms
        )


@lru_cache
def get_request_analyzer() -> RequestAnalyzer:

    return RequestAnalyzer()