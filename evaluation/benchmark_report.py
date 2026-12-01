import argparse
import json

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

RESULTS_DIRECTORY = (
    ROOT
    / "evaluation"
    / "results"
)


def safe_mean(series):

    valid = series.dropna()

    if valid.empty:
        return None

    return float(valid.mean())


def safe_sum(series):

    valid = series.dropna()

    if valid.empty:
        return None

    return float(valid.sum())


def safe_percentile(series, percentile):

    valid = series.dropna()

    if valid.empty:
        return None

    return float(
        valid.quantile(percentile)
    )


def summarize_group(group):

    successful = group[
        group["success"] == True
    ]

    quality = group["quality_score"]

    cost = group[
        "estimated_cost_usd"
    ]

    return {
        "strategy": group.iloc[0]["strategy"],

        "total_requests": len(group),

        "successful_requests": len(successful),

        "failed_requests": (
            len(group) - len(successful)
        ),

        "success_rate_percent": round(
            len(successful) / len(group) * 100,
            4
        ),

        "average_quality_score": safe_mean(
            quality
        ),

        "quality_coverage_percent": round(
            quality.notna().mean() * 100,
            4
        ),

        "average_latency_ms": safe_mean(
            group["latency_ms"]
        ),

        "p95_latency_ms": safe_percentile(
            group["latency_ms"],
            0.95
        ),

        "average_successful_latency_ms": safe_mean(
            successful["latency_ms"]
        ),

        "average_known_cost_usd": safe_mean(
            cost
        ),

        "total_known_cost_usd": safe_sum(
            cost
        ),

        "total_accounted_cost_usd": safe_sum(
            group["accounted_cost_usd"]
        ),

        "unknown_cost_requests": int(
            cost.isna().sum()
        ),

        "total_known_tokens": safe_sum(
            group["total_tokens"]
        ),

        "unknown_token_requests": int(
            group["total_tokens"].isna().sum()
        ),

        "total_provider_attempts": safe_sum(
            group["total_attempts"]
        ),

        "total_retries": safe_sum(
            group["retry_count"]
        ),

        "total_escalations": safe_sum(
            group["escalation_count"]
        ),

        "evaluation_success_rate_percent": round(
            group["evaluation_success"].mean() * 100,
            4
        ),

        "external_evaluation_cost_usd": safe_sum(
            group["evaluation_cost_usd"]
        ),

        "external_evaluation_unknown_cost_requests": int(
            group["evaluation_cost_usd"].isna().sum()
        )
    }


def improvement(baseline, dynamic):

    if baseline is None or dynamic is None:
        return None

    if baseline <= 0:
        return None

    return round(
        (baseline - dynamic)
        / baseline
        * 100,
        4
    )


def generate_report(run_name):

    checkpoint = (
        RESULTS_DIRECTORY
        / f"{run_name}.jsonl"
    )

    if not checkpoint.exists():

        raise FileNotFoundError(
            f"Missing benchmark: {checkpoint}"
        )

    df = pd.read_json(
        checkpoint,
        lines=True
    )

    df = df.drop_duplicates(
        subset=[
            "request_id",
            "strategy"
        ],
        keep="last"
    )

    if df.empty:

        raise ValueError(
            "Benchmark results are empty"
        )

    expected_strategies = {
        "STATIC_FAST",
        "STATIC_STRONG",
        "NEUROROUTE"
    }

    complete_ids = []

    for request_id, group in df.groupby(
        "request_id"
    ):

        if set(
            group["strategy"]
        ) == expected_strategies:

            complete_ids.append(
                request_id
            )

    paired = df[
        df["request_id"].isin(
            complete_ids
        )
    ].copy()

    if paired.empty:

        raise ValueError(
            "No requests have results "
            "for all three strategies"
        )

    summaries = [
        summarize_group(group)
        for _, group in paired.groupby(
            "strategy"
        )
    ]

    summary_df = pd.DataFrame(
        summaries
    )

    mapping = {
        row["strategy"]: row
        for row in summaries
    }

    dynamic = mapping["NEUROROUTE"]

    comparisons = []

    for baseline_name in [
        "STATIC_FAST",
        "STATIC_STRONG"
    ]:

        baseline = mapping[
            baseline_name
        ]

        left = paired[
            paired["strategy"] == baseline_name
        ]

        right = paired[
            paired["strategy"] == "NEUROROUTE"
        ]

        matched = left.merge(
            right,
            on="request_id",
            suffixes=("_baseline", "_dynamic")
        )

        known_cost = matched.dropna(
            subset=[
                "estimated_cost_usd_baseline",
                "estimated_cost_usd_dynamic"
            ]
        )

        known_quality = matched.dropna(
            subset=[
                "quality_score_baseline",
                "quality_score_dynamic"
            ]
        )

        comparisons.append({
            "baseline": baseline_name,

            "matched_cost_requests": len(
                known_cost
            ),

            "cost_reduction_percent": improvement(
                safe_mean(
                    known_cost[
                        "estimated_cost_usd_baseline"
                    ]
                ),
                safe_mean(
                    known_cost[
                        "estimated_cost_usd_dynamic"
                    ]
                )
            ),

            "latency_reduction_percent": improvement(
                baseline["average_latency_ms"],
                dynamic["average_latency_ms"]
            ),

            "matched_quality_requests": len(
                known_quality
            ),

            "quality_score_difference": (
                float(
                    (
                        known_quality[
                            "quality_score_dynamic"
                        ]
                        - known_quality[
                            "quality_score_baseline"
                        ]
                    ).mean()
                )
                if not known_quality.empty
                else None
            ),

            "success_rate_difference_pp": (
                dynamic["success_rate_percent"]
                - baseline["success_rate_percent"]
            )
        })

    category_summary = (
        paired.groupby(
            ["strategy", "category"]
        )
        .agg(
            requests=("request_id", "count"),
            success_rate=("success", "mean"),
            average_quality=(
                "quality_score",
                "mean"
            ),
            average_latency_ms=(
                "latency_ms",
                "mean"
            ),
            average_known_cost_usd=(
                "estimated_cost_usd",
                "mean"
            )
        )
        .reset_index()
    )

    routing = (
        paired[
            paired["strategy"] == "NEUROROUTE"
        ]
        .groupby(
            ["route", "model_id"],
            dropna=False
        )
        .size()
        .reset_index(
            name="count"
        )
    )

    metadata_path = (
        RESULTS_DIRECTORY
        / f"{run_name}_metadata.json"
    )

    metadata = json.loads(
        metadata_path.read_text(
            encoding="utf-8"
        )
    )

    report = {
        "run_name": run_name,

        "expected_requests": (
            metadata["request_count"]
        ),

        "completed_matched_requests": len(
            complete_ids
        ),

        "total_saved_workflows": len(df),

        "matched_workflows": len(paired),

        "benchmark_complete": (
            len(complete_ids)
            == metadata["request_count"]
        ),

        "metadata": metadata,

        "strategy_summary": summaries,

        "comparisons": comparisons,

        "limitations": [
            "Quality scores are reference-based "
            "LLM estimates, not certified accuracy.",

            "The STRONG model is also used as the "
            "external evaluator.",

            "Static document baselines receive "
            "the complete source document.",

            "Document indexing time is excluded.",

            "Unknown costs are not assumed to be zero.",

            "Cost improvements use requests with "
            "known costs for both compared strategies.",

            "Adaptive routing history is disabled "
            "in the primary benchmark.",

            "External evaluation cost is excluded "
            "from inference cost comparisons.",

            "Negative reduction percentages mean "
            "NeuroRoute consumed more resources."
        ]
    }

    df.to_csv(
        RESULTS_DIRECTORY
        / f"{run_name}_raw.csv",
        index=False
    )

    summary_df.to_csv(
        RESULTS_DIRECTORY
        / f"{run_name}_summary.csv",
        index=False
    )

    category_summary.to_csv(
        RESULTS_DIRECTORY
        / f"{run_name}_categories.csv",
        index=False
    )

    routing.to_csv(
        RESULTS_DIRECTORY
        / f"{run_name}_routing.csv",
        index=False
    )

    pd.DataFrame(
        comparisons
    ).to_csv(
        RESULTS_DIRECTORY
        / f"{run_name}_comparison.csv",
        index=False
    )

    report_path = (
        RESULTS_DIRECTORY
        / f"{run_name}_report.json"
    )

    report_path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    print("\nBENCHMARK SUMMARY")

    print(
        summary_df[[
            "strategy",
            "total_requests",
            "success_rate_percent",
            "average_quality_score",
            "average_latency_ms",
            "p95_latency_ms",
            "average_known_cost_usd"
        ]].to_string(index=False)
    )

    print("\nCOMPARATIVE RESULTS")

    print(
        pd.DataFrame(
            comparisons
        ).to_string(index=False)
    )

    print("\nNEUROROUTE ROUTING")

    print(
        routing.to_string(
            index=False
        )
    )

    print(
        "\nComplete benchmark:",
        report["benchmark_complete"]
    )

    print("\nReport:", report_path)

    return report


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--run-name",
        default="full_benchmark"
    )

    args = parser.parse_args()

    generate_report(
        args.run_name
    )