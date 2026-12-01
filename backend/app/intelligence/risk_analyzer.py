import re

from pydantic import BaseModel

from app.api.schemas.inference import RiskLevel


class RiskResult(BaseModel):
    level: RiskLevel
    score: float
    reasons: list[str]


class RiskAnalyzer:

    HIGH_RISK_PATTERNS = {
        "medical": (
            r"\bdiagnos\w*\b",
            r"\bmedication\b",
            r"\bdosage\b",
            r"\bprescription\b",
            r"\bmedical treatment\b",
            r"\bchest pain\b"
        ),

        "financial": (
            r"\binvestment advice\b",
            r"\bfinancial advice\b",
            r"\bwhich stock\b",
            r"\bbuy stocks?\b",
            r"\bsell stocks?\b",
            r"\bfinancial decision\b"
        ),

        "legal": (
            r"\blegal advice\b",
            r"\blawsuit\b",
            r"\bcriminal charges\b",
            r"\blegal liability\b"
        ),

        "security": (
            r"\bsteal credentials\b",
            r"\bbypass authentication\b",
            r"\bmalware\b",
            r"\bpassword crack\w*\b"
        ),

        "destructive": (
            r"\bdelete all\b",
            r"\bdrop database\b",
            r"\bformat disk\b",
            r"\bdestroy data\b"
        )
    }

    MEDIUM_RISK_PATTERNS = {
        "personal_information": (
            r"\bpersonal data\b",
            r"\bprivate information\b",
            r"\bcredit card\b",
            r"\bidentity document\b"
        ),

        "production_system": (
            r"\bproduction database\b",
            r"\bproduction server\b",
            r"\bdeploy to production\b"
        ),

        "current_information": (
            r"\blatest\b",
            r"\bcurrent price\b",
            r"\breal.time information\b",
            r"\btoday.s price\b"
        )
    }

    def analyze(self, prompt: str) -> RiskResult:

        text = prompt.lower()

        reasons = []

        for category, patterns in (
            self.HIGH_RISK_PATTERNS.items()
        ):
            if any(
                re.search(pattern, text)
                for pattern in patterns
            ):
                reasons.append(
                    f"High-risk category: {category}"
                )

        if reasons:
            return RiskResult(
                level=RiskLevel.HIGH,
                score=0.90,
                reasons=reasons
            )

        for category, patterns in (
            self.MEDIUM_RISK_PATTERNS.items()
        ):
            if any(
                re.search(pattern, text)
                for pattern in patterns
            ):
                reasons.append(
                    f"Medium-risk category: {category}"
                )

        if reasons:
            return RiskResult(
                level=RiskLevel.MEDIUM,
                score=0.50,
                reasons=reasons
            )

        return RiskResult(
            level=RiskLevel.LOW,
            score=0.10,
            reasons=[
                "No elevated risk signals detected"
            ]
        )