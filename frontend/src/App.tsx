import { BrainCircuit } from 'lucide-react'

function App() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
      <div className="text-center p-8">
        <BrainCircuit
          className="mx-auto mb-6 text-cyan-400"
          size={72}
        />

        <h1 className="text-5xl font-bold tracking-tight">
          Neuro<span className="text-cyan-400">Route</span>
        </h1>

        <p className="mt-4 text-lg text-slate-400">
          Self-Optimizing AI Inference Architecture
        </p>

        <div className="mt-8 inline-flex rounded-full border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-emerald-400">
          Environment Initialized
        </div>

        <p className="mt-6 text-sm text-slate-500">
          SpectoV SNH&apos;26 | SNH-AI-02
        </p>
      </div>
    </main>
  )
}

export default App