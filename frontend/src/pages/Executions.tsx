import { History } from 'lucide-react'

export default function Executions() {
  return (
    <div className="space-y-6">

      <div>

        <h2 className="text-2xl font-bold">
          Execution History
        </h2>

        <p className="text-slate-400 mt-2">
          Inspect historical workflows, routing decisions,
          execution costs and node-level traces.
        </p>

      </div>

      <section className="panel overflow-x-auto">

        <table className="w-full text-sm text-left">

          <thead className="text-slate-400 border-b border-slate-700">

            <tr>
              {[
                'Execution ID',
                'Model',
                'Route',
                'Status',
                'Latency',
                'Cost',
                'Tokens',
              ].map(label => (
                <th
                  key={label}
                  className="px-4 py-4 font-medium whitespace-nowrap"
                >
                  {label}
                </th>
              ))}
            </tr>

          </thead>

          <tbody>

            <tr>

              <td colSpan={7}>

                <div className="flex flex-col items-center justify-center min-h-64 text-slate-500">

                  <History size={38} />

                  <p className="text-sm mt-4">
                    Awaiting execution history
                  </p>

                </div>

              </td>

            </tr>

          </tbody>

        </table>

      </section>

    </div>
  )
}