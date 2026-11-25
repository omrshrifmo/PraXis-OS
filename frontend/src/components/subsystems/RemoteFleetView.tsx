import { useCallback, useEffect, useState } from 'react';
import { Activity, Plus, QrCode, Radio, Trash2 } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface RemoteNode {
  id: string;
  name: string;
  kind?: string;
  enabled?: boolean;
  config_json?: string;
  config?: Record<string, unknown>;
}

export function RemoteFleetView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [nodes, setNodes] = useState<RemoteNode[]>([]);
  const [nodeName, setNodeName] = useState('');
  const [nodeHost, setNodeHost] = useState('100.64.0.10');
  const [nodeKind, setNodeKind] = useState('tailscale');
  const [pingResult, setPingResult] = useState('');
  const [pairCode, setPairCode] = useState('');

  const loadNodes = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/remote/nodes');
      if (resp.ok) {
        const data = (await resp.json()) as { items?: RemoteNode[]; nodes?: RemoteNode[] };
        setNodes(data.items ?? data.nodes ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadNodes();
  }, [loadNodes]);

  async function addNode() {
    if (!nodeName.trim()) return;
    await fetch('/api/v4/remote/nodes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: nodeName.trim(),
        kind: nodeKind,
        enabled: true,
        config: { host: nodeHost.trim() },
      }),
    });
    setNodeName('');
    await loadNodes();
  }

  async function pingNode(id: string) {
    const resp = await fetch(`/api/v4/remote/nodes/${encodeURIComponent(id)}/ping`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
    const data = await resp.json();
    setPingResult(JSON.stringify(data, null, 2));
  }

  async function deleteNode(id: string) {
    await fetch(`/api/v4/remote/nodes/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadNodes();
  }

  async function createPairPin() {
    const resp = await fetch('/api/pair/create', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    if (resp.ok) {
      const data = (await resp.json()) as { pin?: string; code?: string };
      setPairCode(data.pin ?? data.code ?? JSON.stringify(data));
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Radio size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('nav_remote')}</h1>
        </div>
        <button
          type="button"
          onClick={() => void createPairPin()}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
        >
          <QrCode size={14} />
          <span>Generate 15s Pair PIN</span>
        </button>
      </div>

      {pairCode && (
        <div dir="ltr" className="p-3 rounded-lg bg-success-bg border border-success text-success font-mono text-xs">
          Active Pairing Token: {pairCode}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8 flex flex-col gap-3">
          {nodes.map((node) => {
            const cfg = node.config ?? (node.config_json ? JSON.parse(node.config_json) : {});
            return (
              <div
                key={node.id}
                className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex items-center justify-between gap-2"
              >
                <div>
                  <div className="font-medium text-sm text-ink-primary">{node.name}</div>
                  <div dir="ltr" className="font-mono text-[11px] text-ink-muted">
                    {node.kind ?? 'lan'} · {String((cfg as { host?: string }).host ?? 'localhost')}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => void pingNode(node.id)}
                    className="flex items-center gap-1 px-2.5 py-1 rounded bg-surface-3 text-xs text-ink-primary"
                  >
                    <Activity size={12} />
                    <span>Ping</span>
                  </button>
                  <button
                    type="button"
                    aria-label={`Delete node ${node.name}`}
                    onClick={() => void deleteNode(node.id)}
                    className="p-1 text-ink-muted hover:text-danger"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
            );
          })}
          {pingResult && (
            <pre dir="ltr" className="p-3 rounded-lg bg-surface-2 border border-border-subtle font-mono text-xs text-success">
              {pingResult}
            </pre>
          )}
        </div>

        <section className="lg:col-span-4 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <span className="font-mono text-xs uppercase text-ink-muted">Register Fleet Node</span>
          <select
            value={nodeKind}
            onChange={(e) => setNodeKind(e.target.value)}
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          >
            <option value="tailscale">Tailscale Peer</option>
            <option value="ssh">SSH Node</option>
            <option value="lan">LAN Node</option>
            <option value="mobile">Android Mobile</option>
          </select>
          <input
            type="text"
            value={nodeName}
            onChange={(e) => setNodeName(e.target.value)}
            placeholder="Node name (e.g. gpu-box)"
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
          <input
            type="text"
            dir="ltr"
            value={nodeHost}
            onChange={(e) => setNodeHost(e.target.value)}
            placeholder="Host / IP / Tailscale DNS"
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-sm text-ink-primary"
          />
          <button
            type="button"
            onClick={() => void addNode()}
            className="flex items-center justify-center gap-1.5 py-2 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Plus size={14} />
            <span>Add Fleet Node</span>
          </button>
        </section>
      </div>
    </div>
  );
}
