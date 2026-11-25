import { useCallback, useEffect, useState } from 'react';
import { FolderGit2, KeyRound, Plug, Plus, Search, Sparkles, Trash2, Webhook } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface EcoItem {
  id: string;
  category: string;
  name: string;
  enabled: boolean;
  status: string;
  config: Record<string, unknown>;
}

interface GitHubRepo {
  full_name: string;
  private: boolean;
  html_url: string;
  language: string;
}

interface HFModel {
  id: string;
  downloads: number;
  est_ram_gb: number;
  fits_hardware: boolean;
  recommendation: string;
}

const ENDPOINTS = {
  mcps: '/api/v4/mcps',
  acps: '/api/v4/acps',
  webhooks: '/api/v4/webhooks',
  plugins: '/api/v4/plugins',
} as const;

type EcoTab = keyof typeof ENDPOINTS;
type HubTab = 'github' | 'huggingface' | EcoTab;

export function IntegrationsHubView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<HubTab>('github');
  const [items, setItems] = useState<EcoItem[]>([]);
  const [name, setName] = useState('');
  const [target, setTarget] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  // GitHub state
  const [ghAuth, setGhAuth] = useState<{ authenticated?: boolean; user?: { login?: string }; source?: string }>({});
  const [ghToken, setGhToken] = useState('');
  const [ghDevice, setGhDevice] = useState<{ user_code?: string; verification_uri?: string; device_code?: string } | null>(null);
  const [ghRepos, setGhRepos] = useState<GitHubRepo[]>([]);

  // Hugging Face state
  const [hfAuth, setHfAuth] = useState<{ authenticated?: boolean; user?: { name?: string }; cache_size_mb?: number }>({});
  const [hfToken, setHfToken] = useState('');
  const [hfQuery, setHfQuery] = useState('qwen2.5-coder gguf');
  const [hfModels, setHfModels] = useState<HFModel[]>([]);
  const [hfBudgetGb, setHfBudgetGb] = useState<number>(0);

  const loadEcoItems = useCallback(async (eco: EcoTab) => {
    try {
      const resp = await fetch(ENDPOINTS[eco]);
      if (resp.ok) {
        const data = (await resp.json()) as { items?: EcoItem[] };
        setItems(data.items ?? []);
      }
    } catch {
      // Offline fallback
    }
  }, []);

  const loadGitHub = useCallback(async () => {
    try {
      const sResp = await fetch('/api/v4/github/status');
      if (sResp.ok) {
        const sData = (await sResp.json()) as { authenticated?: boolean; user?: { login?: string }; source?: string };
        setGhAuth(sData);
        if (sData.authenticated) {
          const rResp = await fetch('/api/v4/github/repos');
          if (rResp.ok) {
            const rData = (await rResp.json()) as { repos?: GitHubRepo[] };
            setGhRepos(rData.repos ?? []);
          }
        }
      }
    } catch {
      // Offline fallback
    }
  }, []);

  const loadHuggingFace = useCallback(async () => {
    try {
      const [sResp, mResp] = await Promise.all([
        fetch('/api/v4/huggingface/status'),
        fetch(`/api/v4/huggingface/models/search?q=${encodeURIComponent(hfQuery)}`),
      ]);
      if (sResp.ok) {
        const sData = (await sResp.json()) as { authenticated?: boolean; user?: { name?: string }; cache_size_mb?: number };
        setHfAuth(sData);
      }
      if (mResp.ok) {
        const mData = (await mResp.json()) as { models?: HFModel[]; budget_gb?: number };
        setHfModels(mData.models ?? []);
        setHfBudgetGb(mData.budget_gb ?? 0);
      }
    } catch {
      // Offline fallback
    }
  }, [hfQuery]);

  useEffect(() => {
    if (tab === 'github') void loadGitHub();
    else if (tab === 'huggingface') void loadHuggingFace();
    else void loadEcoItems(tab);
  }, [tab, loadGitHub, loadHuggingFace, loadEcoItems]);

  async function saveItem(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim() || tab === 'github' || tab === 'huggingface') return;
    const resp = await fetch(ENDPOINTS[tab], {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: name.trim(), target: target.trim(), enabled: true }),
    });
    if (resp.ok) {
      setName('');
      setTarget('');
      await loadEcoItems(tab);
    }
  }

  async function toggleItem(item: EcoItem) {
    if (tab === 'github' || tab === 'huggingface') return;
    await fetch(`${ENDPOINTS[tab]}/${encodeURIComponent(item.id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enabled: !item.enabled }),
    });
    await loadEcoItems(tab);
  }

  async function deleteItem(id: string) {
    if (tab === 'github' || tab === 'huggingface') return;
    await fetch(`${ENDPOINTS[tab]}/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadEcoItems(tab);
  }

  async function testWebhook(id: string) {
    const resp = await fetch(`/api/v4/webhooks/${encodeURIComponent(id)}/test`, { method: 'POST', body: '{}' });
    const data = (await resp.json()) as { ok?: boolean; status_code?: number };
    setStatusMsg(data.ok ? `Webhook delivered (HTTP ${data.status_code})` : 'Webhook delivery failed');
  }

  async function startGhDevice() {
    const resp = await fetch('/api/v4/github/auth/device', { method: 'POST', body: '{}' });
    const data = await resp.json();
    if (data.ok) setGhDevice(data);
    else setStatusMsg(data.error || 'Device flow failed');
  }

  async function pollGhDevice() {
    if (!ghDevice?.device_code) return;
    const resp = await fetch('/api/v4/github/auth/poll', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ device_code: ghDevice.device_code }),
    });
    const data = await resp.json();
    if (data.authenticated) {
      setGhDevice(null);
      setStatusMsg('GitHub signed in via OAuth Device Flow.');
      await loadGitHub();
    } else {
      setStatusMsg(data.error || 'Waiting for authorization...');
    }
  }

  async function saveGhPat() {
    const resp = await fetch('/api/v4/github/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: ghToken }),
    });
    const data = await resp.json();
    setStatusMsg(data.ok ? `GitHub connected as ${data.login}` : data.error || 'Failed');
    setGhToken('');
    await loadGitHub();
  }

  async function cloneRepo(fullName: string) {
    const resp = await fetch('/api/v4/github/repos/clone', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ repo: fullName }),
    });
    const data = await resp.json();
    setStatusMsg(data.ok ? `Cloned to ${data.path}` : data.error || 'Clone failed');
  }

  async function saveHfToken() {
    const resp = await fetch('/api/v4/huggingface/auth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: hfToken }),
    });
    const data = await resp.json();
    setStatusMsg(data.ok ? `Hugging Face connected as ${data.name}` : data.error || 'Failed');
    setHfToken('');
    await loadHuggingFace();
  }

  async function pullHfModel(modelId: string) {
    const resp = await fetch('/api/v4/huggingface/models/pull', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model_id: modelId }),
    });
    const data = await resp.json();
    setStatusMsg(data.ok ? `Model ready via ${data.backend}: ${modelId}` : data.error || 'Pull failed');
  }

  const tabs: { id: HubTab; label: string }[] = [
    { id: 'github', label: 'GitHub' },
    { id: 'huggingface', label: 'Hugging Face' },
    { id: 'mcps', label: 'MCP Servers' },
    { id: 'acps', label: 'ACP Bridges' },
    { id: 'webhooks', label: 'Webhooks' },
    { id: 'plugins', label: 'Plugins' },
  ];

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Plug size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('integrations_heading')}</h1>
        </div>
        <div className="flex flex-wrap gap-1 bg-surface-2 p-1 rounded-lg border border-border-subtle">
          {tabs.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`px-3 py-1 rounded text-xs font-medium ${
                tab === item.id ? 'bg-primary-soft text-primary' : 'text-ink-muted hover:text-ink-primary'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {statusMsg && (
        <div dir="ltr" className="px-3 py-2 rounded bg-surface-2 border border-primary/40 font-mono text-xs text-primary">
          {statusMsg}
        </div>
      )}

      {tab === 'github' && (
        <div className="flex flex-col gap-4">
          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FolderGit2 size={18} className="text-primary" />
                <span className="font-medium text-sm text-ink-primary">
                  {ghAuth.authenticated ? `Signed in as @${ghAuth.user?.login} (${ghAuth.source})` : 'Connect GitHub'}
                </span>
              </div>
              <button
                type="button"
                onClick={() => void startGhDevice()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                1-Click Device Login
              </button>
            </div>
            {ghDevice && (
              <div dir="ltr" className="p-3 rounded bg-surface-1 border border-primary/40 font-mono text-xs flex flex-wrap items-center justify-between gap-2">
                <span>
                  Code: <strong>{ghDevice.user_code}</strong> · Open {ghDevice.verification_uri}
                </span>
                <button
                  type="button"
                  onClick={() => void pollGhDevice()}
                  className="px-3 py-1 rounded bg-success text-on-primary text-xs"
                >
                  Verify Login
                </button>
              </div>
            )}
            <div className="flex gap-2">
              <input
                type="password"
                value={ghToken}
                onChange={(e) => setGhToken(e.target.value)}
                placeholder="Or paste fine-grained GitHub PAT (stored in OS Keyring)..."
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void saveGhPat()}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-primary"
              >
                <KeyRound size={12} />
                <span>Save Key</span>
              </button>
            </div>
          </section>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {ghRepos.map((repo) => (
              <div key={repo.full_name} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
                <div className="font-medium text-sm text-ink-primary truncate" dir="ltr">
                  {repo.full_name}
                </div>
                <div className="font-mono text-[11px] text-ink-muted" dir="ltr">
                  {repo.private ? 'Private' : 'Public'} · {repo.language || 'Mixed'}
                </div>
                <button
                  type="button"
                  onClick={() => void cloneRepo(repo.full_name)}
                  className="self-start px-3 py-1 rounded bg-surface-3 text-xs text-ink-primary hover:text-primary"
                >
                  Clone to Workspace
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'huggingface' && (
        <div className="flex flex-col gap-4">
          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Sparkles size={18} className="text-primary" />
                <span className="font-medium text-sm text-ink-primary">
                  {hfAuth.authenticated
                    ? `Signed in as ${hfAuth.user?.name} · Cache ${hfAuth.cache_size_mb ?? 0} MB`
                    : 'Connect Hugging Face (OS Keyring)'}
                </span>
              </div>
              {hfBudgetGb > 0 && (
                <span dir="ltr" className="font-mono text-xs text-success">
                  Hardware Budget: {hfBudgetGb} GB
                </span>
              )}
            </div>
            <div className="flex gap-2">
              <input
                type="password"
                value={hfToken}
                onChange={(e) => setHfToken(e.target.value)}
                placeholder="Paste Hugging Face Access Token (hf_...)..."
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void saveHfToken()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                Save Token
              </button>
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                dir="ltr"
                value={hfQuery}
                onChange={(e) => setHfQuery(e.target.value)}
                placeholder="Search GGUF / ONNX models..."
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void loadHuggingFace()}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-primary"
              >
                <Search size={12} />
                <span>Recommend</span>
              </button>
            </div>
          </section>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {hfModels.map((m) => (
              <div key={m.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
                <div className="font-mono text-xs font-medium text-ink-primary truncate" dir="ltr">
                  {m.id}
                </div>
                <div dir="ltr" className="flex items-center justify-between font-mono text-[11px]">
                  <span className="text-ink-muted">~{m.est_ram_gb} GB RAM</span>
                  <span className={m.fits_hardware ? 'text-success' : 'text-warning'}>
                    {m.fits_hardware ? 'FITS PC' : 'CLOUD RECOMMENDED'}
                  </span>
                </div>
                <div className="text-[11px] text-ink-secondary">{m.recommendation}</div>
                <button
                  type="button"
                  onClick={() => void pullHfModel(m.id)}
                  className="self-start px-3 py-1 rounded bg-surface-3 text-xs text-ink-primary hover:text-primary"
                >
                  Pull / Cache Model
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab !== 'github' && tab !== 'huggingface' && (
        <>
          <form onSubmit={(e) => void saveItem(e)} className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-wrap gap-2">
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder={`Register ${tab.slice(0, -1).toUpperCase()} name...`}
              className="flex-1 min-w-[160px] px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <input
              type="text"
              dir="ltr"
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              placeholder="Command, ACP socket, or Webhook URL..."
              className="flex-1 min-w-[220px] px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            />
            <button type="submit" className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium">
              <Plus size={13} />
              <span>Add</span>
            </button>
          </form>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {items.map((item) => (
              <div key={item.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-medium text-ink-primary">{item.name}</span>
                  <div className="flex items-center gap-1.5">
                    {tab === 'webhooks' && (
                      <button
                        type="button"
                        onClick={() => void testWebhook(item.id)}
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-surface-3 font-mono text-[10px] text-primary"
                      >
                        <Webhook size={11} />
                        Test
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => void toggleItem(item)}
                      className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                        item.enabled ? 'bg-success-bg text-success' : 'bg-surface-3 text-ink-muted'
                      }`}
                    >
                      {item.enabled ? 'ON' : 'OFF'}
                    </button>
                    <button
                      type="button"
                      onClick={() => void deleteItem(item.id)}
                      className="p-1 rounded text-ink-muted hover:text-danger"
                      aria-label={`Delete ${item.name}`}
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                </div>
                <div className="font-mono text-[11px] text-ink-muted truncate" dir="ltr">
                  {String(item.config?.target || item.config?.url || item.config?.command || item.id)}
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
