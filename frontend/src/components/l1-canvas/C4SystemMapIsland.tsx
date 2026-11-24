import { Background, Controls, ReactFlow, type Edge, type Node } from '@xyflow/react';
import '@xyflow/react/dist/style.css';

export interface C4NodeData {
  id: string;
  label: string;
  role: string;
  modules: number;
  symbols: number;
  x: number;
  y: number;
}

export interface C4EdgeData {
  id: string;
  source: string;
  target: string;
  active: boolean;
}

interface C4SystemMapIslandProps {
  nodes: C4NodeData[];
  edges: C4EdgeData[];
}

export function C4SystemMapIsland({ nodes, edges }: C4SystemMapIslandProps) {
  const flowNodes: Node[] = nodes.map((n) => ({
    id: n.id,
    position: { x: n.x, y: n.y },
    data: {
      label: `${n.label} (${n.modules} files · ${n.symbols} sym)`,
    },
    style: {
      background: 'var(--surface-2)',
      color: 'var(--ink-primary)',
      border: '1px solid var(--border-strong)',
      borderRadius: '6px',
      padding: '8px 12px',
      fontSize: '12px',
      fontFamily: 'Geist Mono, monospace',
      width: 210,
    },
  }));

  const flowEdges: Edge[] = edges.map((e) => ({
    id: e.id,
    source: e.source,
    target: e.target,
    animated: e.active,
    style: {
      stroke: e.active ? 'var(--primary)' : 'var(--border-strong)',
      strokeWidth: 1.5,
    },
  }));

  return (
    <div className="w-full h-[460px] praxis-dot-grid rounded-lg border border-border-subtle overflow-hidden" dir="ltr">
      <ReactFlow nodes={flowNodes} edges={flowEdges} fitView>
        <Background gap={20} size={1} color="#2A292D" />
        <Controls />
      </ReactFlow>
    </div>
  );
}

export default C4SystemMapIsland;
