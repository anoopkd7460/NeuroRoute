import {
  MarkerType,
} from '@xyflow/react'

import type {
  Node,
  Edge,
} from '@xyflow/react'

import type {
  ExecutionGraphData,
  ExecutionNodeResult,
  GraphNodeData,
} from '../../types/graph'

export type FlowExecutionNode = Node<
  GraphNodeData,
  'execution'
>

const NODE_WIDTH = 240
const HORIZONTAL_GAP = 55
const VERTICAL_GAP = 175

export function buildGraphLayout(
  graph: ExecutionGraphData,
  results: Record<string, ExecutionNodeResult> = {},
): {
  nodes: FlowExecutionNode[]
  edges: Edge[]
} {
  const levels = new Map<string, number>()

  const indegrees = new Map<string, number>()

  const outgoing = new Map<string, string[]>()

  for (const node of graph.nodes) {
    indegrees.set(node.node_id, 0)
    outgoing.set(node.node_id, [])
    levels.set(node.node_id, 0)
  }

  for (const edge of graph.edges) {
    if (
      !indegrees.has(edge.source) ||
      !indegrees.has(edge.target)
    ) {
      continue
    }

    outgoing.get(edge.source)?.push(edge.target)

    indegrees.set(
      edge.target,
      (indegrees.get(edge.target) ?? 0) + 1,
    )
  }

  const queue = graph.nodes
    .filter(node => indegrees.get(node.node_id) === 0)
    .map(node => node.node_id)

  while (queue.length > 0) {
    const current = queue.shift()!

    const level = levels.get(current) ?? 0

    for (const target of outgoing.get(current) ?? []) {
      levels.set(
        target,
        Math.max(
          levels.get(target) ?? 0,
          level + 1,
        ),
      )

      const remaining =
        (indegrees.get(target) ?? 0) - 1

      indegrees.set(target, remaining)

      if (remaining === 0) {
        queue.push(target)
      }
    }
  }

  const grouped = new Map<number, string[]>()

  for (const node of graph.nodes) {
    const level = levels.get(node.node_id) ?? 0

    const group = grouped.get(level) ?? []

    group.push(node.node_id)

    grouped.set(level, group)
  }

  const nodes: FlowExecutionNode[] = graph.nodes.map(
    graphNode => {
      const level = levels.get(graphNode.node_id) ?? 0

      const group = grouped.get(level) ?? []

      const index = group.indexOf(graphNode.node_id)

      const totalWidth =
        group.length * NODE_WIDTH +
        Math.max(0, group.length - 1) * HORIZONTAL_GAP

      return {
        id: graphNode.node_id,

        type: 'execution',

        position: {
          x:
            graphNode.node_id === 'escalation' ||
            graphNode.node_id === 'final_verification'
              ? NODE_WIDTH / 2 + HORIZONTAL_GAP
              : index * (NODE_WIDTH + HORIZONTAL_GAP)
                - totalWidth / 2,

          y: level * VERTICAL_GAP,
        },

        data: {
          graphNode,
          result: results[graphNode.node_id],
        },

        draggable: false,
      }
    },
  )

  const edges: Edge[] = graph.edges
    .filter(
      edge =>
        indegrees.has(edge.source) &&
        indegrees.has(edge.target),
    )
    .map((edge, index) => {
      const source = results[edge.source]

      const target = results[edge.target]

      const sourceGraph = graph.nodes.find(
        node => node.node_id === edge.source,
      )

      const targetGraph = graph.nodes.find(
        node => node.node_id === edge.target,
      )

      const targetStatus =
        target?.status ?? targetGraph?.status

      const sourceStatus =
        source?.status ?? sourceGraph?.status

      const verification = source?.verification

      const conditionMatches =
        edge.condition === 'ALWAYS' ||
        (
          edge.condition === 'PASSED' &&
          verification?.passed === true
        ) ||
        (
          edge.condition === 'FAILED' &&
          verification?.passed === false
        )

      const active =
        sourceStatus === 'SUCCESS' &&
        conditionMatches &&
        targetStatus !== 'SKIPPED' &&
        targetStatus !== 'PENDING'

      const color = active
        ? '#16856a'
        : '#a5a8bb'

      return {
        id: `${edge.source}-${edge.target}-${index}`,

        source: edge.source,

        target: edge.target,

        type: 'smoothstep',

        label:
          edge.condition === 'ALWAYS'
            ? undefined
            : edge.condition,

        animated: targetStatus === 'RUNNING' && active,

        style: {
          stroke: color,
          strokeWidth: active ? 2 : 1.4,
          strokeDasharray: active ? undefined : '5 5',
        },

        markerEnd: {
          type: MarkerType.ArrowClosed,
          color,
        },

        labelStyle: {
          fill: color,
          fontSize: 11,
          fontWeight: 600,
        },

        labelBgStyle: {
          fill: '#fafafe',
        },

        labelBgPadding: [5, 3],
      }
    })

  return { nodes, edges }
}