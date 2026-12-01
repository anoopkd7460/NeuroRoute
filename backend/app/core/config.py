from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    APP_NAME: str = "NeuroRoute"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False

    API_HOST: str = "127.0.0.1"
    API_PORT: int = Field(default=8000, ge=1, le=65535)

    GROQ_API_KEY: SecretStr = SecretStr("")
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    FAST_MODEL_ID: str = ""
    STRONG_MODEL_ID: str = ""
    VISION_MODEL_ID: str = ""
    AUDIO_MODEL_ID: str = ""

    FAST_INPUT_PRICE_PER_MILLION: float = Field(
        default=0.17,
        ge=0
    )

    FAST_OUTPUT_PRICE_PER_MILLION: float = Field(
        default=0.36,
        ge=0
    )

    STRONG_INPUT_PRICE_PER_MILLION: float = Field(
        default=0.33,
        ge=0
    )

    STRONG_OUTPUT_PRICE_PER_MILLION: float = Field(
        default=0.71,
        ge=0
    )

    FAST_CONTEXT_LIMIT: int = Field(
        default=131072,
        gt=0
    )

    STRONG_CONTEXT_LIMIT: int = Field(
        default=131072,
        gt=0
    )

    FAST_MAX_COMPLETION_TOKENS: int = Field(
        default=65536,
        gt=0
    )

    STRONG_MAX_COMPLETION_TOKENS: int = Field(
        default=65536,
        gt=0
    )

    DATABASE_URL: str = (
        f"sqlite:///{(PROJECT_ROOT / 'data/neuroroute.db').as_posix()}"
    )

    CHROMA_PERSIST_DIRECTORY: str = str(
        PROJECT_ROOT / "data/processed/chroma"
    )

    DOCUMENT_DIRECTORY: str = str(
        PROJECT_ROOT / "data/documents"
    )

    MAX_RETRIES: int = Field(default=2, ge=0, le=5)
    MAX_ESCALATIONS: int = Field(default=1, ge=0, le=3)

    EXECUTION_TIMEOUT_SECONDS: int = Field(
        default=60,
        ge=1,
        le=600
    )

    VERIFICATION_THRESHOLD: float = Field(
        default=0.75,
        ge=0,
        le=1
    )

    CHUNK_SIZE: int = Field(default=500, gt=0)
    CHUNK_OVERLAP: int = Field(default=100, ge=0)

    VECTOR_TOP_K: int = Field(default=5, gt=0)
    BM25_TOP_K: int = Field(default=5, gt=0)
    HYBRID_TOP_K: int = Field(default=5, gt=0)
    RRF_K: int = Field(default=60, gt=0)

    MIN_OPTIMIZATION_OBSERVATIONS: int = Field(
        default=5,
        ge=1
    )

    QUALITY_WEIGHT: float = Field(default=0.45, ge=0, le=1)
    RELIABILITY_WEIGHT: float = Field(default=0.20, ge=0, le=1)
    COST_WEIGHT: float = Field(default=0.20, ge=0, le=1)
    LATENCY_WEIGHT: float = Field(default=0.15, ge=0, le=1)

    CORS_ORIGINS: str = (
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    @model_validator(mode="after")
    def validate_configuration(self):
        if self.CHUNK_OVERLAP >= self.CHUNK_SIZE:
            raise ValueError(
                "CHUNK_OVERLAP must be smaller than CHUNK_SIZE"
            )

        total_weight = (
            self.QUALITY_WEIGHT
            + self.RELIABILITY_WEIGHT
            + self.COST_WEIGHT
            + self.LATENCY_WEIGHT
        )

        if abs(total_weight - 1.0) > 1e-6:
            raise ValueError(
                "Optimization weights must sum to 1.0"
            )

        if self.LOG_LEVEL.upper() not in {
            "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
        }:
            raise ValueError("Invalid LOG_LEVEL")

        return self

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    @property
    def resolved_database_url(self) -> str:
        prefix = "sqlite:///"

        if not self.DATABASE_URL.startswith(prefix):
            return self.DATABASE_URL

        raw_path = self.DATABASE_URL[len(prefix):]

        if raw_path == ":memory:":
            return self.DATABASE_URL

        path = Path(raw_path)

        if not path.is_absolute():
            path = PROJECT_ROOT / path

        return f"sqlite:///{path.resolve().as_posix()}"

    @property
    def resolved_document_directory(self) -> Path:
        path = Path(self.DOCUMENT_DIRECTORY)

        if not path.is_absolute():
            path = PROJECT_ROOT / path

        return path.resolve()

    @property
    def resolved_chroma_directory(self) -> Path:
        path = Path(self.CHROMA_PERSIST_DIRECTORY)

        if not path.is_absolute():
            path = PROJECT_ROOT / path

        return path.resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()