import { useState } from 'react'

import {
  ArrowDownRight,
  ArrowUpRight,
} from 'lucide-react'

type Baseline = 'FAST' | 'STRONG'

const benchmark = {
  NEUROROUTE: {
    latency: 1347.730575,
    cost: 0.0002829585,
    success: 100,
    quality: 99.928205,
    qualityCoverage: 97.5,
  },
  FAST: {
    latency: 1078.913172,
    cost: 0.000157508974,
    success: 97.5,
    quality: 96.895,
    qualityCoverage: 100,
  },
  STRONG: {
    latency: 1665.881468,
    cost: 0.0004370595,
    success: 100,
    quality: 98.68,
    qualityCoverage: 100,
  },
}

const matchedComparison = {
  FAST: {
    costReduction: -65.0125,
    latencyReduction: -24.9156,
    qualityDifference: 3.0051,
    costPairs: 39,
  },
  STRONG: {
    costReduction: 35.2586,
    latencyReduction: 19.0981,
    qualityDifference: 1.2154,
    costPairs: 40,
  },
}

export default function BenchmarkComparison() {
  const [baseline, setBaseline] =
    useState<Baseline>('STRONG')

  const current = benchmark.NEUROROUTE
  const comparison = benchmark[baseline]
  const matched = matchedComparison[baseline]

  const metrics = [
    {
      label: 'Average latency',
      current: current.latency,
      baseline: comparison.latency,
      format: (value: number) =>
        `${(value / 1000).toFixed(3)} s`,
    },
    {
      label: 'Average known inference cost',
      current: current.cost,
      baseline: comparison.cost,
      format: (value: number) =>
        `$${value.toFixed(7)}`,
    },
    {
      label: 'Execution success rate',
      current: current.success,
      baseline: comparison.success,
      format: (value: number) =>
        `${value.toFixed(1)}%`,
    },
    {
      label: 'Mean evaluated quality score',
      current: current.quality,
      baseline: comparison.quality,
      format: (value: number) =>
        `${value.toFixed(2)}%`,
    },
  ]

  return (
    <section className="nr-benchmark-surface">
      <div className="nr-section-kicker">
        <span>BENCHMARK / COMPARATIVE STUDY</span>
        <span>40 REQUESTS · 3 STRATEGIES</span>
      </div>

      <div className="nr-benchmark-header">
        <div>
          <h2>Measured advantage.</h2>

          <p>
            Compare actual inference performance
            across three execution strategies.
          </p>
        </div>

        <div className="nr-baseline-switch">
          {(['FAST', 'STRONG'] as const).map(value => (
            <button
              key={value}
              type="button"
              aria-pressed={baseline === value}
              onClick={() => setBaseline(value)}
              className={
                baseline === value ? 'is-active' : ''
              }
            >
              Static {value}
            </button>
          ))}
        </div>
      </div>

      <div className="nr-benchmark-highlight">
        {[
          {
            label: 'Matched cost comparison',
            value: matched.costReduction,
            pairs: matched.costPairs,
          },
          {
            label: 'Matched latency comparison',
            value: matched.latencyReduction,
            pairs: 40,
          },
        ].map(item => {
          const lower = item.value >= 0

          return (
            <div key={item.label}>
              <span>{item.label}</span>

              <strong
                className={
                  lower ? 'nr-positive' : 'nr-negative'
                }
              >
                {lower
                  ? <ArrowDownRight size={25} />
                  : <ArrowUpRight size={25} />}

                {Math.abs(item.value).toFixed(2)}%
              </strong>

              <p>
                {lower ? 'Lower' : 'Higher'} than Static{' '}
                {baseline} · {item.pairs} matched pairs
              </p>
            </div>
          )
        })}

        <div>
          <span>Matched quality difference</span>

          <strong className="nr-positive">
            <ArrowUpRight size={25} />
            {matched.qualityDifference.toFixed(2)} pp
          </strong>

          <p>39 matched evaluated responses</p>
        </div>
      </div>

      <div className="nr-benchmark-bars">
        {metrics.map(metric => {
          const maximum = Math.max(
            metric.current,
            metric.baseline,
            Number.EPSILON,
          )

          return (
            <div
              className="nr-comparison-group"
              key={metric.label}
            >
              <h3>{metric.label}</h3>

              <div className="nr-comparison-label">
                <span>NeuroRoute</span>
                <strong>{metric.format(metric.current)}</strong>
              </div>

              <div className="nr-comparison-track">
                <div
                  className="nr-comparison-fill"
                  style={{
                    width: `${
                      metric.current / maximum * 100
                    }%`,
                  }}
                />
              </div>

              <div className="nr-comparison-label">
                <span>Static {baseline}</span>

                <strong>
                  {metric.format(metric.baseline)}
                </strong>
              </div>

              <div className="nr-comparison-track">
                <div
                  className="nr-comparison-fill is-baseline"
                  style={{
                    width: `${
                      metric.baseline / maximum * 100
                    }%`,
                  }}
                />
              </div>
            </div>
          )
        })}
      </div>

      <div className="nr-benchmark-footnote">
        <p>
          Benchmark snapshot: 120 actual inference workflows.
          Matched comparisons exclude unavailable measurements.
          The bars display overall strategy averages.
        </p>

        <p>
          Quality evaluation coverage: NeuroRoute{' '}
          {current.qualityCoverage}%, Static {baseline}{' '}
          {comparison.qualityCoverage}%.
          Quality scores are LLM-based evaluations,
          not independently measured accuracy.
        </p>
      </div>
    </section>
  )
}