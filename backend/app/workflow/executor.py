from time import perf_counter

from app.api.schemas.graph import (
    ExecutionGraph,
    NodeStatus
)

from app.api.schemas.inference import (
    ExecutionMetrics,
    ExecutionStatus,
    InferenceRequest,
    TokenUsage
)

from app.intelligence.request_analyzer import (
    RequestAnalysis,
    get_request_analyzer
)

from app.models.base_provider import (
    BaseProvider
)

from app.models.groq_provider import (
    GroqProvider
)

from app.models.registry import (
    ModelRegistry,
    get_model_registry
)

from app.planner.graph_planner import (
    GraphPlanner
)

from app.planner.routing_policy import (
    RoutingPolicy
)

from app.workflow.graph import (
    GraphCompiler
)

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
        planner: GraphPlanner | None = None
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

        self.planner = (
            planner
            if planner is not None
            else GraphPlanner(
                RoutingPolicy(self.registry)
            )
        )

        self.compiler = GraphCompiler(
            self.provider,
            self.registry
        )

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

        return self.build_result(
            final_state
        )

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

            result = results[node.node_id]

            node.status = result.status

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

        budget_exceeded = any(
            result.status
            == NodeStatus.BUDGET_EXCEEDED
            for result in results.values()
        )

        success = (

            terminal is not None

            and terminal.status
            == NodeStatus.SUCCESS

            and candidate is not None

            and candidate.status
            == NodeStatus.SUCCESS

            and bool(candidate.content)

            and not budget_exceeded
        )

        status = (

            ExecutionStatus.BUDGET_EXCEEDED

            if budget_exceeded

            else ExecutionStatus.SUCCESS

            if success

            else ExecutionStatus.FAILED
        )

        model_results = [

            result

            for result in state["results"].values()

            if result.model_id is not None
        ]

        reported_usage = [

            result.token_usage

            for result in model_results

            if result.token_usage is not None
        ]

        usage_complete = (

            bool(model_results)

            and len(reported_usage)
            == len(model_results)

            and all(
                result.retry_count == 0
                for result in model_results
            )
        )

        usage = None

        if usage_complete:

            usage = TokenUsage(
                input_tokens=sum(
                    item.input_tokens
                    for item in reported_usage
                ),
                output_tokens=sum(
                    item.output_tokens
                    for item in reported_usage
                ),
                total_tokens=sum(
                    item.total_tokens
                    for item in reported_usage
                )
            )

        cost = 0.0

        if any(
            result.estimated_cost is None
            for result in model_results
        ):

            cost = None

        elif model_results:

            cost = sum(
                result.estimated_cost
                for result in model_results
            )

        errors = [

            f"{node_id}: {result.error}"

            for node_id, result in results.items()

            if result.error
        ]

        return WorkflowResult(
            success=success,

            execution_id=state["execution_id"],

            status=status,

            answer=(
                candidate.content
                if success
                else None
            ),

            route=plan.route,

            routing_reason=(
                plan.routing_reason
            ),

            selected_model=(
                candidate.model_id
                if candidate and candidate.model_id
                else plan.selected_model
            ),

            complexity=analysis.complexity,

            risk_level=analysis.risk_level,

            verification=verification,

            metrics=ExecutionMetrics(

                latency_ms=(
                    perf_counter()
                    - state["started_at"]
                ) * 1000,

                estimated_cost_usd=cost,

                token_usage=usage,

                retry_count=sum(
                    result.retry_count
                    for result in results.values()
                ),

                escalation_count=int(
                    escalation is not None
                    and escalation.model_id is not None
                    and escalation.status in {
                        NodeStatus.SUCCESS,
                        NodeStatus.FAILED
                    }
                )
            ),

            graph=final_graph.model_dump(
                mode="json"
            ),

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