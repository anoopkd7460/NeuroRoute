from time import perf_counter

from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
    APIStatusError
)

from app.api.schemas.inference import TokenUsage
from app.core.config import get_settings
from app.core.exceptions import ProviderError
from app.models.base_provider import (
    BaseProvider,
    ModelRequest,
    ModelResponse
)


class GroqProvider(BaseProvider):

    def __init__(self, client=None):
        if client is not None:
            self.client = client
            return

        settings = get_settings()

        api_key = (
            settings.GROQ_API_KEY.get_secret_value()
        )

        if not api_key:
            raise ProviderError(
                "Groq API key is not configured"
            )

        self.client = OpenAI(
            api_key=api_key,
            base_url=settings.GROQ_BASE_URL,
            timeout=settings.EXECUTION_TIMEOUT_SECONDS,
            max_retries=0
        )

    def generate(
        self,
        request: ModelRequest
    ) -> ModelResponse:

        started_at = perf_counter()

        try:
            response = self.client.chat.completions.create(
                model=request.model_id,
                messages=[
                    message.model_dump()
                    for message in request.messages
                ],
                max_completion_tokens=(
                    request.max_output_tokens
                ),
                temperature=request.temperature,
                timeout=request.timeout_seconds
            )

            latency_ms = (
                perf_counter() - started_at
            ) * 1000

            if not response.choices:
                raise ProviderError(
                    "Provider returned no choices"
                )

            choice = response.choices[0]

            content = choice.message.content

            if not content or not content.strip():
                raise ProviderError(
                    "Provider returned an empty response"
                )

            usage = response.usage

            token_usage = None

            if usage is not None:
                token_usage = TokenUsage(
                    input_tokens=usage.prompt_tokens,
                    output_tokens=usage.completion_tokens,
                    total_tokens=usage.total_tokens
                )

            return ModelResponse(
                model_id=response.model,
                provider="groq",
                content=content.strip(),
                token_usage=token_usage,
                latency_ms=latency_ms,
                finish_reason=choice.finish_reason
            )

        except AuthenticationError as exc:
            raise ProviderError(
                "Groq authentication failed"
            ) from exc

        except RateLimitError as exc:
            raise ProviderError(
                "Groq rate limit exceeded"
            ) from exc

        except APITimeoutError as exc:
            raise ProviderError(
                "Groq request timed out"
            ) from exc

        except APIConnectionError as exc:
            raise ProviderError(
                "Unable to connect to Groq"
            ) from exc

        except APIStatusError as exc:
            raise ProviderError(
                f"Groq API returned HTTP "
                f"{exc.status_code}"
            ) from exc

    def list_models(self) -> list[str]:
        try:
            response = self.client.models.list()

            return sorted(
                model.id for model in response.data
            )

        except AuthenticationError as exc:
            raise ProviderError(
                "Groq authentication failed"
            ) from exc

        except APITimeoutError as exc:
            raise ProviderError(
                "Groq model discovery timed out"
            ) from exc

        except APIConnectionError as exc:
            raise ProviderError(
                "Unable to connect to Groq"
            ) from exc

        except APIStatusError as exc:
            raise ProviderError(
                f"Groq model discovery failed: "
                f"HTTP {exc.status_code}"
            ) from exc

    def close(self):
        self.client.close()