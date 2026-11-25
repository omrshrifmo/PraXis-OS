import { useCallback, useEffect, useState } from 'react';
import { Cpu, Pause, Play, RefreshCw, Square } from 'lucide-react';
import { BrandMark } from '../BrandMark';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface SwarmGenome {
  index: number;
  id: string;
  role: string;
  description: string;
  ram_cap_mb: number;
  worktree: string;
  status: string;
  last_objective: string;
}

export function AgentSwarmView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [genomes, setGenomes] = useState<SwarmGenome[]>([]);
  const [objective, setObjective] = useState('Verify 12-Gate Proof-of-Done invariants');

  const loadGenomes = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/swarm/genomes');
      if (resp.ok) {
        const data = (await resp.json()) as { genomes?: SwarmGenome[] };
        setGenomes(data.genomes ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadGenomes();
  }, [loadGenomes]);

  async function actGenome(id: string, action: 'dispatch' | 'pause' | 'kill') {
    const resp = await fetch(`/api/v4/swarm/${encodeURIComponent(id)}/${action}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ objective }),
    });
    if (resp.ok) {
      await loadGenomes();
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <BrandMark size={24} className="shrink-0 text-ink-primary" />
          <div>
            <h1 className="font-display-header text-2xl text-ink-primary">{t('swarm_heading')}</h1>
            <p className="text-xs text-ink-secondary mt-0.5">64 MB cgroup isolated worktree subagents</p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => void loadGenomes()}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
        >
          <RefreshCw size={13} className="text-primary" />
          <span>Refresh</span>
        </button>
      </div>

      <div className="flex items-center gap-2">
        <input
          type="text"
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          placeholder="Shared dispatch objective..."
          className="flex-1 px-3 py-2 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3" dir="ltr">
        {genomes.map((g) => (
          <article key={g.id} className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col justify-between gap-3">
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 font-mono text-xs font-semibold text-ink-primary">
                  <Cpu size={14} className="text-primary" />
                  <span>{g.id}</span>
                </span>
                <span className="px-2 py-0.5 rounded-full bg-primary-soft text-primary font-mono text-[10px]">
                  {g.status} · {g.ram_cap_mb}MB
                </span>
              </div>
              <div className="text-xs font-medium text-ink-secondary mt-1.5">{g.role}</div>
              <p className="text-[11px] text-ink-muted mt-1 line-clamp-2">{g.description}</p>
              <div className="font-mono text-[10px] text-ink-muted truncate mt-2">{g.worktree}</div>
            </div>

            <div className="flex items-center gap-1.5 pt-2 border-t border-border-subtle">
              <button
                type="button"
                onClick={() => void actGenome(g.id, 'dispatch')}
                className="flex-1 inline-flex items-center justify-center gap-1 px-2 py-1 rounded bg-primary text-on-primary text-[11px] font-medium"
              >
                <Play size={11} />
                <span>Dispatch</span>
              </button>
              <button
                type="button"
                onClick={() => void actGenome(g.id, 'pause')}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-surface-3 text-ink-primary text-[11px]"
              >
                <Pause size={11} />
                <span>Pause</span>
              </button>
              <button
                type="button"
                onClick={() => void actGenome(g.id, 'kill')}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-danger-bg text-danger text-[11px]"
              >
                <Square size={11} />
                <span>Kill</span>
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
