import { useMemo, useState } from 'react'

import {
  ReactFlow,
  Background,
  BackgroundVariant,
  Controls,
  MiniMap,
} from '@xyflow/react'

import { Workflow } from 'lucide-react'

import '@xyflow/react/dist/style.css'

import ExecutionNode from './ExecutionNode'

import { buildGraphLayout } from './graphLayout'
import type { FlowExecutionNode } from './graphLayout'

import type {
  ExecutionGraphData,
  ExecutionNodeResult,
} from '../../types/graph'

interface ExecutionGraphProps {
  graph: ExecutionGraphData | null

  nodeResults?: Record<string, ExecutionNodeResult>
}

const nodeTypes = {
  execution: ExecutionNode,
}

const EMPTY_RESULTS: Record<string, ExecutionNodeResult> = {}

const legend = [
  { label: 'Success', color: '#16856a' },
  { label: 'Failed', color: '#c24152' },
  { label: 'Running', color: '#2563eb' },
  { label: 'Skipped', color: '#64748b' },
  { label: 'Pending', color: '#b7791f' },
  { label: 'Budget exceeded', color: '#c26b25' },
]

export default function ExecutionGraph({
  graph,
  nodeResults = EMPTY_RESULTS,
}: ExecutionGraphProps) {
  const [selectedNodeId, setSelectedNodeId] =
    useState<string | null>(null)

  const layout = useMemo(
    () =>
      graph
        ? buildGraphLayout(graph, nodeResults)
        : { nodes: [], edges: [] },
    [graph, nodeResults],
  )

  const selectedNode = graph?.nodes.find(
    node => node.node_id === selectedNodeId,
  )

  const selectedResult = selectedNode
    ? nodeResults[selectedNode.node_id]
    : undefined

  if (!graph || graph.nodes.length === 0) {
    return (
      <div className="min-h-64 flex flex-col items-center justify-center text-slate-500">

        <Workflow size={42} />

        <p className="text-sm mt-4">
          No execution graph available
        </p>

        <p className="text-xs mt-2">
          Execute an inference request to visualize its workflow.
        </p>

      </div>
    )
  }

  return (
    <div className="space-y-4">

      <div className="flex flex-wrap gap-3">

        {legend.map(item => (
          <div
            key={item.label}
            className="flex items-center gap-2 text-xs text-slate-600"
          >
            <span
              className="w-2.5 h-2.5 rounded-full"
              style={{ background: item.color }}
            />

            {item.label}
          </div>
        ))}

      </div>

      <div className="nr-flow-viewport rounded-xl border border-slate-200 overflow-hidden bg-[#fafafe]">

        <ReactFlow
          key={graph.graph_id}
          nodes={layout.nodes}
          edges={layout.edges}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.15 }}
          minZoom={0.15}
          maxZoom={2}
          nodesDraggable={false}
          nodesConnectable={false}
          onNodeClick={(_, node) => setSelectedNodeId(node.id)}
          onPaneClick={() => setSelectedNodeId(null)}
          proOptions={{ hideAttribution: false }}
        >

          <Background
            variant={BackgroundVariant.Dots}
            gap={20}
            size={1}
            color="#d8dbe7"
          />

          <Controls />

          <MiniMap
            pannable
            zoomable
            nodeColor={node => {
              const data = (node as FlowExecutionNode).data

              const status =
                data.result?.status ?? data.graphNode.status

              return (
                legend.find(
                  item =>
                    item.label.toUpperCase().replace(' ', '_')
                    === status,
                )?.color ?? '#64748b'
              )
            }}
          />

        </ReactFlow>

      </div>

      {selectedNode && (
        <div className="rounded-xl border border-slate-200 bg-[#f8f8fc] p-4">

          <h4 className="font-semibold">
            {selectedNode.display_name}
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4 text-sm">

            <div>
              <p className="text-slate-500 text-xs">
                Node ID
              </p>

              {selectedNode.node_id}
            </div>

            <div>
              <p className="text-slate-500 text-xs">
                Node type
              </p>

              {selectedNode.node_type}
            </div>

            <div>
              <p className="text-slate-500 text-xs">
                Model
              </p>

              {selectedResult?.model_id
                ?? selectedNode.model_id
                ?? '—'}
            </div>

            <div>
              <p className="text-slate-500 text-xs">
                Status
              </p>

              {selectedResult?.status ?? selectedNode.status}
            </div>

            <div>
              <p className="text-slate-500 text-xs">
                Token consumption
              </p>

              {selectedResult?.token_usage?.total_tokens ?? '—'}
            </div>

            <div>
              <p className="text-slate-500 text-xs">
                Retry count
              </p>

              {selectedResult?.retry_count ?? '—'}
            </div>

          </div>

        </div>
      )}

    </div>
  )
}