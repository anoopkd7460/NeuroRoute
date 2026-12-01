from time import perf_counter

from app.models.base_provider import (
    ModelMessage,
    ModelRequest
)

from app.optimization.budget_manager import BudgetManager
from app.optimization.cost_estimator import CostEstimator


def run_static_inference(
    provider,
    model,
    prompt,
    constraints,
    context=None,
    system_prompt=None
):

    started_at = perf_counter()

    budget = BudgetManager(
        max_cost_usd=constraints.max_cost_usd,
        max_latency_seconds=constraints.max_latency_seconds,
        started_at=started_at
    )

    estimator = CostEstimator()

    answer = None
    finish_reason = None
    success = False
    error = None
    reservation = None

    messages = [
        ModelMessage(
            role="system",
            content=system_prompt or (
                "You are a helpful AI assistant. "
                "Provide accurate, relevant and concise answers. "
                "When reference material is supplied, "
                "base your answer on that material."
            )
        ),
        ModelMessage(
            role="user",
            content=(
                f"Reference material:\n{context}\n\n"
                f"Question:\n{prompt}"
                if context else prompt
            )
        )
    ]

    try:

        input_tokens = estimator.estimate_input_tokens(
            messages
        )

        output_tokens = constraints.max_output_tokens

        if not model.enabled:
            raise ValueError("Model is disabled")

        if output_tokens > model.max_completion_tokens:
            raise ValueError("Model output limit exceeded")

        if (
            input_tokens + output_tokens
            > model.context_limit
        ):
            raise ValueError("Model context limit exceeded")

        estimated_cost = model.estimate_cost(
            input_tokens,
            output_tokens
        )

        reservation = budget.reserve(
            node_id="static_inference",
            model_id=model.model_id,
            estimated_cost_usd=estimated_cost
        )

        timeout = budget.remaining_time()

        if timeout <= 0:

            budget.release(
                reservation.reservation_id
            )

            reservation = None

            raise TimeoutError(
                "Execution deadline exceeded"
            )

        response = provider.generate(
            ModelRequest(
                model_id=model.model_id,
                messages=messages,
                max_output_tokens=output_tokens,
                temperature=0.2,
                timeout_seconds=timeout
            )
        )

        usage = response.token_usage

        actual_cost = (
            estimator.calculate_usage_cost(
                model,
                usage
            )
            if usage is not None
            else None
        )

        budget.reconcile(
            reservation_id=reservation.reservation_id,
            actual_cost_usd=actual_cost,
            token_usage=usage,
            successful=True
        )

        reservation = None

        finish_reason = response.finish_reason

        success = (
            bool(response.content.strip())
            and finish_reason == "stop"
            and not budget.budget_exceeded
            and budget.remaining_time() > 0
        )

        if success:
            answer = response.content

        elif budget.budget_exceeded:
            error = "Cost budget exceeded"

        elif budget.remaining_time() <= 0:
            error = "Execution deadline exceeded"

        else:
            error = "Incomplete or empty model response"

    except Exception as exc:

        if reservation is not None:

            budget.reconcile(
                reservation_id=reservation.reservation_id,
                actual_cost_usd=None,
                token_usage=None,
                successful=False
            )

        error = str(exc)

    snapshot = budget.snapshot()

    records = budget.records()

    usage_known = (
        bool(records)
        and all(
            record.token_usage is not None
            for record in records
        )
    )

    total_tokens = (
        sum(
            record.token_usage.total_tokens
            for record in records
        )
        if usage_known
        else 0 if not records else None
    )

    return {
        "success": success,
        "status": (
            "SUCCESS"
            if success
            else "FAILED"
        ),
        "model_id": model.model_id,
        "answer": answer,
        "finish_reason": finish_reason,
        "latency_ms": (
            perf_counter() - started_at
        ) * 1000,
        "estimated_cost_usd": (
            None
            if snapshot.usage_uncertain
            else snapshot.accounted_cost_usd
        ),
        "accounted_cost_usd": (
            snapshot.accounted_cost_usd
        ),
        "total_tokens": total_tokens,
        "total_attempts": snapshot.total_attempts,
        "cost_uncertain": snapshot.usage_uncertain,
        "budget_exceeded": snapshot.budget_exceeded,
        "deadline_exceeded": snapshot.deadline_exceeded,
        "error": error
    }