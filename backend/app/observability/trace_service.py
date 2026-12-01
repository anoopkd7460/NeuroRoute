from app.storage.trace_store import TraceStore

from app.workflow.state import WorkflowResult


class TraceService:

    def __init__(self, store: TraceStore):

        self.store = store

    @staticmethod
    def sanitize_verification(verification):

        if verification is None:
            return None

        semantic = any(
            reason.startswith("Relevance:")
            for reason in verification.reasons
        )

        return {
            "passed": verification.passed,

            "confidence_score": (
                verification.confidence_score
            ),

            "escalation_required": (
                verification.escalation_required
            ),

            "verification_type": (
                "SEMANTIC"
                if semantic
                else "STRUCTURAL"
            )
        }

    @staticmethod
    def sanitize_graph(graph: dict) -> dict:

        graph_fields = {
            "graph_id",
            "entry_node",
            "terminal_node",
            "route",
            "routing_reason",
            "selected_model",
            "escalation_model",
            "estimated_cost",
            "estimated_max_path_cost",
            "planning_latency_ms"
        }

        node_fields = {
            "node_id",
            "node_type",
            "display_name",
            "model_id",
            "dependencies",
            "estimated_cost",
            "status"
        }

        edge_fields = {
            "source",
            "target",
            "condition"
        }

        metadata_fields = {
            "task_category",
            "complexity",
            "risk_level",
            "modality",
            "retrieval_required",
            "eligible_models",
            "verification_mode",
            "max_cost_usd",
            "max_latency_seconds",
            "topological_order",
            "transcription_model",
            "estimated_transcription_cost"
        }

        sanitized = {
            key: value
            for key, value in graph.items()
            if key in graph_fields
        }

        sanitized["nodes"] = [
            {
                key: value
                for key, value in node.items()
                if key in node_fields
            }
            for node in graph.get("nodes", [])
        ]

        sanitized["edges"] = [
            {
                key: value
                for key, value in edge.items()
                if key in edge_fields
            }
            for edge in graph.get("edges", [])
        ]

        sanitized["metadata"] = {
            key: value

            for key, value in (
                graph.get("metadata") or {}
            ).items()

            if key in metadata_fields
        }

        return sanitized

    def build_trace(
        self,
        result: WorkflowResult
    ) -> dict:

        data = result.model_dump(mode="json")

        nodes = {}

        for node_id, node in result.node_results.items():

            nodes[node_id] = {

                "node_id": node.node_id,
                "status": node.status.value,
                "model_id": node.model_id,
                "latency_ms": node.latency_ms,
                "estimated_cost": node.estimated_cost,
                "retry_count": node.retry_count,
                "finish_reason": node.finish_reason,

                "token_usage": (
                    node.token_usage.model_dump(
                        mode="json"
                    )
                    if node.token_usage is not None
                    else None
                ),

                "verification": (
                    self.sanitize_verification(
                        node.verification
                    )
                ),

                "has_error": bool(node.error),

                "retrieved_chunks": len(
                    node.retrieval_hits
                )
            }

        return {
            "execution_id": result.execution_id,
            "success": result.success,
            "status": result.status.value,
            "route": result.route,
            "routing_reason": result.routing_reason,
            "selected_model": result.selected_model,
            "complexity": data.get("complexity"),
            "risk_level": data.get("risk_level"),

            "verification": (
                self.sanitize_verification(
                    result.verification
                )
            ),

            "metrics": data.get("metrics"),

            "graph": self.sanitize_graph(
                result.graph
            ),

            "node_results": nodes,

            "completed_nodes": result.completed_nodes,
            "failed_nodes": result.failed_nodes,
            "skipped_nodes": result.skipped_nodes,

            "source_count": len(result.sources),

            "error_count": len(result.errors)
        }

    def record(
        self,
        result: WorkflowResult
    ):

        trace = self.build_trace(result)

        self.store.record(trace)