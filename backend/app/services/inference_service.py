from collections.abc import Callable

from app.api.schemas.inference import InferenceRequest
from app.core.logging import get_logger
from app.workflow.executor import GraphExecutor
from app.workflow.state import WorkflowResult


logger = get_logger(__name__)


class InferenceService:

    def __init__(
        self,
        executor_factory: Callable[[], GraphExecutor] | None = None
    ):
        self.executor_factory = (
            executor_factory
            if executor_factory is not None
            else GraphExecutor
        )

    def execute(
        self,
        request: InferenceRequest
    ) -> WorkflowResult:

        executor = self.executor_factory()

        try:
            result = executor.execute(request)

            logger.info(
                "Inference completed: execution_id=%s "
                "status=%s route=%s",
                result.execution_id,
                result.status.value,
                result.route
            )

            return result

        finally:
            try:
                executor.close()

            except Exception:
                logger.warning(
                    "Inference provider cleanup failed"
                )


def get_inference_service() -> InferenceService:
    return InferenceService()