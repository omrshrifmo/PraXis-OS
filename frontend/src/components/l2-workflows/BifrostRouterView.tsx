import { useCallback, useEffect, useState } from 'react';
import { Cloud, Cpu, Globe, Plus, RefreshCw, Server, Trash2, Zap } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface CloudProvider {
  id: string;
  name: string;
  env_key: string;
  endpoint: string;
  model: string;
  category: string;
  configured: boolean;
  source: string;
  status: string;
}

interface WebChatItem {
  id: string;
  name: string;
  url: string;
  session_active: boolean;
  open_tabs: number;
  status: string;
}

interface LocalServer {
  id: string;
  name: string;
  port: number;
  installed: boolean;
  online: boolean;
  models: string[];
  status: string;
}

interface MindEngine {
  id: string;
  name: string;
  domain: string;
  latency_budget_ms: number;
  status: string;
}

export function BifrostRouterView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'cloud' | 'webchats' | 'local' | 'tier0'>('cloud');
  const [providers, setProviders] = useState<CloudProvider[]>([]);
  const [webchats, setWebchats] = useState<WebChatItem[]>([]);
  const [cdpOnline, setCdpOnline] = useState(false);
  const [localServers, setLocalServers] = useState<LocalServer[]>([]);
  const [engines, setEngines] = useState<MindEngine[]>([]);
  const [testResult, setTestResult] = useState<string>('');
  const [newName, setNewName] = useState('');
  const [newEndpoint, setNewEndpoint] = useState('');
  const [newModel, setNewModel] = useState('');
  const [ollamaPull, setOllamaPull] = useState('qwen2.5-coder:1.5b');

  const loadAll = useCallback(async () => {
    try {
      const [pR, wR, lR, mR] = await Promise.all([
        fetch('/api/v4/bifrost/providers'),
        fetch('/api/v4/bifrost/webchats'),
        fetch('/api/v4/bifrost/local'),
        fetch('/api/v4/mind/engines'),
      ]);
      if (pR.ok) {
        const pd = (await pR.json()) as { providers?: CloudProvider[] };
        setProviders(pd.providers ?? []);
      }
      if (wR.ok) {
        const wd = (await wR.json()) as { cdp_online?: boolean; webchats?: WebChatItem[] };
        setCdpOnline(Boolean(wd.cdp_online));
        setWebchats(wd.webchats ?? []);
      }
      if (lR.ok) {
        const ld = (await lR.json()) as { servers?: LocalServer[] };
        setLocalServers(ld.servers ?? []);
      }
      if (mR.ok) {
        const md = (await mR.json()) as { engines?: MindEngine[] };
        setEngines(md.engines ?? []);
      }
    } catch {
      // Offline fallback
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  async function addProvider(e: React.FormEvent) {
    e.preventDefault();
    if (!newName.trim() || !newEndpoint.trim()) return;
    const resp = await fetch('/api/v4/bifrost/providers', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: newName.trim(),
        endpoint: newEndpoint.trim(),
        model: newModel.trim() || 'gpt-4o-mini',
        category: 'custom',
      }),
    });
    if (resp.ok) {
      setNewName('');
      setNewEndpoint('');
      setNewModel('');
      await loadAll();
    }
  }

  async function testProvider(id: string) {
    const resp = await fetch(`/api/v4/bifrost/providers/${encodeURIComponent(id)}/test`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
    if (resp.ok) {
      const data = (await resp.json()) as { status?: string; latency_ms?: number };
      setTestResult(`${id}: ${data.status ?? 'OK'} (${data.latency_ms ?? 0}ms)`);
    }
  }

  async function deleteProvider(id: string) {
    const resp = await fetch(`/api/v4/bifrost/providers/${encodeURIComponent(id)}`, { method: 'DELETE' });
    if (resp.ok) await loadAll();
  }

  async function launchCdp() {
    const resp = await fetch('/api/v4/bifrost/webchats/cdp/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
    if (resp.ok) await loadAll();
  }

  async function probeWebchat(id: string) {
    const resp = await fetch(`/api/v4/bifrost/webchats/${encodeURIComponent(id)}/probe`, { method: 'POST', body: '{}' });
    if (resp.ok) {
      const data = (await resp.json()) as { webchat?: WebChatItem };
      setTestResult(`${id}: ${data.webchat?.status ?? 'PROBED'}`);
    }
  }

  async function pullOllama() {
    const resp = await fetch('/api/v4/bifrost/local/ollama/pull', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: ollamaPull }),
    });
    if (resp.ok) {
      const data = (await resp.json()) as { ok?: boolean; error?: string };
      setTestResult(data.ok ? `Pulled ${ollamaPull}` : data.error ?? 'Pull finished');
      await loadAll();
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Zap size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('bifrost_heading')}</h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center bg-surface-2 p-1 rounded border border-border-subtle">
            {(
              [
                ['cloud', 'bifrost_tab_cloud'],
                ['webchats', 'bifrost_tab_webchats'],
                ['local', 'bifrost_tab_local'],
                ['tier0', 'bifrost_tab_tier0'],
              ] as const
            ).map(([id, key]) => (
              <button
                key={id}
                type="button"
                onClick={() => setTab(id)}
                className={`px-3 py-1 rounded text-xs font-medium ${tab === id ? 'bg-primary text-on-primary' : 'text-ink-secondary'}`}
              >
                {t(key)}
              </button>
            ))}
          </div>
          <button
            type="button"
            onClick={() => void loadAll()}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
          >
            <RefreshCw size={13} className="text-primary" />
            <span>Scan</span>
          </button>
        </div>
      </div>

      {testResult && (
        <div className="p-2.5 rounded bg-surface-2 border border-primary/40 font-mono text-xs text-primary" dir="ltr">
          {testResult}
        </div>
      )}

      {tab === 'cloud' && (
        <div className="flex flex-col gap-4" dir="ltr">
          <form onSubmit={(e) => void addProvider(e)} className="grid grid-cols-1 sm:grid-cols-4 gap-2 p-3 rounded-lg bg-surface-2 border border-border-subtle">
            <input
              type="text"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Custom Provider Name"
              className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <input
              type="url"
              value={newEndpoint}
              onChange={(e) => setNewEndpoint(e.target.value)}
              placeholder="https://api.example.com/v1/models"
              className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            />
            <input
              type="text"
              value={newModel}
              onChange={(e) => setNewModel(e.target.value)}
              placeholder="Model ID"
              className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            />
            <button type="submit" className="inline-flex items-center justify-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium">
              <Plus size={13} />
              <span>Add Custom API</span>
            </button>
          </form>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
            {providers.map((p) => (
              <div key={p.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col justify-between gap-2.5">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink-primary">
                      <Cloud size={13} className="text-primary" />
                      {p.name}
                    </span>
                    <span className={`font-mono text-[10px] ${p.configured ? 'text-success' : 'text-ink-muted'}`}>{p.status}</span>
                  </div>
                  <div className="font-mono text-[11px] text-ink-muted truncate mt-1">{p.model}</div>
                  <div className="font-mono text-[10px] text-ink-muted mt-0.5">{p.env_key}</div>
                </div>
                <div className="flex items-center gap-1.5 pt-2 border-t border-border-subtle">
                  <button
                    type="button"
                    onClick={() => void testProvider(p.id)}
                    className="flex-1 px-2.5 py-1 rounded bg-surface-3 text-[11px] text-ink-primary hover:text-primary"
                  >
                    {t('action_test')}
                  </button>
                  {p.source === 'custom' && (
                    <button
                      type="button"
                      onClick={() => void deleteProvider(p.id)}
                      className="p-1 rounded bg-danger-bg text-danger"
                      aria-label={`Delete ${p.id}`}
                    >
                      <Trash2 size={12} />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'webchats' && (
        <div className="flex flex-col gap-4" dir="ltr">
          <div className="flex items-center justify-between p-3 rounded-lg bg-surface-2 border border-border-subtle">
            <div className="font-mono text-xs text-ink-primary">
              Chrome CDP :9222 — {cdpOnline ? 'ONLINE' : 'OFFLINE'}
            </div>
            <button
              type="button"
              onClick={() => void launchCdp()}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
            >
              <Globe size={13} />
              <span>Launch CDP Browser</span>
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {webchats.map((w) => (
              <div key={w.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col justify-between gap-2">
                <div>
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-ink-primary">{w.name}</span>
                    <span className={`font-mono text-[10px] ${w.session_active ? 'text-success' : 'text-ink-muted'}`}>{w.status}</span>
                  </div>
                  <div className="font-mono text-[10px] text-ink-muted truncate mt-1">{w.url}</div>
                </div>
                <button
                  type="button"
                  onClick={() => void probeWebchat(w.id)}
                  className="px-2.5 py-1 rounded bg-surface-3 text-[11px] text-ink-primary"
                >
                  Probe Session
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'local' && (
        <div className="flex flex-col gap-4" dir="ltr">
          <div className="flex items-center gap-2 p-3 rounded-lg bg-surface-2 border border-border-subtle">
            <input
              type="text"
              value={ollamaPull}
              onChange={(e) => setOllamaPull(e.target.value)}
              className="flex-1 px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <button
              type="button"
              onClick={() => void pullOllama()}
              className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
            >
              Pull Ollama Model
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {localServers.map((s) => (
              <div key={s.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink-primary">
                    <Server size={13} className="text-primary" />
                    {s.name} (:{s.port})
                  </span>
                  <span className={`font-mono text-[10px] ${s.online ? 'text-success' : 'text-ink-muted'}`}>{s.status}</span>
                </div>
                <div className="font-mono text-[11px] text-ink-muted">
                  {(s.models ?? []).length > 0 ? (s.models ?? []).slice(0, 4).join(', ') : 'No models active'}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'tier0' && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3" dir="ltr">
          {engines.map((eng) => (
            <div key={eng.id} className="p-4 rounded-lg bg-surface-2 border border-border-subtle">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink-primary">
                  <Cpu size={13} className="text-primary" />
                  {eng.name}
                </span>
                <span className="font-mono text-[10px] text-success">{eng.status}</span>
              </div>
              <div className="text-[11px] text-ink-secondary mt-1">{eng.domain}</div>
              <div className="font-mono text-[10px] text-ink-muted mt-1">Budget: &le; {eng.latency_budget_ms} ms</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
