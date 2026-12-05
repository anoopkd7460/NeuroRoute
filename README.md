
<div align="center">

# NeuroRoute

### Intelligence, orchestrated.

**Self-Optimizing AI Inference Architecture**

Every request. A different path. A smarter decision.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-6556EA?style=flat-square)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=flat-square&logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?style=flat-square&logo=typescript)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=flat-square&logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-422%20Passed-16856A?style=flat-square)

**SpectoV SNH'26 | SNH-AI-02**

[Live Demo](https://13.238.219.255/) |
[Architecture](#system-architecture) •
[Features](#key-capabilities) •
[Benchmarks](#benchmark-results) •
[Installation](#quick-start-with-docker) •
[Demonstration](#demonstration-scenarios)

</div>

---

![NeuroRoute Landing Page](demo/screenshots/01_landing_page.png)

## Live Deployment

NeuroRoute is deployed on AWS EC2 as a publicly accessible
hackathon demonstration environment.

**Live application:** https://13.238.219.255/

| Component | Deployment configuration |
|---|---|
| Cloud infrastructure | AWS EC2 |
| Instance type | t3.small |
| Operating system | Ubuntu 24.04 LTS |
| Region | ap-southeast-2 |
| Backend | FastAPI in Docker |
| Frontend | React and TypeScript in Docker |
| Reverse proxy | Nginx |
| Transport security | HTTPS (TLS 1.2 and TLS 1.3) |
| Certificate authority | Let's Encrypt |
| Certificate management | Certbot automatic renewal |
| HTTP redirection | HTTP 308 permanent redirect |
| Persistent storage | Docker named volumes |
| Database | SQLite |
| Vector storage | ChromaDB |

### Public Application Routes

| Interface | URL |
|---|---|
| Landing page | https://13.238.219.255/ |
| Language Studio | https://13.238.219.255/studio?modality=text |
| Document Studio | https://13.238.219.255/studio?modality=document |
| Vision Studio | https://13.238.219.255/studio?modality=image |
| Speech Studio | https://13.238.219.255/studio?modality=audio |
| Overview | https://13.238.219.255/overview |
| Execution History | https://13.238.219.255/executions |
| Model Intelligence | https://13.238.219.255/optimization |
| Health Endpoint | https://13.238.219.255/api/health |

### Deployment Validation

All four inference studios were verified in the deployed
environment on December 5, 2026.

The deployment preserves historical execution traces,
uploaded documents, and vector indexes across container
replacement.

The initial deployment imported historical execution
records from the locally tested environment. These records
should not be interpreted as exclusively cloud-generated
benchmark results.

### HTTPS and Certificate Management

The public deployment uses a trusted Let's Encrypt
IP-address certificate with Nginx TLS termination.

- HTTPS is enabled directly on the EC2 public IPv4 address.
- HTTP requests are redirected to HTTPS using status code 308.
- TLS 1.2 and TLS 1.3 are supported.
- Certbot manages automatic short-lived certificate renewal.
- A deployment hook validates and reloads Nginx after renewal.
- Simulated certificate renewal and the deployment hook passed.
- All four inference studios were verified over HTTPS.

No additional domain, load balancer, or paid certificate
service is required for this configuration.

The public endpoint is intended for controlled demonstration.
Production authentication, tenant isolation, and
application-level rate limiting are not yet configured.
Sensitive or confidential documents should not be uploaded.

---

## Performance at a Glance

| 35.26% | 19.10% | 100% | 422 |
| :---: | :---: | :---: | :---: |
| Lower estimated inference cost | Lower average latency | Benchmark workflow success | Passing backend tests |

Cost and latency reductions are measured against the Static STRONG baseline across 40 matched benchmark requests.

The evaluation consists of 120 actual inference workflows across three strategies and six task categories.

---

## Overview

NeuroRoute is a resource-aware, self-optimizing AI inference orchestration platform that dynamically constructs request-specific execution graphs instead of relying on a fixed model or predetermined inference pipeline.

The system analyzes incoming requests, identifies their computational requirements, selects appropriate models, executes specialized workflows, verifies generated responses, manages resource constraints, and records historical performance to improve future routing decisions.

NeuroRoute unifies text, document, image, and audio inference within a transparent and interactive execution environment.

## Problem Statement

Conventional AI inference systems frequently use a fixed model or static execution pipeline for every request.

This introduces several challenges:

- Unnecessary use of expensive models for simple tasks.
- Increased inference latency and computational expenditure.
- Reduced reliability when lightweight models handle complex tasks.
- Limited awareness of request complexity and risk.
- Insufficient verification of generated responses.
- Limited transparency into model selection and execution.
- Lack of feedback-driven optimization.
- Inadequate management of cost and latency constraints.

NeuroRoute addresses these challenges through adaptive computational orchestration.

## Proposed Solution

Instead of asking a single model to solve every problem, NeuroRoute determines an appropriate execution strategy for each incoming request.

The inference architecture combines:

1. Request intelligence.
2. Dynamic execution graph construction.
3. Capability-aware model selection.
4. Resource-aware execution planning.
5. Specialized inference and retrieval.
6. Structural and semantic verification.
7. Conditional model escalation.
8. Historical performance feedback.

The objective is to balance quality, reliability, cost, and latency while preserving execution transparency.

## Key Innovations

### Request-Specific Computational Graphs

NeuroRoute constructs a directed acyclic graph for each request.

The execution graph can contain model inference, vector retrieval, keyword retrieval, evidence fusion, media processing, verification, escalation, and termination stages.

### Resource-Aware Inference

Model eligibility and execution decisions consider:

- Maximum inference cost.
- Maximum execution latency.
- Output token constraints.
- Model capabilities.
- Context limitations.
- Request risk.
- Escalation permissions.

### Conditional Quality Control

Generated responses undergo structural or semantic verification.

When verification fails, the architecture can escalate to a stronger eligible model, subject to remaining resource constraints.

### Feedback-Driven Optimization

Historical execution observations influence future model selection after the configured minimum observation threshold is reached.

### Transparent Execution

Users can inspect actual execution graphs, routing explanations, selected models, resource consumption, verification outcomes, and historical traces.

## System Architecture

```mermaid
flowchart TD
    U[User Request] --> F[React Inference Studio]
    F --> API[FastAPI Inference Service]
    API --> RI[Request Intelligence]

    RI --> RP[Routing Policy]
    MR[Model Registry] --> RP
    PS[Historical Performance Store] --> RP

    RP --> GP[Dynamic Graph Planner]
    GP --> GV[Graph Validation]
    GV --> GE[LangGraph Execution Engine]

    GE --> BM[Cost and Latency Management]
    GE --> EX[Specialized Execution Nodes]

    EX --> FAST[FAST Inference]
    EX --> STRONG[STRONG Inference]
    EX --> RAG[Hybrid Document Retrieval]
    EX --> MEDIA[Image and Audio Processing]

    FAST --> V[Answer Verification]
    STRONG --> V
    RAG --> V
    MEDIA --> V

    V --> D{Verification passed?}

    D -->|Yes| R[Final Response]
    D -->|No| B{Escalation permitted and affordable?}

    B -->|Yes| E[Strong Model Escalation]
    E --> FV[Final Verification]
    FV --> FD{Accepted?}

    FD -->|Yes| R
    FD -->|No| ER[Controlled Failure]
    B -->|No| ER

    R --> T[Execution Trace Store]
    ER --> T
    T --> O[Observability Dashboard]

    GE --> P[Performance Observations]
    P --> PS
```

The diagram presents the overall logical architecture. Individual execution graphs contain only the stages required by the request and its constraints.

See the detailed [System Architecture](docs/architecture.md).

## Key Capabilities

| Capability | Implementation |
|---|---|
| Request intelligence | Modality, complexity, risk, and task classification |
| Dynamic graph planning | Request-specific directed acyclic graphs |
| Workflow orchestration | LangGraph |
| Graph validation | NetworkX |
| Model routing | Rule-based and history-informed selection |
| Resource management | Cost, latency, and token constraints |
| Document intelligence | ChromaDB, BM25, and RRF fusion |
| Image understanding | Specialized vision inference |
| Audio understanding | Speech transcription and language inference |
| Quality control | Structural and semantic verification |
| Reliability | Bounded retries and conditional escalation |
| Self-optimization | Historical performance scoring |
| Observability | Persistent traces and execution metrics |
| Frontend | Interactive canvas-first inference studio |
| Reproducibility | Docker Compose and persistent volumes |

## Dynamic Execution Workflows

### FAST Inference

Suitable for eligible simple, low-risk requests.

```mermaid
flowchart LR
    A[Start] --> B[FAST Model]
    B --> C[Verification]
    C -->|Passed| D[Final Response]
    C -->|Failed and eligible| E[STRONG Escalation]
    E --> F[Final Verification]
    F --> D
```

![FAST Execution](demo/screenshots/04_fast_execution.png)

### STRONG Inference

Used for requests requiring stronger reasoning or risk-sensitive handling according to the routing policy.

![STRONG Execution](demo/screenshots/05_strong_execution.png)

### Hybrid Retrieval-Augmented Generation

Document inference combines semantic and lexical retrieval.

```mermaid
flowchart TD
    A[Document Request] --> B[Vector Retrieval]
    A --> C[BM25 Keyword Retrieval]

    B --> D[Reciprocal Rank Fusion]
    C --> D

    D --> E[Evidence-Aware Model Inference]
    E --> F[Answer and Source Verification]

    F -->|Accepted| G[Grounded Response]
    F -->|Failed and eligible| H[Model Escalation]
    H --> I[Final Verification]
    I --> G
```

The retrieval architecture uses:

- PDF and TXT document ingestion.
- Text chunking and indexing.
- ChromaDB semantic retrieval.
- BM25 keyword retrieval.
- Reciprocal Rank Fusion.
- Evidence-aware answer generation.
- Source citations and verification.

![Hybrid RAG Execution](demo/screenshots/06_hybrid_rag.png)

## Self-Optimization Mechanism

NeuroRoute records historical model execution observations associated with task category, request complexity, risk level, and selected model.

The default optimization policy balances four objectives.

| Objective | Weight |
|---|---:|
| Answer quality | 45% |
| Reliability | 20% |
| Cost efficiency | 20% |
| Latency efficiency | 15% |

The weighted optimization score is:

```math
S = 0.45Q + 0.20R + 0.20C + 0.15L
```

Where:

- Q represents historical verification-based quality.
- R represents historical execution reliability.
- C represents normalized cost efficiency.
- L represents normalized latency efficiency.

The default policy requires at least five observations per eligible model and task group before history-informed comparison.

When insufficient observations exist, the system falls back to rule-based routing.

Model capability, risk, context, and resource constraints remain mandatory regardless of optimization score.

![Model Intelligence](demo/screenshots/13_model_intelligence.png)

### Adaptive Routing Experiment

A separate controlled experiment collected genuine execution observations from both configured text models.

| Metric | FAST | STRONG |
|---|---:|---:|
| Observations | 5 | 5 |
| Mean internal verification score | 0.90 | 0.90 |
| Reliability | 100% | 100% |
| Mean estimated cost | $0.000041014 | $0.000097932 |
| Mean model-stage latency | 505.88 ms | 619.30 ms |

The history-informed policy selected FAST with an optimization score of 0.9550 on a held-out request.

The selected model remained unchanged relative to the rule-based decision. This experiment demonstrates history-informed policy execution, not a proven improvement caused by model switching.

Calibration model selection was forced to collect observations, and the experiment used isolated performance history.

Full evidence: [Adaptive Benchmark Report](evaluation/results/adaptive_benchmark_report.json).

## Multimodal Inference

| Modality | Supported input | Execution strategy |
|---|---|---|
| Text | Natural-language prompts | FAST or STRONG routing |
| Document | PDF, TXT | Hybrid RAG |
| Image | PNG, JPEG | Specialized vision inference |
| Audio | WAV | Transcription followed by language inference |

The same execution environment exposes routing decisions, verification, estimated costs, latency, and execution traces across supported modalities.

### Provider-Aware Vision Constraints

The Vision Studio uses a default output limit of 512 tokens
and a maximum per-request limit of 1,000 tokens for the
current provider configuration.

The frontend, REST API, and multimodal provider enforce
this restriction to prevent requests that exceed the
observed provider output-token limit.

The restriction is specific to vision inference. Language,
document, and audio execution constraints remain unchanged.

Provider quota exhaustion may still occur when cumulative
request usage exceeds external rate limits.

## Configured Models

| Model | Role |
|---|---|
| `openai/gpt-oss-20b` | FAST text inference |
| `openai/gpt-oss-120b` | STRONG reasoning, escalation, and semantic evaluation |
| `qwen/qwen3.8-27b` | Image understanding |
| `whisper-large-v3-turbo` | Audio transcription |

Models are accessed through the configured provider and may be changed through environment configuration when compatible alternatives are available.

Model availability and provider pricing are external dependencies.

## User Interface

NeuroRoute uses a premium light-theme visual identity called **Intelligence in Motion**.

The interface is designed around computational transparency rather than a conventional chatbot layout.

### Inference Studio

![Inference Studio](demo/screenshots/03_inference_studio.png)

Features:

- Interactive execution canvas.
- Multimodal request composer.
- File upload and drag-and-drop support.
- Configurable execution constraints.
- Node-level inspection.
- Client-side processing duration.
- Scrollable generated answer panel.
- Copy Answer functionality.

Execution graphs display actual recorded node results after workflow completion.

### Generated Answers and Verification

![Generated Answer](demo/screenshots/07_generated_answer.png)

### Resource Utilization

![Resource Utilization](demo/screenshots/08_resource_utilization.png)

### Performance Analytics

![Analytics](demo/screenshots/09_analytics.png)

### Interactive Benchmark Comparison

![Benchmark Comparison](demo/screenshots/10_benchmark_comparison.png)

### Execution History

![Execution History](demo/screenshots/11_execution_history.png)

Historical execution records can be searched and filtered, and their execution graphs inspected.

### Historical Trace Inspection

![Execution Trace](demo/screenshots/12_execution_trace.png)

The trace store preserves execution metadata and sanitized graph information rather than complete historical prompts and generated answers.

## Benchmark Methodology

NeuroRoute was evaluated against two static inference strategies using a controlled dataset.

### Evaluation Configuration

| Parameter | Value |
|---|---|
| Requests | 40 |
| Strategies | 3 |
| Total inference workflows | 120 |
| Task categories | 6 |
| Maximum cost per request | $0.01 |
| Maximum latency | 60 seconds |
| Maximum output tokens | 4096 |
| Adaptive history | Disabled in primary benchmark |
| External evaluator | GPT-OSS 120B |

### Task Distribution

| Task category | Requests |
|---|---:|
| Coding | 8 |
| Reasoning | 8 |
| Factual | 8 |
| Explanation | 8 |
| Document QA | 4 |
| Summarization | 4 |
| **Total** | **40** |

### Compared Strategies

**Static FAST**

All requests are processed using the configured lightweight text model.

**Static STRONG**

All requests are processed using the configured stronger text model.

**NeuroRoute**

Requests are processed using dynamically planned execution graphs, model routing, retrieval, verification, and conditional escalation.

The static document baselines receive the complete source document. NeuroRoute uses indexed hybrid retrieval.

Document indexing time is excluded from inference latency comparisons.

### External Quality Evaluation

Generated responses are assessed using a reference-based LLM evaluator with the following quality dimensions:

- Correctness: 50%.
- Completeness: 30%.
- Relevance: 20%.

Quality evaluation coverage is reported separately.

These scores are automated quality estimates, not independently certified accuracy.

## Benchmark Results

### Overall Performance

| Metric | Static FAST | Static STRONG | NeuroRoute |
|---|---:|---:|---:|
| Requests | 40 | 40 | 40 |
| Successful workflows | 39 | 40 | 40 |
| Workflow success rate | 97.50% | 100.00% | 100.00% |
| Mean evaluated quality | 96.90% | 98.68% | 99.93% |
| Quality evaluation coverage | 100.00% | 100.00% | 97.50% |
| Average latency | 1,078.91 ms | 1,665.88 ms | 1,347.73 ms |
| P95 latency | 1,815.44 ms | 5,026.64 ms | 3,683.56 ms |
| Mean known estimated cost | $0.000157509 | $0.000437060 | $0.000282959 |
| Provider attempts | 40 | 40 | 48 |
| Escalations | 0 | 0 | 1 |
| Unknown inference cost records | 1 | 0 | 0 |

### Matched Comparative Results

| Metric | Against Static FAST | Against Static STRONG |
|---|---:|---:|
| Cost reduction | -65.01% | +35.26% |
| Average latency reduction | -24.92% | +19.10% |
| Evaluated quality difference | +3.01 pp | +1.22 pp |
| Workflow success difference | +2.50 pp | 0.00 pp |
| Matched cost requests | 39 | 40 |
| Matched quality requests | 39 | 39 |

Negative reductions represent higher resource consumption.

NeuroRoute is not universally the cheapest or fastest inference strategy. Its value lies in balancing quality, reliability, cost, and latency across diverse tasks.

### Category-Wise Performance

| Category | NeuroRoute average latency | NeuroRoute average known cost | Successful workflows |
|---|---:|---:|---:|
| Coding | 1,070.80 ms | $0.00016446 | 8/8 |
| Document QA | 2,191.62 ms | $0.00057186 | 4/4 |
| Explanation | 1,363.04 ms | $0.00027842 | 8/8 |
| Factual | 634.75 ms | $0.00004476 | 8/8 |
| Reasoning | 2,306.00 ms | $0.00060699 | 8/8 |
| Summarization | 536.52 ms | $0.00006848 | 4/4 |

NeuroRoute demonstrates lower average cost and latency than Static STRONG in five of six evaluated categories.

Document QA is an exception, where the retrieval and verification workflow introduces additional overhead relative to providing the complete source document directly.

### Routing Distribution

| Route | Final selected model | Requests |
|---|---|---:|
| FAST | GPT-OSS 20B | 34 |
| STRONG | GPT-OSS 120B | 2 |
| HYBRID_RAG | GPT-OSS 20B | 3 |
| HYBRID_RAG | GPT-OSS 120B | 1 |

### Illustrative Business Impact

Using the recorded average estimated inference costs, a hypothetical workload of one million comparable requests would produce:

| Strategy | Projected inference expenditure |
|---|---:|
| Static STRONG | $437.06 |
| NeuroRoute | $282.96 |
| Projected savings | $154.10 |

This is an illustrative extrapolation, not a measured production workload. It assumes unchanged workload distribution, token usage, and pricing, and excludes hosting and other infrastructure expenses.

### Reproducible Evaluation Artifacts

- [Benchmark Dataset](evaluation/datasets/benchmark_requests.json)
- [Full Benchmark Report](evaluation/results/full_benchmark_report.json)
- [Raw Workflow Records](evaluation/results/full_benchmark.jsonl)
- [Raw Results CSV](evaluation/results/full_benchmark_raw.csv)
- [Strategy Summary](evaluation/results/full_benchmark_summary.csv)
- [Matched Comparisons](evaluation/results/full_benchmark_comparison.csv)
- [Category-Wise Results](evaluation/results/full_benchmark_categories.csv)
- [Routing Distribution](evaluation/results/full_benchmark_routing.csv)
- [Benchmark Metadata](evaluation/results/full_benchmark_metadata.json)
- [Adaptive Benchmark Report](evaluation/results/adaptive_benchmark_report.json)

### Evaluation Limitations

- The primary benchmark contains 40 requests.
- Quality scores use an LLM evaluator, not independent human assessment.
- The STRONG model also serves as the external evaluator.
- NeuroRoute has one unavailable external quality evaluation.
- Static FAST has one unknown inference cost record.
- Unknown costs are not assumed to be zero.
- External evaluation expenses are excluded from inference cost comparisons.
- Document indexing latency is excluded.
- Coding answers were evaluated as responses rather than executed as independent correctness tests.
- Adaptive history is disabled during the primary comparison.
- The separate adaptive experiment contains one held-out routing test.
- The primary benchmark does not establish image or audio accuracy.
- Results depend on provider availability, pricing, and workload characteristics.

## Technology Stack

### Backend and Orchestration

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend implementation |
| FastAPI | REST API |
| Pydantic | Request and response validation |
| LangGraph | Conditional workflow execution |
| NetworkX | Directed graph validation |
| Groq API | Model inference |
| SQLAlchemy | Persistent storage abstraction |
| SQLite | Execution traces and performance records |
| ChromaDB | Semantic retrieval |
| BM25 | Lexical retrieval |
| Reciprocal Rank Fusion | Hybrid retrieval fusion |
| PyPDF | PDF document processing |

### Frontend

| Technology | Purpose |
|---|---|
| React | Application interface |
| TypeScript | Typed frontend implementation |
| Vite | Build and development tooling |
| Tailwind CSS | Interface styling |
| React Flow | Interactive execution graph |
| Recharts | Analytics visualization |
| Axios | API integration |
| React Markdown | Response rendering |
| Lucide React | Interface icons |
| Fontsource | Locally bundled typography |

### Reliability and Reproducibility

- Pytest
- Oxlint
- Docker
- Docker Compose
- Nginx
- Git

## Repository Structure

```text
NeuroRoute/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── intelligence/
│   │   ├── models/
│   │   ├── planner/
│   │   ├── workflow/
│   │   ├── retrieval/
│   │   ├── verification/
│   │   ├── optimization/
│   │   ├── observability/
│   │   └── storage/
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements.lock.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── styles/
│   │   └── types/
│   ├── package.json
│   ├── package-lock.json
│   ├── nginx.conf
│   └── Dockerfile
├── data/
│   └── samples/
├── evaluation/
│   ├── datasets/
│   ├── baselines/
│   └── results/
├── demo/
│   └── screenshots/
├── docs/
├── scripts/
├── docker-compose.yml
└── README.md
```

## Quick Start with Docker

Docker Compose is the recommended method for reproducing the application.

### Prerequisites

- Git
- Docker with Docker Compose
- A valid Groq API key
- Internet access for model inference and initial dependency setup

### 1. Clone the repository

```bash
git clone https://github.com/anoopkd7460/NeuroRoute.git
cd NeuroRoute
```

### 2. Configure environment variables

Create a `.env` file in the repository root.

Use the following minimal model configuration:

```dotenv
GROQ_API_KEY=your_api_key_here
GROQ_BASE_URL=https://api.groq.com/openai/v1

FAST_MODEL_ID=openai/gpt-oss-20b
STRONG_MODEL_ID=openai/gpt-oss-120b
VISION_MODEL_ID=qwen/qwen3.8-27b
AUDIO_MODEL_ID=whisper-large-v3-turbo
```

Additional runtime configuration is supplied through application defaults and Docker Compose.

Never commit API keys or private environment files.

### 3. Build and run

```bash
docker compose up -d --build
```

### 4. Check service status

```bash
docker compose ps
```

### 5. Open the application

| Service | Local URL |
|---|---|
| Website | http://127.0.0.1:8080 |
| Inference Studio | http://127.0.0.1:8080/studio |
| Analytics | http://127.0.0.1:8080/overview |
| Execution History | http://127.0.0.1:8080/executions |
| Model Intelligence | http://127.0.0.1:8080/optimization |
| Backend | http://127.0.0.1:8001 |
| API Documentation | http://127.0.0.1:8001/docs |
| Health Endpoint | http://127.0.0.1:8080/api/health |

### Persistent Storage

Docker named volumes preserve execution traces, performance history, uploaded documents, vector indexes, and supported runtime cache data.

Stop the application using:

```bash
docker compose down
```

Avoid `docker compose down -v` unless permanent deletion of persistent data is intentional.

## Local Development Setup

### Backend

From the repository root, using Windows PowerShell:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r backend/requirements.lock.txt

cd backend

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Ensure the root `.env` file contains valid provider configuration.

### Frontend

Open another terminal:

```powershell
cd frontend

npm ci

$env:VITE_API_BASE_URL = "http://127.0.0.1:8000/api"

npm run dev
```

Open:

http://127.0.0.1:5173

When developing against the Docker backend, use:

```powershell
$env:VITE_API_BASE_URL = "http://127.0.0.1:8001/api"

npm run dev
```

The containerized production frontend uses the Nginx `/api` reverse proxy instead.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Application health |
| GET | `/api/models` | Configured model registry |
| POST | `/api/inference` | Text and document inference |
| POST | `/api/inference/multimodal` | Image and audio inference |
| POST | `/api/documents` | Document ingestion |
| GET | `/api/documents` | Indexed document inventory |
| GET | `/api/executions` | Execution history |
| GET | `/api/executions/{execution_id}` | Historical execution trace |
| GET | `/api/metrics/summary` | Aggregate execution metrics |

Interactive API documentation is available at `/docs` on the backend service.

### Example Inference Request

```json
{
  "prompt": "Explain machine learning in three sentences.",
  "modality": "TEXT",
  "document_ids": [],
  "constraints": {
    "max_cost_usd": 0.01,
    "max_latency_seconds": 60,
    "max_output_tokens": 4096,
    "allow_escalation": true
  }
}
```

The response includes execution status, generated answer, selected model, routing explanation, verification, graph information, resource metrics, sources, and execution diagnostics when available.

## Demonstration Scenarios

### Scenario 1 — FAST Inference

```text
What is artificial intelligence?
```

Observe model selection, execution latency, estimated cost, and structural verification.

### Scenario 2 — Complex Reasoning

```text
Design a scalable distributed system architecture with
fault tolerance, load balancing, caching, and database
replication. Explain the major architectural trade-offs.
```

Observe complexity classification, model selection, and enhanced verification when applicable.

### Scenario 3 — Document Intelligence

Upload:

```text
data/samples/neuroroute_sample_report.txt
```

Ask:

```text
Calculate the percentage increase in revenue from Q3
to Q4 using the uploaded report. Cite the source.
```

Observe vector retrieval, BM25 retrieval, evidence fusion, source citations, and verification.

The expected result for the synthetic report is 20% revenue growth.

### Scenario 4 — Image Understanding

Upload a supported PNG or JPEG image.

```text
Describe the visible objects, their colors, and
their relative positions.
```

Inspect the answer against the original image.

### Scenario 5 — Audio Understanding

Upload:

```text
data/samples/neuroroute_sample_audio.wav
```

Ask:

```text
What revenue figure is mentioned in the audio?
Provide the exact amount and currency.
```

Observe transcription, language inference, and verification.

### Scenario 6 — Resource Protection

Set the maximum cost to zero and submit a text request.

Expected behavior: reject requests for which no affordable execution route exists.

This scenario demonstrates the intended budget protection mechanism. Final live zero-budget acceptance evidence should be verified before claiming a successful demonstration.

### Scenario 7 — Historical Execution Inspection

Open the History page and inspect a completed execution.

Review:

- Selected model.
- Routing explanation.
- Graph dependencies.
- Conditional execution.
- Verification outcome.
- Latency and estimated cost.
- Retry and escalation information.

Actual routes depend on the request analysis, available models, execution constraints, and eligible historical performance data.

## Reliability and Security

NeuroRoute includes:

- Typed request and response validation.
- File type and size validation.
- Bounded request body handling.
- Graph validation.
- Model capability checks.
- Cost reservation and reconciliation.
- Conservative handling of uncertain provider usage.
- Bounded retry and escalation policies.
- Deadline-aware execution.
- Document evidence treated as untrusted input.
- Sanitized historical execution traces.
- Secure Markdown rendering restrictions.
- Environment-based secret configuration.
- Restricted development CORS configuration.
- Localhost-bound Docker services.

Document prompt injection safeguards have automated test coverage, but they do not guarantee resistance to all possible attacks.

## Testing

The recorded backend regression suite completed with:

```text
422 passed
```

### Run Backend Tests

```powershell
cd backend

python -m pytest -q
```

### Validate Frontend

```powershell
cd frontend

npm run build

npm run lint
```

The recorded frontend validation completed successfully with zero Oxlint warnings and zero errors.

The production build currently reports non-blocking bundle-size and dependency directive warnings.

## Scalability and Feasibility

The current implementation is a reproducible, single-instance prototype using modular services and persistent local storage.

Its architecture separates request intelligence, planning, execution, model adapters, retrieval, verification, optimization, and observability.

These boundaries provide a foundation for future scaling without requiring a complete redesign of the inference architecture.

### Proposed Production Scaling Path

```mermaid
flowchart TD
    C[Clients] --> G[API Gateway and Rate Limiting]
    G --> Q[Request Queue and Admission Control]

    Q --> W1[Inference Worker 1]
    Q --> W2[Inference Worker 2]
    Q --> WN[Inference Worker N]

    W1 --> DB[Shared PostgreSQL Storage]
    W2 --> DB
    WN --> DB

    W1 --> VS[Centralized Vector Store]
    W2 --> VS
    WN --> VS

    W1 --> MP[Model Providers]
    W2 --> MP
    WN --> MP

    W1 --> O[Distributed Observability]
    W2 --> O
    WN --> O
```

This architecture is proposed future work, not the currently deployed implementation.

Potential production enhancements include:

- Authentication and multi-user isolation.
- Admission control and rate limiting.
- Centralized PostgreSQL storage.
- Shared vector database infrastructure.
- Distributed inference workers.
- Provider quota management.
- Distributed tracing and monitoring.
- Load testing and autoscaling.
- Centralized secret management.

Production throughput and horizontal scaling capacity have not yet been established.

## Known Limitations

- The application currently targets local development and controlled cloud demonstration environments.
- Historical optimization uses a weighted scoring policy rather than model-weight training.
- Cold-start routing relies on predefined rules.
- History-informed routing requires sufficient comparable observations.
- Structural verification does not establish factual correctness.
- Semantic verification remains dependent on an LLM evaluator.
- Image descriptions may contain incorrect visual details.
- Provider latency and availability are external dependencies.
- Cost calculations are estimates, not provider invoices.
- The primary benchmark is limited to a small controlled dataset.
- Graph execution results become available after workflow completion.
- SQLite and local ChromaDB are intended for the current prototype scale.
- The public AWS demonstration deployment supports HTTPS, but production authentication, application-level rate limiting, and multi-tenant isolation are not established.

## Documentation

- [Requirements](docs/requirements.md)
- [Project Scope](docs/scope.md)
- [System Architecture](docs/architecture.md)
- [Technical Implementation](docs/technical_implementation.md)
- [Experimental Benchmark Analysis](docs/benchmark_analysis.md)
- [Scalability and Production Feasibility](docs/scalability.md)
- [Full Benchmark Report](evaluation/results/full_benchmark_report.json)
- [Adaptive Routing Evaluation](evaluation/results/adaptive_benchmark_report.json)

## Hackathon Information

| Parameter | Details |
|---|---|
| Project | NeuroRoute |
| Tagline | Intelligence in Motion |
| Event | SpectoV SNH'26 |
| Problem Statement | SNH-AI-02 |
| Domain | Adaptive AI Inference Architecture |
| Version | 1.0.0 |
| Status | Implemented prototype — final submission validation |

## Author

**Anoop Dwivedi**

MCA — Data Science & Informatics
National Institute of Technology, Patna

- [GitHub](https://github.com/anoopkd7460)
- [LinkedIn](https://www.linkedin.com/in/anoop-dwivedi/)

---

<div align="center">

### NeuroRoute

**Every request. A different path. A smarter decision.**

Built for SpectoV SNH'26.

</div>
