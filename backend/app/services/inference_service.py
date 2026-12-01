from collections.abc import Callable

from app.api.schemas.inference import InferenceRequest

from app.core.logging import get_logger

from app.observability.trace_service import TraceService

from app.storage.trace_store import (
    TraceStore,
    get_trace_store
)

from app.workflow.executor import GraphExecutor

from app.workflow.state import WorkflowResult


logger = get_logger(__name__)


class InferenceService:

    def __init__(
        self,
        executor_factory: Callable[
            [], GraphExecutor
        ] | None = None,

        trace_store: TraceStore | None = None
    ):

        self.executor_factory = (
            executor_factory
            if executor_factory is not None
            else GraphExecutor
        )

        self.trace_service = None

        if trace_store is not None:

            self.trace_service = TraceService(
                trace_store
            )

        elif executor_factory is None:

            try:

                self.trace_service = TraceService(
                    get_trace_store()
                )

            except Exception:

                logger.warning(
                    "Execution trace storage unavailable"
                )

    def execute(
        self,
        request: InferenceRequest
    ) -> WorkflowResult:

        executor = self.executor_factory()

        try:

            result = executor.execute(request)

            if self.trace_service is not None:

                try:

                    self.trace_service.record(result)

                except Exception:

                    logger.warning(
                        "Unable to persist execution trace: %s",
                        result.execution_id
                    )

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