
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


## 21. Final Implementation Architecture

The preceding sections define the original approved
architecture baseline.

This section documents the implemented architecture and
implementation-specific deviations for the final prototype.

Where implementation details differ from the original
baseline, this section describes the current system.

### 21.1 Implemented System Architecture

```mermaid
flowchart TD
    U[User Browser] --> F[React and TypeScript Frontend]
    F --> N[Nginx Reverse Proxy]
    N --> A[FastAPI Backend]

    A --> RI[Request Intelligence]
    RI --> RP[Routing Policy]

    MR[Configured Model Registry] --> RP
    PH[Historical Performance Store] --> RP

    RP --> GP[Dynamic Graph Planner]
    GP --> GV[NetworkX Graph Validation]
    GV --> GE[LangGraph Execution Engine]

    GE --> BM[Budget and Deadline Management]
    GE --> EX[Execution Nodes]

    EX --> T[Text Inference]
    EX --> R[Hybrid Retrieval]
    EX --> I[Vision Inference]
    EX --> AU[Audio Transcription]

    R --> C[ChromaDB]
    R --> K[BM25]
    R --> RF[RRF Evidence Fusion]
    RF --> T

    AU --> T

    T --> V[Answer Verification]
    I --> V

    V --> D{Verification passed?}

    D -->|Yes| FR[Final Response]
    D -->|No| E{Escalation eligible?}

    E -->|Yes| SM[Stronger Model]
    SM --> FV[Final Verification]

    FV --> FD{Accepted?}
    FD -->|Yes| FR
    FD -->|No| CF[Controlled Failure]

    E -->|No| CF

    FR --> TS[Execution Trace Store]
    CF --> TS

    GE --> PH

    TS --> DB[SQLite]
    PH --> DB

    FR --> A
    CF --> A
```

This diagram describes the logical architecture.

Actual execution graphs contain only the operations
required by the corresponding request.

### 21.2 Implemented API Endpoints

| Method | Endpoint |
|---|---|
| GET | /api/health |
| GET | /api/models |
| POST | /api/inference |
| POST | /api/inference/multimodal |
| POST | /api/documents |
| GET | /api/documents |
| GET | /api/executions |
| GET | /api/executions/{execution_id} |
| GET | /api/metrics/summary |

The implemented API replaces the provisional endpoint
names defined in Section 3.

A dedicated manual feedback endpoint is not implemented.

### 21.3 Presentation Architecture

The frontend provides:

- Premium application landing page.
- Multimodal inference studio.
- Configurable execution constraints.
- Interactive execution graph.
- Node-level inspection.
- Scrollable generated answer panel.
- Resource utilization visualization.
- Execution history.
- Performance analytics.
- Benchmark comparison.
- Model intelligence visualization.

Graph visualization uses actual recorded execution
results after workflow completion.

Continuous server-streamed node updates are not
implemented.

Dedicated manual user-rating controls are not implemented.

### 21.4 Implemented Model Availability

The model registry records configured model identifiers,
supported capabilities, estimated pricing, enabled
status, and context limitations.

Configured enabled status does not guarantee that a
provider or model is currently operational.

Provider failures are handled through the applicable
validation, bounded retry, and recovery mechanisms.

### 21.5 Implemented Execution Node Types

The execution architecture supports:

- START
- MODEL_INFERENCE
- VECTOR_RETRIEVAL
- KEYWORD_RETRIEVAL
- RETRIEVAL_FUSION
- MEDIA_VALIDATION
- AUDIO_TRANSCRIPTION
- VISION_INFERENCE
- VERIFICATION
- ESCALATION
- TERMINATION

Individual graphs contain only applicable node types.

Conditional transitions depend on execution outcomes,
verification results, and applicable resource constraints.

### 21.6 Implemented Persistence Architecture

The original relational schema in Section 16 represents
the planning baseline.

The implemented prototype consolidates structured
execution information into persistent trace records
and model performance observations.

```mermaid
flowchart TD
    A[Completed Workflow] --> T[Sanitized Execution Trace]
    A --> P[Model Performance Observations]

    T --> S[SQLite Database]
    P --> S

    D[Document Ingestion] --> M[Persistent Document Manifests]
    D --> C[Persistent ChromaDB Index]

    M --> V[Application Data Volume]
    C --> V
    S --> V
```

#### Execution Traces

The execution_traces storage preserves information
including:

- Execution identifier.
- Execution timestamp.
- Execution status.
- Selected route and model.
- Estimated inference cost.
- Execution latency.
- Available token usage.
- Retry and escalation counts.
- Sanitized execution graph and trace metadata.

Node results and graph information are consolidated
within the stored trace representation.

Complete historical user prompts, generated answers,
raw media, and document evidence are not retained in
execution trace records.

#### Model Performance Observations

The model_performance storage preserves comparable
execution observations associated with:

- Execution identifier.
- Node identifier.
- Model identifier.
- Task category.
- Complexity.
- Risk level.
- Verification-based quality.
- Execution reliability.
- Estimated cost.
- Latency.
- Verification type.
- Cost uncertainty.

These observations support history-informed model
selection.

#### Document Persistence

Uploaded documents are registered using persistent
document metadata and manifests.

ChromaDB maintains persistent vector indexes.

BM25 retrieval operates over the applicable indexed
document content.

#### Schema Management

SQLAlchemy provides relational persistence abstraction.

A complete Alembic-managed schema migration workflow
has not been established.

The current storage structure is intentionally simpler
than the original proposed eight-table relational schema.

### 21.7 Implemented Self-Optimization

The optimization policy groups historical observations
by task category, complexity, risk, and model.

The default utility score is:

```text
Utility =
    0.45 * quality
  + 0.20 * reliability
  + 0.20 * normalized_cost_efficiency
  + 0.15 * normalized_latency_efficiency
```

History-informed comparison requires at least five
comparable observations for each eligible candidate
under the default configuration.

Mandatory capability, risk, context, cost, and applicable
execution constraints remain enforced.

The current feedback mechanism uses automatically
recorded execution observations and verification
outcomes rather than manual user ratings.

The separate adaptive experiment demonstrates that
historical observations activate the optimization policy.

The recorded held-out experiment selected the same
model as the default routing policy.

An observed live model switch has not yet been
established by that experiment.

### 21.8 Implemented Deployment Architecture

```mermaid
flowchart TD
    U[Local Browser] --> F[Frontend Container]
    F --> N[Nginx]
    N --> A[Backend Container]
    A --> S[FastAPI and LangGraph]
    S --> G[External Groq API]

    S --> D[neuroroute_data Volume]
    S --> C[neuroroute_cache Volume]

    D --> DB[SQLite]
    D --> VS[ChromaDB]
    D --> DOC[Document Storage]
```

The Docker Compose deployment uses:

| Component | Configuration |
|---|---|
| Backend container | Python and FastAPI |
| Frontend container | React production build and Nginx |
| Frontend host binding | 127.0.0.1:8080 |
| Backend host binding | 127.0.0.1:8001 |
| Backend container port | 8000 |
| Frontend container port | 80 |
| Application data volume | neuroroute_data |
| Runtime cache volume | neuroroute_cache |

The application data volume consolidates relational
storage, document storage, and persistent vector indexes.

The backend currently uses a single application worker.

The frontend communicates with the backend through the
Nginx API reverse proxy.

A public demonstration deployment is established on AWS EC2.

The cloud deployment adds a host-level Nginx reverse proxy
and trusted TLS termination in front of the existing
Docker Compose services.

```mermaid
flowchart TD
    U[Browser] -->|HTTPS 443| N[Host Nginx]
    H[HTTP 80] -->|308 Redirect| U
    N --> F[Frontend Container]
    F -->|API Reverse Proxy| B[FastAPI Backend]
    B --> G[Groq API]
    B --> D[Persistent Docker Volumes]
    D --> S[SQLite]
    D --> V[ChromaDB]
    C[Certbot] --> L[Let's Encrypt Certificate]
    L --> N
```

The public endpoint is https://13.238.219.255/.

Certbot manages short-lived certificate renewal, while a
deployment hook validates and reloads Nginx. Simulated
certificate renewal and the reload hook have been verified.

The Docker services remain bound to localhost on the
EC2 host. Distributed worker infrastructure and
production-grade horizontal scaling remain future work.

### 21.9 Evaluation Architecture Alignment

The primary benchmark completed:

- 40 matched requests.
- Three inference strategies.
- 120 recorded inference workflows.
- Six task categories.

The evaluated categories are:

- Factual.
- Explanation.
- Reasoning.
- Coding.
- Summarization.
- Document QA.

Multimodal functionality and resource protection are
validated separately from the primary comparison.

The primary benchmark disables historical adaptive
routing.

A separate adaptive experiment evaluates history-informed
policy activation using isolated calibration observations.

The benchmark does not independently establish routing
accuracy, production throughput, or general-purpose
multimodal accuracy.

### 21.10 Implementation Validation

Recorded implementation evidence includes:

- 422 passing backend regression tests.
- Successful frontend production compilation.
- Zero Oxlint warnings and errors.
- Successful text and document inference.
- Successful image and audio inference workflows.
- Successful conditional model escalation.
- Docker startup and persistence validation.
- Completed comparative benchmark.
- History-informed routing policy activation.

The budget protection screenshot demonstrates rejection
of an unaffordable zero-budget request.

API-level acceptance validation and additional release
checks are tracked separately.

### 21.11 Architectural Limitations

The implemented architecture does not establish:

- Production-scale concurrent throughput.
- Distributed workflow execution.
- Multi-tenant authentication and isolation.
- Calibrated answer correctness probabilities.
- Guaranteed factual accuracy.
- Continuous server-streamed graph updates.
- Complete manual feedback infrastructure.
- Universal cost or latency superiority.
- Independent proof of continuous policy improvement.

These limitations do not change the original locked
development roadmap.

### 21.12 Supporting Documentation

- [System Requirements](requirements.md)
- [Project Scope](scope.md)
- [Technical Implementation](technical_implementation.md)
- [Benchmark Analysis](benchmark_analysis.md)
- [Scalability Roadmap](scalability.md)

The original architecture baseline remains preserved.

This implementation alignment section documents the
delivered prototype without introducing additional
product scope.
