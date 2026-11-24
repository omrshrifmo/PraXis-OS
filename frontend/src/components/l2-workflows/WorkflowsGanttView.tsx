import { lazy, Suspense, useEffect, useState } from 'react';
import { Cpu, GitBranch, Zap } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { GanttTaskItem } from './GanttChartIsland';

const GanttChartIsland = lazy(() => import('./GanttChartIsland'));

interface GanttResponse {
  engine: string;
  max_workers: number;
  makespan_min: number;
  utilization_pct: number;
  drift_detected: boolean;
  tasks: GanttTaskItem[];
}

interface SubagentRecord {
  id: string;
  genome: string;
  role: string;
  ram_cap_mb: number;
  worktree: string;
  status: string;
}

export function WorkflowsGanttView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [gantt, setGantt] = useState<GanttResponse | null>(null);
  const [subagents, setSubagents] = useState<SubagentRecord[]>([]);
  const [workers, setWorkers] = useState(4);

  async function loadGantt(w: number) {
    try {
      const resp = await fetch(`/api/v4/workflows/gantt?workers=${w}`);
      if (resp.ok) {
        const data = (await resp.json()) as GanttResponse;
        setGantt(data);
      }
      const cResp = await fetch('/api/v4/cockpit');
      if (cResp.ok) {
        const cData = (await cResp.json()) as { subagents?: SubagentRecord[] };
        setSubagents(cData.subagents ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }

  useEffect(() => {
    void loadGantt(workers);
  }, [workers]);

  async function handleRebalance() {
    const nextW = workers < 6 ? 6 : 4;
    setWorkers(nextW);
    const resp = await fetch('/api/v4/workflows/rebalance', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ workers: nextW }),
    });
    if (resp.ok) {
      const data = (await resp.json()) as GanttResponse;
      setGantt(data);
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l2_wf_heading')}</h1>
          <div className="flex items-center gap-4 mt-1 font-mono text-xs text-ink-secondary tabular-nums" dir="ltr">
            <span>{gantt?.engine ?? 'topological-cpm-fallback'}</span>
            <span>
              {t('l2_wf_makespan')}: <strong className="text-primary">{gantt?.makespan_min ?? 14}m</strong>
            </span>
            <span>Workers: {workers}</span>
            <span>Util: {gantt?.utilization_pct ?? 84}%</span>
          </div>
        </div>
        <button
          type="button"
          onClick={() => void handleRebalance()}
          className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
        >
          <Zap size={14} />
          <span>{t('l2_wf_rebalance_btn')}</span>
        </button>
      </div>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-4">
        <Suspense fallback={<div className="h-72 flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
          <GanttChartIsland tasks={gantt?.tasks ?? []} />
        </Suspense>
      </section>

      <section className="flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <h2 className="font-display-header text-lg text-ink-primary">{t('l2_wf_swarm_heading')}</h2>
          <span dir="ltr" className="font-mono text-xs text-ink-muted">
            {subagents.length} geometric genomes · 0 avatars
          </span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3" dir="ltr">
          {subagents.slice(0, 12).map((agent) => (
            <div
              key={agent.id}
              className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2"
            >
              <div className="flex items-center justify-between">
                <div className="w-7 h-7 rounded bg-primary-soft border border-primary/30 text-primary flex items-center justify-center">
                  <GitBranch size={14} />
                </div>
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-success-bg text-success font-mono text-[10px]">
                  <Cpu size={10} />
                  &le; {agent.ram_cap_mb} MB
                </span>
              </div>
              <div className="font-mono text-xs font-semibold text-ink-primary truncate">{agent.id}</div>
              <div className="text-[11px] text-ink-secondary truncate">{agent.role}</div>
              <div className="font-mono text-[10px] text-ink-muted truncate">{agent.worktree}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
