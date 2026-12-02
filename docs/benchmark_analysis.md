
# NeuroRoute — Experimental Evaluation and Benchmark Analysis

## 1. Evaluation Objective

The benchmark evaluates whether dynamic inference orchestration can provide a useful balance between response quality, execution reliability, estimated cost, and latency compared with fixed-model inference.

The experiment compares three strategies:

- Static FAST.
- Static STRONG.
- NeuroRoute dynamic inference.

The evaluation does not assume that NeuroRoute must outperform every baseline on every individual metric.

## 2. Experimental Configuration

| Parameter | Configuration |
|---|---|
| Dataset size | 40 requests |
| Compared strategies | 3 |
| Matched workflows | 120 |
| Maximum request cost | $0.01 |
| Maximum latency | 60 seconds |
| Maximum output tokens | 4096 |
| Escalation permission | Enabled |
| FAST model | openai/gpt-oss-20b |
| STRONG model | openai/gpt-oss-120b |
| External evaluator | openai/gpt-oss-120b |
| Adaptive history | Disabled in primary benchmark |

The benchmark uses genuine provider inference calls rather than simulated latency, cost, or quality values.

## 3. Dataset Composition

| Category | Requests | Proportion |
|---|---:|---:|
| Factual | 8 | 20% |
| Explanation | 8 | 20% |
| Reasoning | 8 | 20% |
| Coding | 8 | 20% |
| Summarization | 4 | 10% |
| Document QA | 4 | 10% |
| Total | 40 | 100% |

The dataset is controlled and synthetic.

It is intended to compare execution strategies under a consistent workload rather than establish general-purpose production performance.

## 4. Comparison Methodology

Each request is evaluated using all three inference strategies.

The same request-level resource constraints are applied.

Static FAST uses the configured lightweight model.

Static STRONG uses the configured stronger model.

NeuroRoute uses request analysis, graph planning, model routing, retrieval, verification, and conditional escalation.

For document questions, static baselines receive the complete source document.

NeuroRoute retrieves relevant indexed evidence.

Document indexing time is excluded from inference latency.

Historical adaptive routing is disabled in the primary benchmark to isolate the behavior of the non-history-informed orchestration configuration.

The separate adaptive benchmark evaluates historical policy activation.

## 5. Evaluation Metrics

### Workflow Success Rate

```text
Success rate =
    Successful workflows / Total workflows × 100
```

Workflow success represents successful completion according to the applicable strategy.

It is not equivalent to factual accuracy.

### Evaluated Quality

The external model-based evaluator assesses:

- Correctness: 50%.
- Completeness: 30%.
- Relevance: 20%.

Unavailable evaluations are reported through quality coverage.

An unsuccessful workflow without an answer can receive a zero quality score.

### Latency

Latency is measured in milliseconds for each inference workflow.

Both mean latency and 95th-percentile latency are reported.

### Estimated Inference Cost

Inference cost includes known estimated provider usage associated with the strategy.

The primary cost comparison excludes the separate external quality evaluation expense.

Unknown costs are not assumed to be zero.

### Matched Cost Reduction

```text
Cost reduction (%) =
    (Baseline cost - NeuroRoute cost)
    / Baseline cost × 100
```

The reported comparison uses matched requests for which both strategies have known costs.

Negative reductions indicate that NeuroRoute consumes more resources.

## 6. Overall Experimental Results

| Metric | Static FAST | Static STRONG | NeuroRoute |
|---|---:|---:|---:|
| Workflows | 40 | 40 | 40 |
| Successful | 39 | 40 | 40 |
| Failed | 1 | 0 | 0 |
| Success rate | 97.50% | 100% | 100% |
| Mean evaluated quality | 96.90% | 98.68% | 99.93% |
| Quality coverage | 100% | 100% | 97.50% |
| Average latency | 1078.91 ms | 1665.88 ms | 1347.73 ms |
| P95 latency | 1815.44 ms | 5026.64 ms | 3683.56 ms |
| Mean known cost | $0.000157509 | $0.000437060 | $0.000282959 |
| Total known inference cost | $0.00614285 | $0.01748238 | $0.01131834 |
| Known tokens | 20,180 | 27,852 | 36,046 |
| Provider attempts | 40 | 40 | 48 |
| Retries | 0 | 0 | 0 |
| Escalations | 0 | 0 | 1 |
| Unknown cost workflows | 1 | 0 | 0 |

## 7. Matched Comparisons

### NeuroRoute versus Static STRONG

| Metric | Result |
|---|---:|
| Estimated inference cost reduction | 35.2586% |
| Average latency reduction | 19.0981% |
| Mean evaluated quality difference | +1.2154 percentage points |
| Success rate difference | 0 percentage points |
| Matched cost requests | 40 |
| Matched quality requests | 39 |

NeuroRoute preserved the observed workflow success rate while reducing mean estimated cost and latency compared with the static strong-model baseline.

### NeuroRoute versus Static FAST

| Metric | Result |
|---|---:|
| Estimated inference cost reduction | -65.0125% |
| Average latency reduction | -24.9156% |
| Mean evaluated quality difference | +3.0051 percentage points |
| Success rate difference | +2.5 percentage points |
| Matched cost requests | 39 |
| Matched quality requests | 39 |

NeuroRoute consumed more resources than Static FAST in the matched comparison.

Its observed advantage was stronger evaluated quality and workflow success.

This demonstrates a quality-resource trade-off rather than universal resource minimization.

## 8. Tail Latency Analysis

| Strategy | P95 latency |
|---|---:|
| Static FAST | 1.815 seconds |
| NeuroRoute | 3.684 seconds |
| Static STRONG | 5.027 seconds |

NeuroRoute reduced observed P95 latency by approximately 26.72% compared with Static STRONG.

However, its P95 latency remained higher than Static FAST.

The benchmark contains only 40 requests per strategy, so percentile estimates should be interpreted cautiously.

## 9. Category-Wise Analysis

### Average Latency in Milliseconds

| Category | Static FAST | Static STRONG | NeuroRoute |
|---|---:|---:|---:|
| Coding | 1030.47 | 1599.03 | 1070.80 |
| Document QA | 696.11 | 742.25 | 2191.62 |
| Explanation | 1106.95 | 2442.93 | 1363.04 |
| Factual | 733.80 | 680.02 | 634.75 |
| Reasoning | 1784.88 | 2836.64 | 2306.00 |
| Summarization | 780.84 | 799.35 | 536.52 |

### Average Known Estimated Cost in USD

| Category | Static FAST | Static STRONG | NeuroRoute |
|---|---:|---:|---:|
| Coding | 0.000181279 | 0.000418270 | 0.000164459 |
| Document QA | 0.000091565 | 0.000165380 | 0.000571858 |
| Explanation | 0.000202645 | 0.000651744 | 0.000278416 |
| Factual | 0.000045513 | 0.000108701 | 0.000044758 |
| Reasoning | 0.000292850 | 0.000856862 | 0.000606993 |
| Summarization | 0.000072788 | 0.000134060 | 0.000068478 |

### Interpretation

NeuroRoute consumed less average cost and latency than Static STRONG in five of six categories.

Coding demonstrated substantial estimated cost savings.

Explanation tasks demonstrated a substantial reduction in average latency.

Factual and summarization tasks were particularly suitable for lightweight inference.

The document category consumed more resources because NeuroRoute executes retrieval, evidence fusion, and verification instead of simply supplying the full document to the model.

The small source document favors the static document baselines in this experiment.

Larger-document evaluation would be needed to establish how the retrieval trade-off changes with document size.

## 10. Reasoning Reliability

| Strategy | Successful reasoning workflows |
|---|---:|
| Static FAST | 7/8 |
| Static STRONG | 8/8 |
| NeuroRoute | 8/8 |

NeuroRoute preserved the observed reasoning workflow success rate of Static STRONG while reducing category-level average cost and latency.

The failure of one Static FAST reasoning request is evidence of a limitation in this sample, not a general failure probability for the model.

## 11. Routing Distribution

| Route | Final model | Requests |
|---|---|---:|
| FAST | GPT-OSS 20B | 34 |
| STRONG | GPT-OSS 120B | 2 |
| HYBRID_RAG | GPT-OSS 20B | 3 |
| HYBRID_RAG | GPT-OSS 120B | 1 |

The final selected model distribution was:

- GPT-OSS 20B: 37 of 40 requests.
- GPT-OSS 120B: 3 of 40 requests.

Final model selection does not represent all provider invocations.

Some workflows also invoke verification or escalation models.

NeuroRoute recorded 48 provider attempts across 40 workflows, compared with 40 provider attempts for each static baseline.

## 12. Verification and Escalation

The primary benchmark recorded one escalation and zero retries for NeuroRoute.

All 40 NeuroRoute workflows completed successfully.

The experiment establishes that escalation occurred within the evaluated workflow.

It does not independently isolate how much of the observed quality difference was caused by verification, model selection, retrieval, or escalation.

A dedicated ablation study would be needed to establish those individual contributions.

## 13. Adaptive Routing Evaluation

The adaptive experiment is separate from the primary benchmark.

### Calibration

Five factual requests were executed using both models.

Model assignments were forced during calibration to collect comparable observations.

This produced ten genuine provider executions in an isolated performance history.

### Results

| Metric | FAST | STRONG |
|---|---:|---:|
| Observations | 5 | 5 |
| Internal quality proxy | 0.90 | 0.90 |
| Reliability | 100% | 100% |
| Average estimated cost | $0.000041014 | $0.000097932 |
| Average model-stage latency | 505.88 ms | 619.30 ms |

The FAST model demonstrated approximately:

- 58.12% lower estimated cost.
- 18.31% lower average model-stage latency.

The internal verification scores were equal.

### Held-Out Routing

Held-out request:

```text
What does TCP stand for?
```

| Parameter | Observed result |
|---|---|
| Default model | GPT-OSS 20B |
| Adaptive model | GPT-OSS 20B |
| Optimization score | 0.9550 |
| Historical observations | 5 |
| Minimum threshold reached | Yes |
| Model selection changed | No |
| Held-out workflow success | Yes |

The adaptive routing policy selected the same model as the default policy.

This confirms history-informed policy activation.

It does not demonstrate an observed model switch or a causal improvement due to adaptive learning.

A further controlled switching experiment is planned for final validation.

Any synthetic observations used to demonstrate deterministic policy behavior must be clearly identified as synthetic.

## 14. Benchmark Expenditure

| Strategy | Known inference cost | Known external evaluation cost |
|---|---:|---:|
| Static FAST | $0.00614285 | $0.01409820 |
| Static STRONG | $0.01748238 | $0.01768167 |
| NeuroRoute | $0.01131834 | $0.01358114 |
| Total | $0.03494357 | $0.04536101 |

The combined known estimated expenditure was approximately $0.08030458.

This excludes unknown-cost operations and separate smoke and adaptive evaluations.

These are recorded estimates, not actual provider invoices.

## 15. Illustrative Business Impact

Using the measured mean estimated costs:

| Comparable requests | Static STRONG | NeuroRoute | Projected savings |
|---:|---:|---:|---:|
| 10,000 | $4.37 | $2.83 | $1.54 |
| 100,000 | $43.71 | $28.30 | $15.41 |
| 1,000,000 | $437.06 | $282.96 | $154.10 |
| 10,000,000 | $4,370.59 | $2,829.58 | $1,541.01 |

These values are illustrative extrapolations.

They assume unchanged request composition, model pricing, token usage, and execution behavior.

Infrastructure expenses, document indexing, and separate external evaluation costs are excluded.

These projections do not establish production throughput or actual commercial savings.

## 16. Threats to Validity

### Dataset Size

The dataset contains only 40 requests across six categories.

### Evaluator Bias

The STRONG model is also used as the external evaluator.

Quality scores may reflect evaluator-specific preferences.

### Missing Measurements

One NeuroRoute quality evaluation and one Static FAST inference cost measurement are unavailable.

### Document Evaluation

Static document baselines receive the full document directly.

The benchmark uses a small document and excludes indexing time.

### Coding Evaluation

Generated programs were not independently executed against comprehensive correctness tests.

### Provider Variability

External provider latency, availability, and resource pricing may vary.

### Adaptive Policy

History is disabled in the primary benchmark.

The separate adaptive experiment contains only one held-out routing test.

### Statistical Uncertainty

The benchmark does not establish statistical significance or broad population-level performance guarantees.

## 17. Reproducibility Artifacts

- [Evaluation dataset](../evaluation/datasets/benchmark_requests.json)
- [Full benchmark report](../evaluation/results/full_benchmark_report.json)
- [Benchmark metadata](../evaluation/results/full_benchmark_metadata.json)
- [Raw workflow records](../evaluation/results/full_benchmark.jsonl)
- [Raw results CSV](../evaluation/results/full_benchmark_raw.csv)
- [Strategy summary](../evaluation/results/full_benchmark_summary.csv)
- [Category results](../evaluation/results/full_benchmark_categories.csv)
- [Matched comparisons](../evaluation/results/full_benchmark_comparison.csv)
- [Routing distribution](../evaluation/results/full_benchmark_routing.csv)
- [Adaptive benchmark](../evaluation/results/adaptive_benchmark_report.json)

Dataset and document hashes are preserved in the benchmark metadata.

## 18. Conclusion

The controlled experiment supports NeuroRoute's objective of balancing inference resource consumption, quality proxies, and workflow reliability.

Compared with Static STRONG, NeuroRoute achieved the same observed workflow success rate with 35.26% lower matched estimated inference cost and 19.10% lower average latency.

Compared with Static FAST, NeuroRoute demonstrated higher evaluated quality and workflow success at the expense of additional resources.

These findings support the feasibility of adaptive orchestration while leaving production-scale evaluation, independent quality assessment, and broader adaptive-policy experiments as future validation opportunities.
