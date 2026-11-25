import { useCallback, useEffect, useState } from 'react';
import { Brain, Play } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface MindEngine {
  id: string;
  name: string;
  tier: string;
  available: boolean;
  latency_ms?: number;
  notes?: string;
}

export function MindComputeView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [engines, setEngines] = useState<MindEngine[]>([]);
  const [selectedId, setSelectedId] = useState('z3_smt');
  const [workers, setWorkers] = useState(4);
  const [queryText, setQueryText] = useState('verify gate invariants');
  const [result, setResult] = useState<string>('');
  const [running, setRunning] = useState(false);

  const loadEngines = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/mind/engines');
      if (resp.ok) {
        const data = (await resp.json()) as { engines?: MindEngine[] };
        setEngines(data.engines ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadEngines();
  }, [loadEngines]);

  async function runEngine(engineId: string) {
    setSelectedId(engineId);
    setRunning(true);
    try {
      const resp = await fetch('/api/v4/mind/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ engine_id: engineId, workers, query: queryText }),
      });
      const data = await resp.json();
      setResult(JSON.stringify(data, null, 2));
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Brain size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('nav_mind')}</h1>
        </div>
        <div className="flex items-center gap-2">
          <label className="text-xs text-ink-muted font-mono">
            Workers:
            <input
              type="number"
              min={1}
              max={16}
              value={workers}
              onChange={(e) => setWorkers(Number(e.target.value) || 4)}
              className="ms-2 w-16 px-2 py-1 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
            />
          </label>
          <input
            type="text"
            value={queryText}
            onChange={(e) => setQueryText(e.target.value)}
            placeholder="Query or constraint probe"
            className="px-3 py-1 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {engines.map((eng) => (
          <article
            key={eng.id}
            className={`p-4 rounded-lg bg-surface-2 border flex flex-col gap-2 ${
              selectedId === eng.id ? 'border-primary' : 'border-border-subtle'
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="font-medium text-sm text-ink-primary">{eng.name}</span>
              <span
                dir="ltr"
                className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                  eng.available ? 'bg-success-bg text-success' : 'bg-surface-3 text-ink-muted'
                }`}
              >
                {eng.available ? 'READY' : 'FALLBACK'}
              </span>
            </div>
            <div dir="ltr" className="font-mono text-[11px] text-ink-muted">
              id={eng.id} · tier={eng.tier}
            </div>
            {eng.notes && <p className="text-xs text-ink-secondary">{eng.notes}</p>}
            <button
              type="button"
              disabled={running}
              onClick={() => void runEngine(eng.id)}
              className="mt-auto flex items-center justify-center gap-1.5 py-1.5 rounded bg-primary text-on-primary text-xs font-medium disabled:opacity-50"
            >
              <Play size={12} />
              <span>Run Benchmark / Probe</span>
            </button>
          </article>
        ))}
      </div>

      {result && (
        <pre
          dir="ltr"
          className="p-4 rounded-lg bg-surface-2 border border-border-subtle font-mono text-xs text-success overflow-x-auto"
        >
          {result}
        </pre>
      )}
    </div>
  );
}
