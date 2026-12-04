import { useState } from 'react'

import {
  ArrowDown,
  ArrowUpRight,
  AudioLines,
  BrainCircuit,
  FileText,
  Image as ImageIcon,
  MessageSquare,
  Network,
  ShieldCheck,
  SlidersHorizontal,
  Workflow,
  Zap,
} from 'lucide-react'

import BrandLogo from '../components/branding/BrandLogo'
import NeuralField from '../components/landing/NeuralField'

import '../styles/tokens.css'
import '../styles/landing.css'

const architecture = [
  {
    number: '01',
    title: 'Understand',
    label: 'REQUEST INTELLIGENCE',
    icon: BrainCircuit,
    description:
      'Every request is analyzed for modality, task complexity, risk and resource constraints before execution begins.',
    details: [
      'Modality detection',
      'Complexity classification',
      'Risk assessment',
      'Resource estimation',
    ],
  },
  {
    number: '02',
    title: 'Orchestrate',
    label: 'DYNAMIC GRAPH PLANNING',
    icon: Network,
    description:
      'NeuroRoute constructs a request-specific execution graph, selecting eligible models and retrieval components instead of relying on a fixed inference pipeline.',
    details: [
      'Dynamic execution DAG',
      'Capability-aware routing',
      'Hybrid retrieval',
      'Conditional execution',
    ],
  },
  {
    number: '03',
    title: 'Verify',
    label: 'QUALITY CONTROL',
    icon: ShieldCheck,
    description:
      'Generated answers undergo structural or semantic verification. When an answer fails verification, the engine can escalate to a stronger model within its resource budget.',
    details: [
      'Structural verification',
      'Semantic evaluation',
      'Source validation',
      'Bounded escalation',
    ],
  },
  {
    number: '04',
    title: 'Adapt',
    label: 'SELF-OPTIMIZATION',
    icon: SlidersHorizontal,
    description:
      'Historical execution observations influence future routing decisions through a weighted optimization policy balancing quality, reliability, cost and latency.',
    details: [
      'Performance feedback',
      'Historical observations',
      'Weighted optimization',
      'Rule-based cold start',
    ],
  },
]

const modalities = [
  {
    number: '01',
    title: 'Language',
    type: 'TEXT',
    description:
      'Reasoning, explanations, coding and general intelligence.',
    icon: MessageSquare,
  },
  {
    number: '02',
    title: 'Knowledge',
    type: 'DOCUMENT',
    description:
      'Grounded answers through vector and keyword retrieval.',
    icon: FileText,
  },
  {
    number: '03',
    title: 'Vision',
    type: 'IMAGE',
    description:
      'Visual understanding through specialized multimodal inference.',
    icon: ImageIcon,
  },
  {
    number: '04',
    title: 'Speech',
    type: 'AUDIO',
    description:
      'Audio transcription followed by language understanding.',
    icon: AudioLines,
  },
]

export default function Landing() {
  const [activeStep, setActiveStep] = useState(0)

  const selected = architecture[activeStep]
  const SelectedIcon = selected.icon

  return (
    <div className="nr-landing">
      <div className="nr-navigation-wrap">
        <nav
          className="nr-navigation"
          aria-label="Main navigation"
        >
          <a href="/" className="nr-brand-link">
            <BrandLogo />
          </a>

          <div className="nr-navigation-links">
            <a href="#technology">Technology</a>
            <a href="#benchmarks">Performance</a>
            <a href="#modalities">Capabilities</a>
          </div>

          <a
            href="/studio"
            className="nr-button nr-button-dark nr-nav-launch"
          >
            Launch engine
            <ArrowUpRight size={15} />
          </a>
        </nav>
      </div>

      <main>
        <section className="nr-hero nr-container">
          <div className="nr-hero-copy">
            <div className="nr-eyebrow">
              <span className="nr-status-dot" />
              SELF-OPTIMIZING AI INFRASTRUCTURE
            </div>

            <h1>
              Intelligence,
              <span>orchestrated.</span>
            </h1>

            <div className="nr-hero-subtitle">
              Every request.
              <br />
              A different path.
              <br />
              A smarter decision.
            </div>

            <p className="nr-hero-description">
              An adaptive inference architecture that
              dynamically routes, verifies and optimizes
              AI execution across specialized models.
            </p>

            <div className="nr-hero-actions">
              <a
                href="/studio"
                className="nr-button nr-button-primary"
              >
                Experience the engine
                <ArrowUpRight size={19} />
              </a>

              <a
                href="#technology"
                className="nr-button nr-button-quiet"
              >
                Explore architecture
                <ArrowDown size={17} />
              </a>
            </div>
          </div>

          <div className="nr-hero-visual">
            <div className="nr-visual-meta">
              <span>FIG. 01 — INFERENCE FIELD</span>
              <span>NEUROROUTE / V1.0</span>
            </div>

            <NeuralField />

            <div className="nr-visual-footer">
              <span>
                <Network size={15} />
                Dynamic orchestration
              </span>

              <span>
                <ShieldCheck size={15} />
                Verified execution
              </span>
            </div>
          </div>

          <div className="nr-hero-bottom">
            <span>BUILT FOR INTELLIGENT EXECUTION</span>
            <span>SCROLL TO DISCOVER</span>
            <ArrowDown size={14} />
          </div>
        </section>

        <section
          id="benchmarks"
          className="nr-performance nr-container"
        >
          <div className="nr-section-kicker">
            <span>01 / PERFORMANCE</span>
            <span>EMPIRICAL EVALUATION</span>
          </div>

          <div className="nr-section-heading">
            <h2>
              Measured.
              <br />
              Not imagined.
            </h2>

            <p>
              Evaluated across 40 requests, six task
              categories and three inference strategies,
              using genuine model executions.
            </p>
          </div>

          <div className="nr-stat-grid">
            <div className="nr-editorial-stat">
              <span className="nr-stat-index">01 — COST</span>

              <strong>35.26<span>%</span></strong>

              <h3>Lower inference cost</h3>

              <p>Compared with the static strong model.</p>
            </div>

            <div className="nr-editorial-stat">
              <span className="nr-stat-index">02 — SPEED</span>

              <strong>19.10<span>%</span></strong>

              <h3>Lower average latency</h3>

              <p>Compared with the static strong model.</p>
            </div>

            <div className="nr-editorial-stat">
              <span className="nr-stat-index">03 — SUCCESS</span>

              <strong>40<span>/40</span></strong>

              <h3>Successful requests</h3>

              <p>In the complete evaluation dataset.</p>
            </div>
          </div>

          <div className="nr-benchmark-note">
            <span>
              120 comparative inference workflows.
              Results are benchmark-specific. Cost and latency
              are higher than the static FAST baseline.
            </span>

            <a
              href="https://github.com/anoopkd7460/NeuroRoute/tree/main/evaluation/results"
              target="_blank"
              rel="noopener noreferrer"
            >
              Evaluation methodology
              <ArrowUpRight size={15} />
            </a>
          </div>
        </section>

        <section
          id="technology"
          className="nr-technology nr-container"
        >
          <div className="nr-section-kicker">
            <span>02 / ARCHITECTURE</span>
            <span>INTELLIGENCE IN MOTION</span>
          </div>

          <div className="nr-section-heading">
            <h2>
              Every request.
              <br />
              A different path.
            </h2>

            <p>
              Intelligence is not a single model.
              It is the ability to choose the right
              computational path for each request.
            </p>
          </div>

          <div className="nr-architecture">
            <div
              className="nr-architecture-tabs"
              role="tablist"
              aria-label="Architecture stages"
            >
              {architecture.map((step, index) => {
                const Icon = step.icon

                return (
                  <button
                    key={step.number}
                    id={`nr-stage-tab-${index}`}
                    type="button"
                    role="tab"
                    aria-selected={activeStep === index}
                    aria-controls="nr-stage-content"
                    className={
                      activeStep === index
                        ? 'nr-architecture-tab is-active'
                        : 'nr-architecture-tab'
                    }
                    onClick={() => setActiveStep(index)}
                  >
                    <span>{step.number}</span>

                    <Icon size={21} />

                    <strong>{step.title}</strong>

                    <ArrowUpRight size={16} />
                  </button>
                )
              })}
            </div>

            <div
              className="nr-architecture-content"
              id="nr-stage-content"
              role="tabpanel"
              aria-labelledby={`nr-stage-tab-${activeStep}`}
              key={selected.number}
            >
              <div className="nr-architecture-art">
                <div className="nr-architecture-orbit nr-orbit-one" />
                <div className="nr-architecture-orbit nr-orbit-two" />
                <div className="nr-architecture-orbit nr-orbit-three" />

                <div className="nr-architecture-icon">
                  <SelectedIcon size={58} strokeWidth={1.4} />
                </div>

                <span className="nr-architecture-art-number">
                  {selected.number}
                </span>
              </div>

              <div className="nr-architecture-description">
                <span className="nr-eyebrow">
                  {selected.label}
                </span>

                <h3>{selected.title}.</h3>

                <p>{selected.description}</p>

                <div className="nr-feature-list">
                  {selected.details.map((detail) => (
                    <span key={detail}>
                      <span />
                      {detail}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        <section
          id="modalities"
          className="nr-modalities nr-container"
        >
          <div className="nr-section-kicker">
            <span>03 / CAPABILITIES</span>
            <span>MULTIMODAL EXECUTION</span>
          </div>

          <div className="nr-section-heading">
            <h2>
              One engine.
              <br />
              Four modalities.
            </h2>

            <p>
              Specialized inference paths for different
              information formats, unified by a single
              adaptive execution architecture.
            </p>
          </div>

          <div className="nr-modality-grid">
            {modalities.map((modality) => {
              const Icon = modality.icon

              return (
                <a
                  key={modality.type}
                  href={`/studio?modality=${modality.type.toLowerCase()}`}
                  className="nr-modality"
                >
                  <div className="nr-modality-top">
                    <span>{modality.number}</span>
                    <ArrowUpRight size={20} />
                  </div>

                  <div className="nr-modality-icon">
                    <Icon size={43} strokeWidth={1.3} />
                  </div>

                  <span className="nr-modality-type">
                    {modality.type}
                  </span>

                  <h3>{modality.title}</h3>

                  <p>{modality.description}</p>
                </a>
              )
            })}
          </div>
        </section>

        <section
          id="about"
          className="nr-final-section nr-container"
        >
          <div className="nr-final-panel">
            <div className="nr-final-copy">
              <div className="nr-eyebrow">
                <Zap size={15} />
                ABOUT NEUROROUTE
              </div>

              <h2>
                Built to make AI
                <br />
                execution smarter.
              </h2>

              <p>
                NeuroRoute is a self-optimizing AI inference
                architecture designed to make intelligent
                execution more efficient, reliable and transparent.
              </p>

              <p>
                By combining adaptive model selection, dynamic
                execution graphs and response verification,
                it balances quality, latency and computational
                cost for individual requests.
              </p>
            </div>

            <div className="nr-final-graphic">
              <Workflow size={180} strokeWidth={0.55} />
            </div>
          </div>
        </section>
      </main>

      <footer className="nr-footer nr-container">
        <div className="nr-footer-main">
          <div className="nr-footer-brand">
            <a href="/" aria-label="NeuroRoute home">
              <BrandLogo />
            </a>

            <p>
              Adaptive AI inference. Intelligent orchestration.
              Measurable efficiency.
            </p>
          </div>

          <div className="nr-footer-column">
            <h3>Product</h3>
            <a href="#technology">Technology</a>
            <a href="#modalities">Capabilities</a>
            <a href="#benchmarks">Performance</a>
          </div>

          <div className="nr-footer-column">
            <h3>Resources</h3>

            <a
              href="https://github.com/anoopkd7460/NeuroRoute/tree/main/docs"
              target="_blank"
              rel="noopener noreferrer"
            >
              Documentation
            </a>

            <a
              href="https://github.com/anoopkd7460/NeuroRoute"
              target="_blank"
              rel="noopener noreferrer"
            >
              GitHub
            </a>

            <a
              href="https://github.com/anoopkd7460/NeuroRoute/tree/main/evaluation/results"
              target="_blank"
              rel="noopener noreferrer"
            >
              Benchmark results
            </a>
          </div>

          <div className="nr-footer-column">
            <h3>Connect</h3>
            <a href="#about">About us</a>

            <a
              href="https://www.linkedin.com/in/anoop-dwivedi/"
              target="_blank"
              rel="noopener noreferrer"
            >
              Contact
            </a>

            <a
              href="https://github.com/anoopkd7460/NeuroRoute/issues"
              target="_blank"
              rel="noopener noreferrer"
            >
              Report an issue
            </a>
          </div>
        </div>

        <div className="nr-footer-bottom">
          <span>&copy; 2026 NeuroRoute.</span>
          <span>SpectoV SNH'26</span>
        </div>
      </footer>
    </div>
  )
}