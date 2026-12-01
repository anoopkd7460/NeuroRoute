from unittest.mock import MagicMock

import pytest

from app.api.schemas.inference import (
    ExecutionStatus,
    InferenceRequest
)
from app.core.exceptions import (
    BudgetExceededError,
    ProviderError
)
from app.services.inference_service import (
    InferenceService,
    get_inference_service
)
from app.workflow.state import WorkflowResult


@pytest.fixture
def request_data():
    return InferenceRequest(
        prompt="What is AI?"
    )


@pytest.fixture
def executor():
    executor = MagicMock()

    executor.execute.return_value = WorkflowResult(
        success=True,
        execution_id="test-execution",
        status=ExecutionStatus.SUCCESS,
        answer="Artificial intelligence is AI.",
        route="FAST",
        selected_model="test-fast"
    )

    return executor


def test_service_execution(executor, request_data):
    service = InferenceService(
        executor_factory=lambda: executor
    )

    result = service.execute(request_data)

    assert result.success
    assert result.answer
    executor.execute.assert_called_once_with(request_data)


def test_executor_cleanup(executor, request_data):
    service = InferenceService(
        executor_factory=lambda: executor
    )

    service.execute(request_data)

    executor.close.assert_called_once()


def test_cleanup_after_budget_error(
    executor,
    request_data
):
    executor.execute.side_effect = BudgetExceededError(
        "Insufficient budget"
    )

    service = InferenceService(
        executor_factory=lambda: executor
    )

    with pytest.raises(BudgetExceededError):
        service.execute(request_data)

    executor.close.assert_called_once()


def test_provider_initialization_failure(request_data):
    factory = MagicMock(
        side_effect=ProviderError(
            "Provider unavailable"
        )
    )

    service = InferenceService(
        executor_factory=factory
    )

    with pytest.raises(ProviderError):
        service.execute(request_data)

    factory.assert_called_once()


def test_cleanup_error_preserves_result(
    executor,
    request_data
):
    executor.close.side_effect = RuntimeError(
        "Cleanup failed"
    )

    service = InferenceService(
        executor_factory=lambda: executor
    )

    result = service.execute(request_data)

    assert result.success


def test_service_factory():
    service = get_inference_service()

    assert isinstance(
        service,
        InferenceService
    )