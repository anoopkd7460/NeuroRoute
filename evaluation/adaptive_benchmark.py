import json

from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

from app.core.config import get_settings

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest
)

from app.models.registry import build_registry

from app.models.groq_provider import GroqProvider

from app.planner.graph_planner import GraphPlanner

from app.planner.routing_policy import RoutingPolicy

from app.storage.performance_store import PerformanceStore

from app.workflow.executor import GraphExecutor


ROOT = Path(__file__).resolve().parents[1]

RESULTS_DIRECTORY = (
    ROOT / "evaluation" / "results"
)

CALIBRATION_PROMPTS = [
    "What does RAM stand for?",
    "What does URL stand for?",
    "What does HTML stand for?",
    "What does DNS stand for?",
    "What does GPU stand for?"
]

HELD_OUT_PROMPT = "What does TCP stand for?"


def analysis_key(analysis):

    return (
        analysis.task_category.value,
        analysis.complexity.value,
        analysis.risk_level.value
    )


def run_adaptive_benchmark():

    settings = get_settings()

    registry = build_registry(settings)

    model_ids = [
        settings.FAST_MODEL_ID,
        settings.STRONG_MODEL_ID
    ]

    constraints = ExecutionConstraints(
        max_cost_usd=0.01,
        max_latency_seconds=60,
        max_output_tokens=4096,
        allow_escalation=False
    )

    RESULTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    calibration_results = []

    with TemporaryDirectory(
        prefix="neuroroute_adaptive_"
    ) as directory:

        database_path = (
            Path(directory) / "performance.db"
        )

        store = PerformanceStore(
            database_url=(
                f"sqlite:///{database_path.as_posix()}"
            )
        )

        provider = GroqProvider()

        executor = GraphExecutor(
            provider=provider,
            registry=registry,
            performance_store=store
        )

        try:

            held_out_request = InferenceRequest(
                prompt=HELD_OUT_PROMPT,
                constraints=constraints
            )

            held_out_analysis = (
                executor.analyzer.analyze(
                    held_out_request
                )
            )

            expected_key = analysis_key(
                held_out_analysis
            )

            print(
                "Evaluation task group:",
                expected_key
            )

            baseline_planner = GraphPlanner(
                RoutingPolicy(registry)
            )

            baseline_plan = baseline_planner.plan(
                held_out_request,
                held_out_analysis
            )

            forced_planners = {}

            for model_id in model_ids:

                forced_registry = build_registry(
                    settings
                )

                for model in forced_registry.list_models(
                    enabled_only=False
                ):

                    if model.model_id != model_id:

                        forced_registry.set_enabled(
                            model.model_id,
                            False
                        )

                forced_planners[model_id] = GraphPlanner(
                    RoutingPolicy(forced_registry)
                )

            for index, prompt in enumerate(
                CALIBRATION_PROMPTS,
                start=1
            ):

                request = InferenceRequest(
                    prompt=prompt,
                    constraints=constraints
                )

                analysis = executor.analyzer.analyze(
                    request
                )

                if analysis_key(analysis) != expected_key:

                    raise ValueError(
                        "Calibration request belongs "
                        "to a different task group: "
                        f"{prompt}"
                    )

                ordered_models = (
                    model_ids
                    if index % 2 == 1
                    else list(reversed(model_ids))
                )

                for model_id in ordered_models:

                    plan = forced_planners[
                        model_id
                    ].plan(
                        request,
                        analysis
                    )

                    assert plan.selected_model == model_id

                    result = executor.execute(
                        request=request,
                        analysis=analysis,
                        plan=plan
                    )

                    metrics = result.metrics

                    row = {
                        "prompt": prompt,
                        "model_id": result.selected_model,
                        "success": result.success,

                        "quality": (
                            result.verification.confidence_score
                            if result.verification
                            else None
                        ),

                        "latency_ms": (
                            metrics.latency_ms
                            if metrics
                            else None
                        ),

                        "estimated_cost_usd": (
                            metrics.estimated_cost_usd
                            if metrics
                            else None
                        ),

                        "errors": result.errors
                    }

                    calibration_results.append(row)

                    print(
                        f"[{len(calibration_results)}/10]",
                        model_id,
                        "| Success:", result.success,
                        "| Quality:", row["quality"],
                        "| Cost:", row["estimated_cost_usd"],
                        flush=True
                    )

                    sleep(3)

            history = store.get_performance(
                task_category=expected_key[0],
                complexity=expected_key[1],
                risk_level=expected_key[2]
            )

            print("\nLEARNED PERFORMANCE HISTORY")

            for model_id, performance in history.items():

                print(
                    json.dumps(
                        asdict(performance),
                        indent=2
                    )
                )

            ready = all(
                model_id in history
                and history[model_id].observations
                >= settings.MIN_OPTIMIZATION_OBSERVATIONS
                for model_id in model_ids
            )

            adaptive_planner = GraphPlanner(
                RoutingPolicy(
                    registry,
                    performance_store=store
                )
            )

            adaptive_plan = adaptive_planner.plan(
                held_out_request,
                held_out_analysis
            )

            print("\nHELD-OUT REQUEST")
            print(HELD_OUT_PROMPT)

            print(
                "Default model:",
                baseline_plan.selected_model
            )

            print(
                "Default reason:",
                baseline_plan.routing_reason
            )

            print(
                "Adaptive model:",
                adaptive_plan.selected_model
            )

            print(
                "Adaptive reason:",
                adaptive_plan.routing_reason
            )

            print(
                "History threshold reached:",
                ready
            )

            result = executor.execute(
                request=held_out_request,
                analysis=held_out_analysis,
                plan=adaptive_plan
            )

            report = {
                "calibration_requests": len(
                    CALIBRATION_PROMPTS
                ),

                "calibration_executions": len(
                    calibration_results
                ),

                "task_group": expected_key,

                "minimum_observations_reached": ready,

                "performance_history": {
                    model_id: asdict(performance)
                    for model_id, performance
                    in history.items()
                },

                "default_model": (
                    baseline_plan.selected_model
                ),

                "default_routing_reason": (
                    baseline_plan.routing_reason
                ),

                "adaptive_model": (
                    adaptive_plan.selected_model
                ),

                "adaptive_routing_reason": (
                    adaptive_plan.routing_reason
                ),

                "model_selection_changed": (
                    baseline_plan.selected_model
                    != adaptive_plan.selected_model
                ),

                "held_out_prompt": HELD_OUT_PROMPT,

                "held_out_success": result.success,

                "held_out_answer": result.answer,

                "held_out_metrics": (
                    result.metrics.model_dump(
                        mode="json"
                    )
                    if result.metrics
                    else None
                ),

                "calibration_results": (
                    calibration_results
                ),

                "limitations": [
                    "Calibration used genuine provider calls.",
                    "Model selection was forced during "
                    "calibration to collect observations.",
                    "Calibration history was isolated "
                    "from the application database.",
                    "Internal verification scores are "
                    "quality proxies.",
                    "A model switch is not required for "
                    "adaptive policy execution.",
                    "This is a single held-out routing test."
                ]
            }

            output_path = (
                RESULTS_DIRECTORY
                / "adaptive_benchmark_report.json"
            )

            output_path.write_text(
                json.dumps(
                    report,
                    indent=2,
                    ensure_ascii=False,
                    allow_nan=False
                ),
                encoding="utf-8"
            )

            print(
                "\nHeld-out execution success:",
                result.success
            )

            print(
                "Model selection changed:",
                report["model_selection_changed"]
            )

            print("\nReport:", output_path)

        finally:

            executor.close()

            provider.close()

            store.close()


if __name__ == "__main__":

    run_adaptive_benchmark()