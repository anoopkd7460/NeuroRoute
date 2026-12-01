from app.storage.performance_store import (
    PerformanceObservation,
    PerformanceStore,
    get_performance_store
)

from app.core.logging import get_logger

logger = get_logger(__name__)

import re

from time import perf_counter

from app.api.schemas.graph import (
    ExecutionGraph,
    NodeStatus
)

from app.api.schemas.inference import (
    ExecutionStatus,
    InferenceRequest
)

from app.intelligence.request_analyzer import (
    RequestAnalysis,
    get_request_analyzer
)

from app.models.base_provider import BaseProvider
from app.models.groq_provider import GroqProvider

from app.models.registry import (
    ModelRegistry,
    get_model_registry
)

from app.optimization.metrics import MetricsCollector

from app.planner.graph_planner import GraphPlanner
from app.planner.routing_policy import RoutingPolicy

from app.workflow.graph import GraphCompiler

from app.workflow.state import (
    NodeResult,
    WorkflowResult,
    WorkflowState,
    create_initial_state
)


class GraphExecutor:

    def __init__(
        self,
        provider: BaseProvider | None = None,
        registry: ModelRegistry | None = None,
        planner: GraphPlanner | None = None,
        performance_store: PerformanceStore | None = None
    ):

        self.registry = (
            registry
            if registry is not None
            else get_model_registry()
        )

        self.owns_provider = provider is None

        self.provider = (
            provider
            if provider is not None
            else GroqProvider()
        )

        self.analyzer = get_request_analyzer()

        self.performance_store = performance_store

        if (
            self.performance_store is None
            and provider is None
            and registry is None
            and planner is None
        ):

            try:

                self.performance_store = (
                    get_performance_store()
                )

            except Exception:

                logger.warning(
                    "Performance history unavailable"
                )

        self.planner = (
            planner
            if planner is not None
            else GraphPlanner(
                RoutingPolicy(
                    self.registry,
                    performance_store=self.performance_store
                )
            )
        )

        self.compiler = GraphCompiler(
            self.provider,
            self.registry
        )

        self.metrics_collector = MetricsCollector()

    def execute(
        self,
        request: InferenceRequest,
        analysis: RequestAnalysis | None = None,
        plan: ExecutionGraph | None = None
    ) -> WorkflowResult:

        started_at = perf_counter()

        if analysis is None:

            analysis = self.analyzer.analyze(
                request
            )

        if plan is None:

            plan = self.planner.plan(
                request,
                analysis
            )

        state = create_initial_state(
            request=request,
            analysis=analysis,
            plan=plan,
            started_at=started_at
        )

        workflow = self.compiler.compile(
            plan
        )

        final_state = workflow.invoke(
            state,
            config={
                "recursion_limit": max(
                    25,
                    len(plan.nodes) * 3
                )
            }
        )

        result = self.build_result(
            final_state
        )

        self.record_performance(final_state)

        return result

    def record_performance(
        self,
        state: WorkflowState
    ):

        if self.performance_store is None:
            return

        analysis = state["analysis"]
        results = state["results"]
        records = state["budget"].records()

        stages = [
            ("primary_inference", "verification"),
            ("escalation", "final_verification")
        ]

        for inference_id, verification_id in stages:

            candidate = results.get(inference_id)

            if (
                candidate is None
                or candidate.model_id is None
                or candidate.status == NodeStatus.SKIPPED
            ):
                continue

            attempts = [
                record
                for record in records
                if record.node_id == inference_id
            ]

            if not attempts:
                continue

            verification_node = results.get(
                verification_id
            )

            verification = (
                verification_node.verification
                if verification_node is not None
                else None
            )

            reliable = (
                candidate.status == NodeStatus.SUCCESS
                and candidate.finish_reason == "stop"
            )

            quality = (
                verification.confidence_score
                if reliable and verification is not None
                else 0.0
            )

            verification_type = (
                "SEMANTIC"
                if verification is not None
                and any(
                    reason.startswith("Relevance:")
                    for reason in verification.reasons
                )
                else "STRUCTURAL"
                if verification is not None
                else "UNAVAILABLE"
            )

            stage_records = [
                record
                for record in records
                if record.node_id in {
                    inference_id,
                    verification_id
                }
            ]

            observation = PerformanceObservation(
                execution_id=state["execution_id"],
                node_id=inference_id,
                task_category=analysis.task_category.value,
                complexity=analysis.complexity.value,
                risk_level=analysis.risk_level.value,
                model_id=candidate.model_id,
                quality=quality,
                reliable=reliable,

                cost_usd=sum(
                    record.estimated_cost_usd
                    for record in stage_records
                ),

                latency_ms=(
                    candidate.latency_ms
                    + (
                        verification_node.latency_ms
                        if verification_node is not None
                        else 0.0
                    )
                ),

                verification_type=verification_type,

                cost_uncertain=any(
                    record.cost_uncertain
                    for record in stage_records
                )
            )

            try:

                self.performance_store.record(
                    observation
                )

            except Exception:

                logger.warning(
                    "Unable to persist performance observation"
                )

    @staticmethod
    def build_sources(
        results: dict[str, NodeResult],
        answer: str | None
    ) -> list[dict]:

        fusion = results.get(
            "retrieval_fusion"
        )

        if fusion is None:
            return []

        cited = set(
            re.findall(
                r"\[S(\d+)\]",
                answer or ""
            )
        )

        sources = []

        for index, hit in enumerate(
            fusion.retrieval_hits,
            start=1
        ):

            chunk = hit.chunk

            sources.append({
                "source_id": f"S{index}",
                "document_id": chunk.document_id,
                "chunk_id": chunk.chunk_id,
                "filename": chunk.filename,
                "page_number": chunk.page_number,
                "text": chunk.text,
                "retrieval_method": hit.retrieval_method,
                "score": hit.score,
                "rank": hit.rank,
                "cited": str(index) in cited
            })

        return sources

    def build_result(
        self,
        state: WorkflowState
    ) -> WorkflowResult:

        plan = state["plan"]

        analysis = state["analysis"]

        results = dict(
            state["results"]
        )

        for node in plan.nodes:

            if node.node_id not in results:

                results[node.node_id] = NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.SKIPPED
                )

        final_graph = plan.model_copy(
            deep=True
        )

        for node in final_graph.nodes:
            node.status = (
                results[node.node_id].status
            )

        completed = [
            node.node_id
            for node in final_graph.nodes
            if results[node.node_id].status
            == NodeStatus.SUCCESS
        ]

        failed = [
            node.node_id
            for node in final_graph.nodes
            if results[node.node_id].status in {
                NodeStatus.FAILED,
                NodeStatus.BUDGET_EXCEEDED
            }
        ]

        skipped = [
            node.node_id
            for node in final_graph.nodes
            if results[node.node_id].status
            == NodeStatus.SKIPPED
        ]

        primary = results.get(
            "primary_inference"
        )

        escalation = results.get(
            "escalation"
        )

        used_escalation = (
            escalation is not None
            and escalation.status
            == NodeStatus.SUCCESS
        )

        candidate = (
            escalation
            if used_escalation
            else primary
        )

        verification_node = (
            results.get("final_verification")
            if "final_verification"
            in state["results"]
            else results.get("verification")
        )

        verification = (
            verification_node.verification
            if verification_node is not None
            else None
        )

        terminal = results.get(
            plan.terminal_node
        )

        metrics = self.metrics_collector.collect(
            state["budget"]
        )

        budget_exceeded = (
            metrics.budget_exceeded
            or any(
                result.status
                == NodeStatus.BUDGET_EXCEEDED
                for result in results.values()
            )
        )

        metrics.budget_exceeded = budget_exceeded

        success = (
            terminal is not None
            and terminal.status
            == NodeStatus.SUCCESS
            and candidate is not None
            and candidate.status
            == NodeStatus.SUCCESS
            and bool(candidate.content)
            and not budget_exceeded
            and not metrics.deadline_exceeded
        )

        status = (
            ExecutionStatus.BUDGET_EXCEEDED
            if budget_exceeded
            else ExecutionStatus.SUCCESS
            if success
            else ExecutionStatus.FAILED
        )

        errors = [
            f"{node_id}: {result.error}"
            for node_id, result in results.items()
            if result.error
        ]

        if metrics.deadline_exceeded:

            errors.append(
                "Execution deadline exceeded"
            )

        if metrics.budget_exceeded:

            errors.append(
                "Execution budget exceeded "
                "or further inference blocked"
            )

        answer = (
            candidate.content
            if success
            else None
        )

        sources = self.build_sources(
            results,
            answer
        )

        return WorkflowResult(
            success=success,

            execution_id=state["execution_id"],

            status=status,

            answer=answer,

            route=plan.route,

            routing_reason=plan.routing_reason,

            selected_model=(
                candidate.model_id
                if candidate and candidate.model_id
                else plan.selected_model
            ),

            complexity=analysis.complexity,

            risk_level=analysis.risk_level,

            verification=verification,

            metrics=metrics,

            graph=final_graph.model_dump(
                mode="json"
            ),

            sources=sources,

            errors=errors,

            node_results=results,

            completed_nodes=completed,

            failed_nodes=failed,

            skipped_nodes=skipped
        )

    def close(self):

        if self.owns_provider:

            close = getattr(
                self.provider,
                "close",
                None
            )

            if close is not None:
                close()