from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings


def test_default_app_name():
    settings = Settings(_env_file=None)
    assert settings.APP_NAME == "NeuroRoute"


def test_default_app_version():
    settings = Settings(_env_file=None)
    assert settings.APP_VERSION == "1.0.0"


def test_settings_cache():
    assert get_settings() is get_settings()


def test_invalid_chunk_overlap():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            CHUNK_SIZE=100,
            CHUNK_OVERLAP=100
        )


def test_invalid_optimization_weights():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            QUALITY_WEIGHT=0.9,
            RELIABILITY_WEIGHT=0.2,
            COST_WEIGHT=0.2,
            LATENCY_WEIGHT=0.15
        )


def test_invalid_verification_threshold():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            VERIFICATION_THRESHOLD=1.5
        )


def test_cors_origin_parsing():
    settings = Settings(
        _env_file=None,
        CORS_ORIGINS=(
            "http://localhost:5173,"
            "http://127.0.0.1:5173"
        )
    )

    assert len(settings.cors_origins_list) == 2


def test_secret_key_masking():
    settings = Settings(
        _env_file=None,
        GROQ_API_KEY="test-secret"
    )

    assert "test-secret" not in str(settings.GROQ_API_KEY)


def test_resolved_database_path():
    settings = Settings(
        _env_file=None,
        DATABASE_URL="sqlite:///./data/neuroroute.db"
    )

    path = settings.resolved_database_url[len("sqlite:///"):]

    assert Path(path).is_absolute()


def test_resolved_document_directory():
    settings = Settings(
        _env_file=None,
        DOCUMENT_DIRECTORY="./data/documents"
    )

    assert settings.resolved_document_directory.is_absolute()