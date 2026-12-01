import argparse
import hashlib
import json

from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter, sleep

from app.core.config import get_settings

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest,
    Modality
)

from app.models.groq_provider import GroqProvider
from app.models.registry import get_model_registry

from app.retrieval.document_service import (
    get_document_service
)

from app.workflow.executor import GraphExecutor

from evaluation.baselines.static_inference import (
    run_static_inference
)

from evaluation.quality_evaluator import (
    evaluate_answer
)


ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ROOT
    / "evaluation"
    / "datasets"
    / "benchmark_requests.json"
)

DOCUMENT_PATH = (
    ROOT
    / "data"
    / "samples"
    / "neuroroute_sample_report.txt"
)

RESULTS_DIRECTORY = (
    ROOT
    / "evaluation"
    / "results"
)

STRATEGIES = [
    "STATIC_FAST",
    "STATIC_STRONG",
    "NEUROROUTE"
]


def load_dataset():

    requests = json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )

    ids = [
        request["request_id"]
        for request in requests
    ]

    if len(requests) != 40:
        raise ValueError(
            "Expected exactly 40 benchmark requests"
        )

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Duplicate benchmark request IDs"
        )

    return requests


def prepare_document():

    service = get_document_service()

    response = service.ingest(
        filename=DOCUMENT_PATH.name,
        content=DOCUMENT_PATH.read_bytes()
    )

    return response.document.document_id


def load_checkpoint(path):

    if not path.exists():
        return {}

    records = {}

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        row = json.loads(line)

        key = (
            row["request_id"],
            row["strategy"]
        )

        records[key] = row

    return records


def save_checkpoint(path, row):

    with path.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(
                row,
                ensure_ascii=False,
                allow_nan=False
            ) + "\n"
        )

        file.flush()


def get_context(request, document_context):

    if request["category"] == "DOCUMENT_QA":
        return document_context

    return request.get("context")


def run_neuroroute(
    executor,
    request,
    constraints,
    document_id=None
):

    started_at = perf_counter()

    prompt = request["prompt"]

    document_ids = []

    modality = Modality.TEXT

    if request["category"] == "DOCUMENT_QA":

        if not document_id:
            raise ValueError(
                "Document ID is required"
            )

        modality = Modality.DOCUMENT

        document_ids = [document_id]

    elif request.get("context"):

        prompt = (
            f"Reference material:\n"
            f"{request['context']}\n\n"
            f"Question:\n{prompt}"
        )

    try:

        result = executor.execute(
            InferenceRequest(
                prompt=prompt,
                modality=modality,
                document_ids=document_ids,
                constraints=constraints
            )
        )

    except Exception as exc:

        return {
            "success": False,
            "status": "FAILED",
            "model_id": None,
            "answer": None,
            "route": None,
            "routing_reason": None,
            "latency_ms": (
                perf_counter() - started_at
            ) * 1000,
            "estimated_cost_usd": None,
            "accounted_cost_usd": None,
            "total_tokens": None,
            "total_attempts": None,
            "cost_uncertain": True,
            "budget_exceeded": None,
            "deadline_exceeded": None,
            "retry_count": None,
            "escalation_count": None,
            "verification_score": None,
            "error": str(exc)
        }

    metrics = result.metrics

    return {
        "success": result.success,
        "status": result.status.value,
        "model_id": result.selected_model,
        "answer": result.answer,
        "route": result.route,
        "routing_reason": result.routing_reason,

        "latency_ms": (
            perf_counter() - started_at
        ) * 1000,

        "estimated_cost_usd": (
            metrics.estimated_cost_usd
            if metrics else None
        ),

        "accounted_cost_usd": (
            metrics.accounted_cost_usd
            if metrics else None
        ),

        "total_tokens": (
            metrics.token_usage.total_tokens
            if metrics and metrics.token_usage
            else None
        ),

        "total_attempts": (
            metrics.total_attempts
            if metrics else None
        ),

        "cost_uncertain": (
            metrics.cost_uncertain
            if metrics else True
        ),

        "budget_exceeded": (
            metrics.budget_exceeded
            if metrics else None
        ),

        "deadline_exceeded": (
            metrics.deadline_exceeded
            if metrics else None
        ),

        "retry_count": (
            metrics.retry_count
            if metrics else None
        ),

        "escalation_count": (
            metrics.escalation_count
            if metrics else None
        ),

        "verification_score": (
            result.verification.confidence_score
            if result.verification
            else None
        ),

        "error": (
            "; ".join(result.errors)
            if result.errors
            else None
        )
    }


def run_benchmark(limit, delay, run_name):

    settings = get_settings()

    registry = get_model_registry()

    requests = load_dataset()[:limit]

    constraints = ExecutionConstraints(
        max_cost_usd=0.01,
        max_latency_seconds=60,
        max_output_tokens=4096,
        allow_escalation=True
    )

    RESULTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    checkpoint_path = (
        RESULTS_DIRECTORY
        / f"{run_name}.jsonl"
    )

    metadata_path = (
        RESULTS_DIRECTORY
        / f"{run_name}_metadata.json"
    )

    metadata = {
        "dataset_sha256": hashlib.sha256(
            DATASET_PATH.read_bytes()
        ).hexdigest(),

        "document_sha256": hashlib.sha256(
            DOCUMENT_PATH.read_bytes()
        ).hexdigest(),

        "request_count": len(requests),

        "strategies": STRATEGIES,

        "constraints": constraints.model_dump(
            mode="json"
        ),

        "fast_model": settings.FAST_MODEL_ID,

        "strong_model": settings.STRONG_MODEL_ID,

        "judge_model": settings.STRONG_MODEL_ID,

        "adaptive_history_enabled": False
    }

    if metadata_path.exists():

        previous = json.loads(
            metadata_path.read_text(
                encoding="utf-8"
            )
        )

        if previous != metadata:
            raise ValueError(
                "Benchmark configuration changed. "
                "Use a different run name."
            )

    else:

        if checkpoint_path.exists():
            raise ValueError(
                "Checkpoint metadata missing"
            )

        metadata_path.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8"
        )

    completed = load_checkpoint(
        checkpoint_path
    )

    document_context = DOCUMENT_PATH.read_text(
        encoding="utf-8"
    )

    document_id = None

    if any(
        request["category"] == "DOCUMENT_QA"
        for request in requests
    ):

        document_id = prepare_document()

    provider = GroqProvider()

    executor = GraphExecutor(
        provider=provider,
        registry=registry
    )

    fast_model = registry.get(
        settings.FAST_MODEL_ID
    )

    strong_model = registry.get(
        settings.STRONG_MODEL_ID
    )

    expected = len(requests) * len(STRATEGIES)

    print("Benchmark:", run_name)
    print("Requests:", len(requests))
    print("Total workflows:", expected)
    print("Already completed:", len(completed))

    try:

        for index, request in enumerate(requests):

            request_id = request["request_id"]

            context = get_context(
                request,
                document_context
            )

            offset = index % len(STRATEGIES)

            ordered_strategies = (
                STRATEGIES[offset:]
                + STRATEGIES[:offset]
            )

            for strategy in ordered_strategies:

                key = (
                    request_id,
                    strategy
                )

                if key in completed:
                    continue

                print(
                    f"\n[{len(completed) + 1}/{expected}] "
                    f"{request_id} | "
                    f"{request['category']} | "
                    f"{strategy}",
                    flush=True
                )

                if strategy == "NEUROROUTE":

                    result = run_neuroroute(
                        executor,
                        request,
                        constraints,
                        document_id
                    )

                else:

                    model = (
                        fast_model
                        if strategy == "STATIC_FAST"
                        else strong_model
                    )

                    result = run_static_inference(
                        provider=provider,
                        model=model,
                        prompt=request["prompt"],
                        context=context,
                        constraints=constraints
                    )

                    result.update({
                        "route": strategy,
                        "routing_reason": (
                            "Fixed model baseline"
                        ),
                        "retry_count": 0,
                        "escalation_count": 0,
                        "verification_score": None
                    })

                if delay > 0:
                    sleep(delay)

                quality = evaluate_answer(
                    provider=provider,
                    judge_model=strong_model,
                    request=request,
                    answer=result["answer"],
                    context=context
                )

                row = {
                    "request_id": request_id,
                    "category": request["category"],
                    "strategy": strategy,
                    "prompt": request["prompt"],

                    "reference_answer": (
                        request["reference_answer"]
                    ),

                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),

                    **result,
                    **quality
                }

                save_checkpoint(
                    checkpoint_path,
                    row
                )

                completed[key] = row

                print(
                    "Status:", row["status"],
                    "| Quality:", row["quality_score"],
                    "| Latency:",
                    round(row["latency_ms"], 2),
                    "ms",
                    "| Cost:",
                    row["estimated_cost_usd"],
                    flush=True
                )

                diagnostic = (
                    str(row.get("error") or "")
                    + " "
                    + str(
                        row.get("explanation") or ""
                    )
                ).lower()

                if "rate limit" in diagnostic:

                    print(
                        "Provider rate limit encountered. "
                        "Completed results saved. "
                        "Resume after the limit resets."
                    )

                    return

                if delay > 0:
                    sleep(delay)

        print("\nBENCHMARK COMPLETED")

    finally:

        executor.close()

        provider.close()

        print(
            "Saved workflows:",
            len(completed)
        )

        print(
            "Checkpoint:",
            checkpoint_path
        )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=40
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3
    )

    parser.add_argument(
        "--run-name",
        default="full_benchmark"
    )

    args = parser.parse_args()

    if not 1 <= args.limit <= 40:

        parser.error(
            "Limit must be between 1 and 40"
        )

    if args.delay < 0:

        parser.error(
            "Delay cannot be negative"
        )

    if not all(
        char.isalnum()
        or char in "-_"
        for char in args.run_name
    ):

        parser.error(
            "Invalid run name"
        )

    if not args.run_name:

        parser.error(
            "Run name cannot be empty"
        )

    run_benchmark(
        limit=args.limit,
        delay=args.delay,
        run_name=args.run_name
    )


if __name__ == "__main__":

    main()