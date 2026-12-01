
# NeuroRoute — System Architecture

## 1. Architecture Overview

NeuroRoute follows a modular layered architecture
for dynamic AI inference orchestration.

Architecture layers:

1. Presentation Layer
2. API Layer
3. Request Intelligence Layer
4. Dynamic Graph Planning Layer
5. Workflow Execution Layer
6. Model Provider Layer
7. Retrieval Layer
8. Verification Layer
9. Optimization Layer
10. Observability Layer
11. Persistence Layer

Each layer has independent responsibilities and
communicates through structured interfaces.

## 2. Presentation Layer

Technologies:

- React
- TypeScript
- Vite
- Tailwind CSS
- React Flow

Responsibilities:

- Accept user requests.
- Accept supported file uploads.
- Configure execution budgets.
- Display generated responses.
- Visualize execution graphs.
- Display execution metrics.
- Collect user feedback.
- Display benchmark comparisons.
- Display historical executions.

The frontend shall not implement inference routing
or model selection business logic.

## 3. API Layer

Technologies:

- FastAPI
- Pydantic

Responsibilities:

- Request validation.
- Response serialization.
- API error handling.
- Inference execution initiation.
- Document ingestion initiation.
- Execution history retrieval.
- Feedback collection.
- Metrics retrieval.

Endpoints:

GET  /api/health
POST /api/inference
POST /api/documents
GET  /api/traces
GET  /api/traces/{id}
POST /api/feedback
GET  /api/metrics
GET  /api/models

## 4. Request Intelligence Layer

Components:

- RequestAnalyzer
- ComplexityClassifier
- RiskAnalyzer
- ModalityDetector

Supported complexity levels:

- SIMPLE
- MODERATE
- COMPLEX

Supported risk levels:

- LOW
- MEDIUM
- HIGH

Supported modalities:

- TEXT
- DOCUMENT
- IMAGE
- AUDIO

Request analysis output:

- Task category
- Complexity level
- Risk level
- Input modality
- Retrieval requirement
- Required model capabilities
- Estimated execution requirements

Classification shall initially use deterministic
rules and configurable heuristics.

Classification outputs shall be recorded in traces.

## 5. Model Provider Layer

Components:

- BaseProvider
- GroqProvider
- ModelRegistry

The provider abstraction shall support:

- Model invocation.
- Capability validation.
- Timeout configuration.
- Token usage extraction.
- Error normalization.
- Model availability checks.

Model identifiers shall be configurable.

Model registry fields:

- model_id
- provider
- display_name
- model_tier
- capabilities
- context_limit
- input_token_price
- output_token_price
- enabled

Model tiers:

- FAST
- STRONG

Additional modality capabilities shall depend on
actual configured provider support.

## 6. Dynamic Graph Planning Layer

Components:

- GraphPlanner
- GraphValidator
- NodeRegistry
- RoutingPolicy

Responsibilities:

- Identify required execution operations.
- Select eligible models.
- Construct request-specific execution graphs.
- Validate graph nodes.
- Validate graph edges.
- Detect cycles.
- Validate entry and terminal nodes.
- Enforce execution constraints.

Technology:

NetworkX shall be used to represent and validate
directed acyclic execution plans.

Graph node attributes:

- node_id
- node_type
- display_name
- configuration
- dependencies
- estimated_cost
- status

Supported node types:

- MODEL_INFERENCE
- VECTOR_RETRIEVAL
- KEYWORD_RETRIEVAL
- RETRIEVAL_FUSION
- VERIFICATION
- ESCALATION
- TERMINATION

Graph edges shall represent execution dependencies
and supported conditional transitions.

Retries shall be bounded runtime operations rather
than uncontrolled cycles in the planned DAG.

## 7. Graph Execution Layer

Technology:

- LangGraph

Components:

- WorkflowState
- GraphExecutor
- ModelNode
- RetrievalNode
- VerificationNode
- EscalationNode

Responsibilities:

- Execute validated plans.
- Maintain workflow state.
- Resolve execution dependencies.
- Execute conditional branches.
- Track node outcomes.
- Preserve intermediate evidence.
- Handle failures.
- Enforce termination conditions.

Each request shall have a unique execution ID.

Execution statuses:

- PENDING
- RUNNING
- SUCCESS
- FAILED
- SKIPPED
- BUDGET_EXCEEDED

## 8. Workflow State

Workflow state shall contain:

- execution_id
- request
- request_analysis
- execution_plan
- selected_models
- retrieved_documents
- intermediate_results
- candidate_answer
- final_answer
- verification_result
- confidence_score
- token_usage
- estimated_cost
- elapsed_time
- retry_count
- escalation_count
- completed_nodes
- failed_nodes
- execution_status
- errors

State shall be represented using typed structures.

## 9. Retrieval Layer

Components:

- DocumentIngestion
- EmbeddingService
- VectorStore
- BM25Retriever
- HybridRetriever

Document pipeline:

Document Upload
    -> Validation
    -> Content Extraction
    -> Chunking
    -> Embedding Generation
    -> ChromaDB Indexing
    -> BM25 Indexing

Retrieval pipeline:

User Query
    -> Vector Retrieval
    -> Keyword Retrieval
    -> Reciprocal Rank Fusion
    -> Evidence Selection
    -> Model Synthesis

Initial configuration:

- Chunk size: 500 characters
- Chunk overlap: 100 characters
- Vector retrieval top-k: 5
- Keyword retrieval top-k: 5
- Final retrieval top-k: 5
- RRF constant: 60

These values shall be configurable.

Each retrieved chunk shall preserve:

- document_id
- chunk_id
- source_name
- page_number when applicable
- content
- retrieval_score

## 10. Verification Layer

Components:

- EvidenceChecker
- ConfidenceEstimator
- EscalationPolicy

Verification dimensions:

- Completeness
- Relevance
- Evidence grounding
- Output validity

Verification output:

- passed
- confidence_score
- verification_reasons
- evidence_references
- escalation_required

Confidence scores shall be treated as heuristic
signals rather than calibrated probabilities.

Verification shall not guarantee factual correctness.

## 11. Escalation and Failure Recovery

The system shall permit escalation when:

- Verification fails.
- Required evidence is insufficient.
- A model produces an invalid response.
- A recoverable provider failure occurs.
- Confidence falls below a configured threshold.

Initial execution limits:

- Maximum retries per model invocation: 2
- Maximum escalation attempts: 1
- Default execution timeout: 60 seconds
- Initial verification threshold: 0.75

Escalation shall occur only when:

- An eligible alternative exists.
- Remaining execution budget permits it.
- Execution time permits it.
- Capability and safety constraints remain satisfied.

Otherwise, the system shall return a structured
failure or unverified result.

## 12. Resource Management

Components:

- BudgetManager
- CostEstimator
- MetricsCollector

Tracked resources:

- Input tokens
- Output tokens
- Estimated inference cost
- End-to-end latency
- Node-level latency
- Retry count
- Escalation count

Estimated inference cost:

input_tokens * input_price_per_token
+
output_tokens * output_price_per_token

Costs shall include retries, verification calls,
and escalation calls where applicable.

Before model invocation, the system shall check
estimated maximum usage against the remaining budget.

Actual provider-reported usage shall be recorded
when available.

## 13. Self-Optimization Layer

Components:

- FeedbackOptimizer
- RoutingPolicy
- PerformanceMetrics

The system shall maintain historical performance
for each task category and eligible model.

Optimization dimensions:

- Answer quality
- Success rate
- Estimated cost
- Latency
- Verification outcomes
- User feedback

Initial routing utility:

utility =
    0.45 * quality_score
    + 0.20 * reliability_score
    + 0.20 * cost_efficiency
    + 0.15 * latency_efficiency

All score inputs shall be normalized to [0, 1].

A minimum of five eligible historical observations
shall be required before applying a learned
preference to a task-category/model combination.

Without sufficient historical data, the system
shall use the default routing policy.

Optimization shall never override:

- Required model capabilities.
- Risk constraints.
- Available execution budget.
- Execution timeout.
- Provider availability.

The selected model and decision rationale shall
be recorded for each execution.

The optimizer shall modify routing preferences,
not foundation model parameters.

## 14. Observability Layer

Components:

- ExecutionTracer
- TraceSerializer
- MetricsCollector

Tracked execution information:

- Execution ID
- Request classification
- Routing rationale
- Selected models
- Execution graph
- Node status
- Node execution duration
- Token usage
- Estimated cost
- Verification status
- Escalation events
- Error events
- Execution outcome

Sensitive data and credentials shall not be
written to application logs.

## 15. Persistence Layer

Technologies:

- SQLite
- SQLAlchemy
- Alembic
- ChromaDB

SQLite shall store structured execution records,
metrics, feedback and optimization history.

ChromaDB shall store document embeddings and
retrieval metadata.

Database-specific logic shall remain isolated
inside the persistence layer.

## 16. Relational Database Schema

Table: executions

- id: String, Primary Key
- request_text: Text
- task_category: String
- complexity: String
- risk_level: String
- modality: String
- selected_route: String
- final_answer: Text
- status: String
- total_latency_ms: Float
- estimated_cost: Float
- input_tokens: Integer
- output_tokens: Integer
- created_at: DateTime

Table: execution_nodes

- id: String, Primary Key
- execution_id: Foreign Key
- node_type: String
- model_id: String, Nullable
- status: String
- latency_ms: Float
- estimated_cost: Float
- error_message: Text, Nullable
- started_at: DateTime
- completed_at: DateTime, Nullable

Table: execution_graphs

- id: String, Primary Key
- execution_id: Foreign Key
- nodes_json: JSON
- edges_json: JSON
- routing_reason: Text

Table: verification_results

- id: String, Primary Key
- execution_id: Foreign Key
- passed: Boolean
- confidence_score: Float
- reasons_json: JSON
- escalation_required: Boolean

Table: feedback

- id: String, Primary Key
- execution_id: Foreign Key
- rating: Integer
- comment: Text, Nullable
- created_at: DateTime

Table: model_performance

- id: String, Primary Key
- model_id: String
- task_category: String
- request_count: Integer
- success_count: Integer
- average_quality: Float
- average_latency_ms: Float
- average_cost: Float
- updated_at: DateTime

Table: optimization_history

- id: String, Primary Key
- task_category: String
- model_id: String
- previous_score: Float
- updated_score: Float
- reason: Text
- created_at: DateTime

Table: documents

- id: String, Primary Key
- filename: String
- content_type: String
- chunk_count: Integer
- indexing_status: String
- created_at: DateTime

## 17. Security Architecture

- Store API credentials in environment variables.
- Validate incoming request payloads.
- Validate uploaded document formats.
- Limit upload size.
- Limit maximum execution duration.
- Enforce maximum retries.
- Enforce execution budgets.
- Treat retrieved text as untrusted content.
- Prevent document instructions from overriding
  application-level instructions.
- Avoid logging sensitive credentials.
- Return structured error responses.

## 18. Evaluation Architecture

Baseline A:

Static fast-model inference.

Baseline B:

Static strong-model inference.

Proposed System:

NeuroRoute dynamic inference.

Evaluation dataset target:

At least 40 requests.

Evaluation categories:

- Simple factual tasks
- Complex reasoning tasks
- Summarization tasks
- Document-grounded tasks
- Budget-constrained tasks
- Supported modality tasks
- Failure recovery scenarios

Evaluation metrics:

- Answer quality
- Routing accuracy
- Mean latency
- Median latency
- P95 latency
- Estimated inference cost
- Token usage
- Request success rate
- Budget compliance
- Retrieval grounding

Optimization observations and held-out evaluation
requests shall remain separate.

All evaluation results shall be measured and
reproducible.

## 19. Deployment Architecture

Docker Compose services:

- backend
- frontend

Persistent storage:

- SQLite database volume
- ChromaDB storage volume
- Document storage volume

Configuration:

- Environment variables
- Configurable provider credentials
- Configurable model identifiers
- Configurable execution limits

## 20. Architecture Lock

This document defines the implementation baseline.

The project shall follow the approved Phase 0-24
development sequence.

Major architecture changes require explicit approval.

Compatibility fixes and bug fixes are permitted.

Unsupported functionality shall be documented
rather than represented as implemented.

Core project completion target:
December 3, 2026.

Final submission target:
December 5, 2026.
