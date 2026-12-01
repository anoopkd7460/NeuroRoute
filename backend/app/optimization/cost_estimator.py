from app.api.schemas.inference import TokenUsage

from app.models.base_provider import ModelMessage

from app.models.capabilities import ModelSpec


class CostEstimator:

    @staticmethod
    def estimate_input_tokens(
        messages: list[ModelMessage]
    ) -> int:

        content_bytes = sum(
            len(message.content.encode("utf-8"))
            + len(message.role.encode("utf-8"))
            for message in messages
        )

        return max(
            1,
            (content_bytes + 3) // 4
            + 8 * len(messages)
            + 32
        )

    def estimate_request_cost(
        self,
        model: ModelSpec,
        messages: list[ModelMessage],
        max_output_tokens: int
    ) -> float:

        input_tokens = self.estimate_input_tokens(
            messages
        )

        return self.calculate_cost(
            model,
            input_tokens,
            max_output_tokens
        )

    @staticmethod
    def calculate_cost(
        model: ModelSpec,
        input_tokens: int,
        output_tokens: int
    ) -> float:

        return model.estimate_cost(
            input_tokens=input_tokens,
            output_tokens=output_tokens
        )

    def calculate_usage_cost(
        self,
        model: ModelSpec,
        usage: TokenUsage
    ) -> float:

        return self.calculate_cost(
            model,
            usage.input_tokens,
            usage.output_tokens
        )