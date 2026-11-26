import { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, RefreshCw, Search, Terminal } from 'lucide-react';
import { BrandMark } from '../BrandMark';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface PeerEngine {
  id: string;
  binary: string;
  check_cmd: string;
  invoke_cmd: string;
  worktree: string;
  description: string;
  status: 'Ready' | 'Idle';
  ready: boolean;
}

interface PeerEnginesPayload {
  total: number;
  ready: number;
  idle: number;
  worktree_root: string;
  engines: PeerEngine[];
}

export function PeerEnginesView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [data, setData] = useState<PeerEnginesPayload | null>(null);
  const [filter, setFilter] = useState<'all' | 'ready' | 'idle'>('all');
  const [query, setQuery] = useState('');

  const loadPeers = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/tools/peer-engines');
      if (resp.ok) {
        const json = (await resp.json()) as PeerEnginesPayload;
        setData(json);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadPeers();
  }, [loadPeers]);

  const engines = (data?.engines ?? []).filter((eng) => {
    if (filter === 'ready' && !eng.ready) return false;
    if (filter === 'idle' && eng.ready) return false;
    if (!query.trim()) return true;
    const q = query.trim().toLowerCase();
    return (
      eng.id.toLowerCase().includes(q) ||
      eng.description.toLowerCase().includes(q) ||
      eng.worktree.toLowerCase().includes(q)
    );
  });

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <BrandMark size={24} className="shrink-0 text-ink-primary" />
          <div>
            <h2 className="font-display-header text-2xl text-ink-primary">{t('l2_peers_heading')}</h2>
            <p className="text-xs text-ink-secondary mt-0.5">{t('l2_peers_subtitle')}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => void loadPeers()}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
        >
          <RefreshCw size={14} />
          <span>{t('l2_peers_sync_btn')}</span>
        </button>
      </div>

      {/* 4 KPI Summary Cards mirroring peer_engines/screen.png */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3" dir="ltr">
        <div className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="font-mono text-[10px] text-ink-muted uppercase">Registered Engines</div>
          <div className="font-display-header text-2xl text-ink-primary tabular-nums mt-1">{data?.total ?? 11}</div>
          <div className="text-[11px] text-success mt-0.5">Adapters Verified</div>
        </div>
        <div className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="font-mono text-[10px] text-ink-muted uppercase">Active / Ready</div>
          <div className="font-display-header text-2xl text-ink-primary tabular-nums mt-1">
            {data?.ready ?? 0} <span className="text-sm text-ink-muted">/ {data?.idle ?? 11} Idle</span>
          </div>
          <div className="flex items-center gap-1 text-[11px] text-success mt-0.5">
            <CheckCircle2 size={12} />
            <span>Worktree Ready</span>
          </div>
        </div>
        <div className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="font-mono text-[10px] text-ink-muted uppercase">Worktree Root</div>
          <div className="font-mono text-sm text-ink-primary truncate mt-1.5">
            {data?.worktree_root ?? '~/.cache/praxis/worktrees'}
          </div>
          <div className="text-[11px] text-ink-muted mt-0.5">Isolated git sandboxes</div>
        </div>
        <div className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="font-mono text-[10px] text-ink-muted uppercase">Dispatch SLA</div>
          <div className="font-display-header text-2xl text-primary tabular-nums mt-1">0ms idle RAM</div>
          <div className="text-[11px] text-ink-secondary mt-0.5">Hook-Enforced</div>
        </div>
      </div>

      {/* Filter Pills + Search */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-1.5" dir="ltr">
          {(['all', 'ready', 'idle'] as const).map((f) => (
            <button
              key={f}
              type="button"
              onClick={() => setFilter(f)}
              className={`px-3 py-1 rounded text-xs font-mono ${
                filter === f
                  ? 'bg-primary-soft border border-primary/40 text-primary'
                  : 'bg-surface-2 border border-border-subtle text-ink-secondary'
              }`}
            >
              {f.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="relative flex items-center w-full sm:w-72">
          <Search size={14} className="absolute start-3 text-ink-muted pointer-events-none" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter engines, commands, worktrees..."
            className="w-full ps-8 pe-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary focus:outline-none focus:border-primary"
          />
        </div>
      </div>

      {/* Peer Engines Table */}
      <div className="bg-surface-2 border border-border-subtle rounded-lg overflow-x-auto" dir="ltr">
        <table className="w-full text-xs">
          <thead className="bg-surface-1 border-b border-border-subtle font-mono text-[11px] text-ink-muted">
            <tr>
              <th className="text-start px-4 py-2.5">ENGINE ID</th>
              <th className="text-start px-4 py-2.5">STATUS</th>
              <th className="text-start px-4 py-2.5">INVOKE COMMAND</th>
              <th className="text-start px-4 py-2.5">WORKTREE PATH</th>
              <th className="text-end px-4 py-2.5">ROLE</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-subtle">
            {engines.map((eng) => (
              <tr key={eng.id} className="hover:bg-surface-3/40">
                <td className="px-4 py-2.5 font-mono font-semibold text-ink-primary flex items-center gap-2">
                  <Terminal size={13} className="text-primary shrink-0" />
                  <span>{eng.id}</span>
                </td>
                <td className="px-4 py-2.5">
                  <span
                    className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full font-mono text-[10px] ${
                      eng.ready ? 'bg-success-bg text-success' : 'bg-surface-3 text-ink-muted'
                    }`}
                  >
                    <span className={`w-1.5 h-1.5 rounded-full ${eng.ready ? 'bg-success' : 'bg-ink-muted'}`} />
                    {eng.status}
                  </span>
                </td>
                <td className="px-4 py-2.5 font-mono text-ink-secondary">{eng.invoke_cmd}</td>
                <td className="px-4 py-2.5 font-mono text-ink-muted">{eng.worktree}</td>
                <td className="px-4 py-2.5 text-end text-ink-secondary max-w-xs truncate">{eng.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
