import { lazy, Suspense, useEffect, useState } from 'react';
import { Database, GitMerge, Network } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { C4EdgeData, C4NodeData } from './C4SystemMapIsland';

const C4SystemMapIsland = lazy(() => import('./C4SystemMapIsland'));
const MermaidDiagramIsland = lazy(() => import('./MermaidDiagramIsland'));

interface EREntity {
  table: string;
  pk: string;
  cols: string[];
  fts?: string;
}

interface ArchPayload {
  c4_nodes: C4NodeData[];
  c4_edges: C4EdgeData[];
  cycles: string[][];
  decoupling_score: number;
  edge_count: number;
  er_entities: EREntity[];
}

export function ArchitectureCanvasView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'c4' | 'er' | 'mermaid'>('c4');
  const [graph, setGraph] = useState<ArchPayload | null>(null);

  useEffect(() => {
    void fetch('/api/v4/architecture/graph')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: ArchPayload | null) => {
        if (d) setGraph(d);
      })
      .catch(() => {});
  }, []);

  const mermaidDef = `flowchart TD
  CMD[praxis_command] --> OS[praxis_os]
  AEG[praxis_aegis] --> OS
  OS --> MIND[praxis_mind]
  OS --> FORGE[praxis_forge]
  OS --> SENT[praxis_sentinel]
  OS --> SIL[praxis_silicon]
  OS --> GEN[praxis_genesis]`;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l1_arch_heading')}</h1>
          <div className="flex flex-wrap items-center gap-4 mt-1 font-mono text-xs text-ink-secondary tabular-nums" dir="ltr">
            <span>
              {t('l1_arch_decoupling')}: <strong className="text-success">{graph?.decoupling_score ?? 95.0}/100</strong>
            </span>
            <span>
              {t('l1_arch_cycles')}: <strong className="text-success">{graph?.cycles.length ?? 0}</strong>
            </span>
            <span>Edges: {graph?.edge_count ?? 14}</span>
          </div>
        </div>

        <div className="flex items-center gap-1 bg-surface-2 p-1 rounded border border-border-subtle">
          <button
            type="button"
            onClick={() => setTab('c4')}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium ${
              tab === 'c4' ? 'bg-primary text-on-primary' : 'text-ink-secondary hover:text-ink-primary'
            }`}
          >
            <Network size={14} />
            <span>{t('l1_arch_tab_c4')}</span>
          </button>
          <button
            type="button"
            onClick={() => setTab('er')}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium ${
              tab === 'er' ? 'bg-primary text-on-primary' : 'text-ink-secondary hover:text-ink-primary'
            }`}
          >
            <Database size={14} />
            <span>{t('l1_arch_tab_er')}</span>
          </button>
          <button
            type="button"
            onClick={() => setTab('mermaid')}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium ${
              tab === 'mermaid' ? 'bg-primary text-on-primary' : 'text-ink-secondary hover:text-ink-primary'
            }`}
          >
            <GitMerge size={14} />
            <span>D2 / Mermaid</span>
          </button>
        </div>
      </div>

      {tab === 'c4' && (
        <Suspense fallback={<div className="h-[460px] flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
          <C4SystemMapIsland nodes={graph?.c4_nodes ?? []} edges={graph?.c4_edges ?? []} />
        </Suspense>
      )}

      {tab === 'er' && (
        <div className="praxis-dot-grid rounded-lg border border-border-subtle p-5 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4" dir="ltr">
          {(graph?.er_entities ?? []).map((ent) => (
            <div key={ent.table} className="bg-surface-2 border border-border-strong rounded p-3 flex flex-col gap-2 font-mono">
              <div className="flex items-center justify-between border-b border-border-subtle pb-1.5">
                <span className="text-xs font-semibold text-primary">{ent.table}</span>
                {ent.fts && <span className="text-[10px] px-1.5 py-0.5 rounded bg-success-bg text-success">FTS5</span>}
              </div>
              <div className="text-[11px] text-warning">PK: {ent.pk}</div>
              <ul className="text-[11px] text-ink-secondary space-y-0.5">
                {ent.cols.map((c) => (
                  <li key={c}>· {c}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}

      {tab === 'mermaid' && (
        <Suspense fallback={<div className="h-64 flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
          <MermaidDiagramIsland definition={mermaidDef} />
        </Suspense>
      )}
    </div>
  );
}
