import re

from pydantic import BaseModel

from app.api.schemas.inference import Complexity


class ComplexityResult(BaseModel):
    level: Complexity
    score: float
    reasons: list[str]


class ComplexityClassifier:

    MODERATE_PATTERNS = (
        r"\bexplain\b",
        r"\bcompare\b",
        r"\bsummariz\w*\b",
        r"\bdescribe\b",
        r"\banaly[sz]\w*\b",
        r"\bimplement\b",
        r"\bwrite (?:a |an )?(?:code|program|function)\b",
        r"\badvantages\b",
        r"\bdisadvantages\b",
        r"\bdifference\b",
        r"\bhow does\b",
        r"\bwhy does\b"
    )

    COMPLEX_PATTERNS = (
        r"\bstep.by.step\b",
        r"\bmulti.step\b",
        r"\barchitect\w*\b",
        r"\boptimi[sz]\w*\b",
        r"\bdebug\w*\b",
        r"\bderive\b",
        r"\bprove\b",
        r"\btrade.offs?\b",
        r"\broot cause\b",
        r"\bmathematical\b",
        r"\bcomplex reasoning\b",
        r"\bdesign a system\b",
        r"\bdistributed system\b",
        r"\bsolve\b"
    )

    def classify(self, prompt: str) -> ComplexityResult:

        text = prompt.lower().strip()

        words = re.findall(r"\b\w+\b", text)

        word_count = len(words)

        score = 0.0
        reasons = []

        if word_count > 150:
            score += 0.35
            reasons.append("Very long request")

        elif word_count > 60:
            score += 0.20
            reasons.append("Long request")

        elif word_count > 25:
            score += 0.10
            reasons.append("Moderate request length")

        moderate_matches = [
            pattern
            for pattern in self.MODERATE_PATTERNS
            if re.search(pattern, text)
        ]

        if moderate_matches:
            score += min(
                len(moderate_matches) * 0.20,
                0.45
            )

            reasons.append(
                "Explanation or analytical instructions"
            )

        complex_matches = [
            pattern
            for pattern in self.COMPLEX_PATTERNS
            if re.search(pattern, text)
        ]

        if complex_matches:
            score += min(
                len(complex_matches) * 0.50,
                0.80
            )

            reasons.append(
                "Advanced reasoning or implementation"
            )

        if text.count("?") > 1:
            score += 0.15

            reasons.append(
                "Multiple questions detected"
            )

        if re.search(
            r"\b(first|second|finally|additionally)\b",
            text
        ):
            score += 0.10

            reasons.append(
                "Sequential instructions detected"
            )

        score = round(min(score, 1.0), 4)

        if score >= 0.50:
            level = Complexity.COMPLEX

        elif score >= 0.20:
            level = Complexity.MODERATE

        else:
            level = Complexity.SIMPLE

        if not reasons:
            reasons.append(
                "Short request without advanced reasoning signals"
            )

        return ComplexityResult(
            level=level,
            score=score,
            reasons=reasons
        )