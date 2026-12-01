from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest

from openai import (
    APITimeoutError,
    APIConnectionError,
    RateLimitError,
    AuthenticationError
)

from app.core.exceptions import ProviderError

from app.models.base_provider import (
    ModelMessage,
    ModelRequest
)

from app.models.groq_provider import GroqProvider


@pytest.fixture
def mock_client():
    return MagicMock()


@pytest.fixture
def provider(mock_client):
    return GroqProvider(client=mock_client)


@pytest.fixture
def request_data():
    return ModelRequest(
        model_id="test-model",
        messages=[
            ModelMessage(
                role="user",
                content="Hello"
            )
        ],
        max_output_tokens=100
    )


def create_response(
    content="Test answer",
    include_usage=True
):
    usage = None

    if include_usage:
        usage = SimpleNamespace(
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30
        )

    return SimpleNamespace(
        model="test-model",
        usage=usage,
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=content
                ),
                finish_reason="stop"
            )
        ]
    )


def test_generate_success(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.return_value = (
        create_response()
    )

    response = provider.generate(request_data)

    assert response.content == "Test answer"
    assert response.provider == "groq"
    assert response.token_usage.total_tokens == 30
    assert response.latency_ms >= 0


def test_generate_without_usage(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.return_value = (
        create_response(include_usage=False)
    )

    response = provider.generate(request_data)

    assert response.token_usage is None


def test_empty_response(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.return_value = (
        create_response(content="")
    )

    with pytest.raises(ProviderError):
        provider.generate(request_data)


def test_no_choices(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.return_value = (
        SimpleNamespace(choices=[])
    )

    with pytest.raises(ProviderError):
        provider.generate(request_data)


def test_provider_timeout(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.side_effect = (
        APITimeoutError(
            request=httpx.Request(
                "POST",
                "https://example.com"
            )
        )
    )

    with pytest.raises(
        ProviderError,
        match="timed out"
    ):
        provider.generate(request_data)


def test_connection_error(
    provider,
    mock_client,
    request_data
):
    mock_client.chat.completions.create.side_effect = (
        APIConnectionError(
            request=httpx.Request(
                "POST",
                "https://example.com"
            )
        )
    )

    with pytest.raises(
        ProviderError,
        match="Unable to connect"
    ):
        provider.generate(request_data)


def test_rate_limit(
    provider,
    mock_client,
    request_data
):
    response = httpx.Response(
        429,
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    mock_client.chat.completions.create.side_effect = (
        RateLimitError(
            "Rate limited",
            response=response,
            body=None
        )
    )

    with pytest.raises(
        ProviderError,
        match="rate limit"
    ):
        provider.generate(request_data)


def test_authentication_error(
    provider,
    mock_client,
    request_data
):
    response = httpx.Response(
        401,
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    mock_client.chat.completions.create.side_effect = (
        AuthenticationError(
            "Unauthorized",
            response=response,
            body=None
        )
    )

    with pytest.raises(
        ProviderError,
        match="authentication"
    ):
        provider.generate(request_data)


def test_list_models(
    provider,
    mock_client
):
    mock_client.models.list.return_value = (
        SimpleNamespace(
            data=[
                SimpleNamespace(id="model-b"),
                SimpleNamespace(id="model-a")
            ]
        )
    )

    assert provider.list_models() == [
        "model-a",
        "model-b"
    ]


def test_model_availability(
    provider,
    mock_client
):
    mock_client.models.list.return_value = (
        SimpleNamespace(
            data=[
                SimpleNamespace(id="test-model")
            ]
        )
    )

    assert provider.is_available("test-model")
    assert not provider.is_available("unknown")


def test_close(
    provider,
    mock_client
):
    provider.close()

    mock_client.close.assert_called_once()