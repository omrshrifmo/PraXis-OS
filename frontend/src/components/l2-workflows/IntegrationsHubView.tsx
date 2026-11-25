import { useCallback, useEffect, useState } from 'react';
import { Plug, Plus, Trash2, Webhook } from 'lucide-react';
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

const ENDPOINTS = {
  mcps: '/api/v4/mcps',
  acps: '/api/v4/acps',
  webhooks: '/api/v4/webhooks',
  plugins: '/api/v4/plugins',
} as const;

export function IntegrationsHubView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'mcps' | 'acps' | 'webhooks' | 'plugins'>('mcps');
  const [items, setItems] = useState<EcoItem[]>([]);
  const [name, setName] = useState('');
  const [target, setTarget] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  const loadItems = useCallback(async () => {
    try {
      const resp = await fetch(ENDPOINTS[tab]);
      if (resp.ok) {
        const data = (await resp.json()) as { items?: EcoItem[] };
        setItems(data.items ?? []);
      }
    } catch {
      // Offline fallback
    }
  }, [tab]);

  useEffect(() => {
    void loadItems();
  }, [loadItems]);

  async function saveItem(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    const resp = await fetch(ENDPOINTS[tab], {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: name.trim(), target: target.trim(), enabled: true }),
    });
    if (resp.ok) {
      setName('');
      setTarget('');
      await loadItems();
    }
  }

  async function toggleEnabled(item: EcoItem) {
    const resp = await fetch(`${ENDPOINTS[tab]}/${encodeURIComponent(item.id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enabled: !item.enabled }),
    });
    if (resp.ok) await loadItems();
  }

  async function deleteItem(id: string) {
    const resp = await fetch(`${ENDPOINTS[tab]}/${encodeURIComponent(id)}`, { method: 'DELETE' });
    if (resp.ok) await loadItems();
  }

  async function testWebhook(id: string) {
    const resp = await fetch(`/api/v4/webhooks/${encodeURIComponent(id)}/test`, { method: 'POST', body: '{}' });
    if (resp.ok) {
      const data = (await resp.json()) as { hmac_sha256?: string };
      setStatusMsg(`HMAC-SHA256 verified: ${String(data.hmac_sha256 || '').slice(0, 16)}...`);
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Plug size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('integrations_heading')}</h1>
        </div>
        <div className="flex items-center bg-surface-2 p-1 rounded border border-border-subtle" dir="ltr">
          {(['mcps', 'acps', 'webhooks', 'plugins'] as const).map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => setTab(k)}
              className={`px-3 py-1 rounded font-mono text-xs uppercase ${tab === k ? 'bg-primary text-on-primary' : 'text-ink-secondary'}`}
            >
              {k}
            </button>
          ))}
        </div>
      </div>

      {statusMsg && (
        <div className="p-2.5 rounded bg-surface-2 border border-success/40 font-mono text-xs text-success" dir="ltr">
          {statusMsg}
        </div>
      )}

      <form onSubmit={(e) => void saveItem(e)} className="grid grid-cols-1 sm:grid-cols-3 gap-2 p-3 rounded-lg bg-surface-2 border border-border-subtle" dir="ltr">
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder={`Register ${tab.slice(0, -1).toUpperCase()} name...`}
          className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
        />
        <input
          type="text"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          placeholder="Command, ACP socket, or Webhook URL..."
          className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
        />
        <button type="submit" className="inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium">
          <Plus size={13} />
          <span>{t('action_save')}</span>
        </button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3" dir="ltr">
        {items.map((item) => (
          <div key={item.id} className="p-3.5 rounded-lg bg-surface-2 border border-border-subtle flex items-center justify-between gap-3">
            <div className="min-w-0">
              <div className="text-xs font-semibold text-ink-primary truncate">{item.name}</div>
              <div className="font-mono text-[11px] text-ink-muted truncate">{String(item.config?.target || item.id)}</div>
            </div>
            <div className="flex items-center gap-1.5 shrink-0">
              {tab === 'webhooks' && (
                <button
                  type="button"
                  onClick={() => void testWebhook(item.id)}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded bg-surface-3 text-[11px] text-ink-primary"
                >
                  <Webhook size={11} />
                  <span>{t('action_test')}</span>
                </button>
              )}
              <button
                type="button"
                onClick={() => void toggleEnabled(item)}
                className={`px-2 py-1 rounded font-mono text-[10px] ${item.enabled ? 'bg-success-bg text-success' : 'bg-surface-3 text-ink-muted'}`}
              >
                {item.enabled ? 'ENABLED' : 'DISABLED'}
              </button>
              <button
                type="button"
                aria-label={`Delete ${item.id}`}
                onClick={() => void deleteItem(item.id)}
                className="p-1 rounded bg-danger-bg text-danger"
              >
                <Trash2 size={12} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
