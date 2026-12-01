from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from app.storage.trace_store import (
    TraceStore,
    get_trace_store
)


router = APIRouter(
    tags=["Observability"]
)


@router.get("/executions")
def list_executions(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    store: TraceStore = Depends(
        get_trace_store
    )
):

    executions = store.list_executions(
        limit=limit
    )

    return {
        "count": len(executions),
        "executions": executions
    }


@router.get("/executions/{execution_id}")
def get_execution(

    execution_id: str,

    store: TraceStore = Depends(
        get_trace_store
    )
):

    trace = store.get_execution(
        execution_id
    )

    if trace is None:

        raise HTTPException(
            status_code=404,
            detail="Execution trace not found"
        )

    return trace


@router.get("/metrics/summary")
def get_metrics_summary(

    store: TraceStore = Depends(
        get_trace_store
    )
):

    return store.summary()