import { useCallback, useEffect, useState } from 'react';
import { Download, RefreshCw, Search, ShieldCheck, Wrench } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import { aguiBus } from '../../types/bus';
import { PeerEnginesView } from './PeerEnginesView';

interface CatalogTool {
  id: string;
  name: string;
  slot_id: number;
  slot_code: string;
  domain: string;
  transport: string;
  binary: string;
  detected: boolean;
}

interface InstallPlan {
  tool_id: string;
  name: string;
  package_manager: string;
  command_str: string;
  rollback_str: string;
  risk_tier: string;
}

interface AdapterEntry {
  id: string;
  name: string;
  transport: string;
  detected: boolean;
  score: number;
}

interface CapabilitySlot {
  slot_id: number;
  code: string;
  domain: string;
  enforcement: string;
  mode: 'auto' | 'pin';
  active_adapter_id: string;
  active_adapter_name: string;
  detected_count: number;
  total_count: number;
  adapters: AdapterEntry[];
}

interface BifrostPayload {
  active_provider: string;
  failover_active: boolean;
  free_pool_ready: number;
  free_pool_total: number;
  routing_p50_ms: number;
  routing_p99_ms: number;
  within_budget: boolean;
  free_tiers: { id: string; name: string; model: string; status: string }[];
}

export function ToolHubView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'slots' | 'catalog' | 'peers' | 'bifrost'>('slots');
  const [slots, setSlots] = useState<CapabilitySlot[]>([]);
  const [bifrost, setBifrost] = useState<BifrostPayload | null>(null);
  const [catalog, setCatalog] = useState<CatalogTool[]>([]);
  const [catQuery, setCatQuery] = useState('');
  const [catFilter, setCatFilter] = useState<'all' | 'installed' | 'missing'>('all');
  const [installPlan, setInstallPlan] = useState<InstallPlan | null>(null);
  const [installLog, setInstallLog] = useState<string[]>([]);

  useEffect(() => {
    return aguiBus.on('tool:install_log', (evt) => {
      setInstallLog((prev) => [...prev.slice(-25), `[${evt.toolId}] ${evt.line}`]);
    });
  }, []);

  const loadAll = useCallback(async () => {
    try {
      const [sResp, bResp, cResp] = await Promise.all([
        fetch('/api/v4/tools/slots'),
        fetch('/api/v4/tools/bifrost'),
        fetch('/api/v4/tools/catalog'),
      ]);
      if (sResp.ok) {
        const sData = (await sResp.json()) as { slots?: CapabilitySlot[] };
        setSlots(sData.slots ?? []);
      }
      if (bResp.ok) {
        const bData = (await bResp.json()) as BifrostPayload;
        setBifrost(bData);
      }
      if (cResp.ok) {
        const cData = (await cResp.json()) as { tools?: CatalogTool[] };
        setCatalog(cData.tools ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  async function setSlotMode(slotId: number, mode: 'auto' | 'pin', adapterId: string) {
    const resp = await fetch(`/api/v4/tools/slots/${slotId}/mode`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode, adapter_id: adapterId }),
    });
    if (resp.ok) {
      await loadAll();
    }
  }

  async function requestPlan(toolId: string) {
    const resp = await fetch(`/api/v4/tools/${encodeURIComponent(toolId)}/install/plan`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
    if (resp.ok) {
      const data = (await resp.json()) as InstallPlan;
      setInstallPlan(data);
    }
  }

  async function runInstall(toolId: string) {
    setInstallLog((prev) => [...prev, `Starting safe install for ${toolId}...`]);
    const resp = await fetch(`/api/v4/tools/${encodeURIComponent(toolId)}/install`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ approved: true }),
    });
    if (resp.ok) {
      setInstallPlan(null);
      await loadAll();
    }
  }

  async function toggleEnforce(toolId: string) {
    await fetch(`/api/v4/tools/${encodeURIComponent(toolId)}/enforce`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enabled: true }),
    });
  }

  const filteredCatalog = catalog.filter((tool) => {
    if (catFilter === 'installed' && !tool.detected) return false;
    if (catFilter === 'missing' && tool.detected) return false;
    if (!catQuery.trim()) return true;
    const q = catQuery.trim().toLowerCase();
    return tool.id.toLowerCase().includes(q) || tool.name.toLowerCase().includes(q) || tool.domain.toLowerCase().includes(q);
  });

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Wrench size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l2_tools_heading')}</h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center bg-surface-2 p-1 rounded border border-border-subtle">
            {(
              [
                ['slots', 'l2_tools_tab_slots'],
                ['catalog', 'tools_tab_catalog'],
                ['peers', 'l2_tools_tab_peers'],
                ['bifrost', 'l2_tools_tab_bifrost'],
              ] as const
            ).map(([id, key]) => (
              <button
                key={id}
                type="button"
                onClick={() => setTab(id)}
                className={`px-3 py-1 rounded text-xs font-medium ${
                  tab === id ? 'bg-primary text-on-primary' : 'text-ink-secondary hover:text-ink-primary'
                }`}
              >
                {t(key)}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => void loadAll()}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary hover:border-border-strong"
          >
            <RefreshCw size={13} className="text-primary" />
            <span>{t('l2_tools_scan_btn')}</span>
          </button>
        </div>
      </div>

      {tab === 'slots' && (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          {slots.map((slot) => (
            <article
              key={slot.slot_id}
              className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col justify-between gap-3"
            >
              <div>
                <div className="flex items-center justify-between gap-2 pb-2 border-b border-border-subtle">
                  <div className="min-w-0">
                    <span dir="ltr" className="font-mono text-[10px] text-ink-muted block">
                      SLOT {String(slot.slot_id).padStart(2, '0')} · {slot.code}
                    </span>
                    <h2 className="font-display-header text-base text-ink-primary truncate">{slot.domain}</h2>
                  </div>

                  <div className="flex items-center p-0.5 rounded bg-surface-1 border border-border-subtle shrink-0">
                    <button
                      type="button"
                      onClick={() => void setSlotMode(slot.slot_id, 'auto', slot.active_adapter_id)}
                      className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                        slot.mode === 'auto' ? 'bg-primary-soft text-primary' : 'text-ink-muted'
                      }`}
                    >
                      {t('l2_tools_mode_auto')}
                    </button>
                    <button
                      type="button"
                      onClick={() => void setSlotMode(slot.slot_id, 'pin', slot.active_adapter_id)}
                      className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                        slot.mode === 'pin' ? 'bg-primary-soft text-primary' : 'text-ink-muted'
                      }`}
                    >
                      {t('l2_tools_mode_pin')}
                    </button>
                  </div>
                </div>

                <div className="mt-3 p-2.5 rounded bg-surface-1 border border-border-subtle" dir="ltr">
                  <div className="text-[10px] font-mono text-ink-muted uppercase">Active Adapter</div>
                  <select
                    aria-label={`Select adapter for ${slot.domain}`}
                    value={slot.active_adapter_id}
                    onChange={(e) => void setSlotMode(slot.slot_id, 'pin', e.target.value)}
                    className="w-full mt-1 bg-transparent font-mono text-xs text-ink-primary focus:outline-none"
                  >
                    {slot.adapters.map((ad) => (
                      <option key={ad.id} value={ad.id} className="bg-surface-2">
                        {ad.name} {ad.detected ? '●' : '○'}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 pt-2 border-t border-border-subtle text-[11px]">
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-success-bg text-success font-mono">
                  <ShieldCheck size={12} />
                  <span>{t('l2_tools_enforced')}</span>
                </span>
                <div className="flex items-center gap-2">
                  {slot.slot_id === 2 && (
                    <button
                      type="button"
                      onClick={() => setTab('peers')}
                      className="font-mono text-[10px] text-primary hover:underline"
                    >
                      {t('l2_tools_tab_peers')}
                    </button>
                  )}
                  <span dir="ltr" className="font-mono text-ink-muted tabular-nums">
                    {slot.detected_count}/{slot.total_count}
                  </span>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}

      {tab === 'catalog' && (
        <div className="flex flex-col gap-4" dir="ltr">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-1.5">
              {(['all', 'installed', 'missing'] as const).map((f) => (
                <button
                  key={f}
                  type="button"
                  onClick={() => setCatFilter(f)}
                  className={`px-3 py-1 rounded font-mono text-xs uppercase ${catFilter === f ? 'bg-primary text-on-primary' : 'bg-surface-2 text-ink-secondary'}`}
                >
                  {f}
                </button>
              ))}
            </div>
            <div className="relative flex items-center w-full sm:w-72">
              <Search size={13} className="absolute start-3 text-ink-muted pointer-events-none" />
              <input
                type="text"
                value={catQuery}
                onChange={(e) => setCatQuery(e.target.value)}
                placeholder={`Filter ${catalog.length} tools...`}
                className="w-full ps-8 pe-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
              />
            </div>
          </div>

          {installPlan && (
            <div className="p-3.5 rounded-lg bg-surface-2 border border-primary/50 flex flex-col gap-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-ink-primary">Dry-Run Install Plan: {installPlan.name}</span>
                <span className="font-mono text-[11px] text-primary">{installPlan.package_manager} · risk={installPlan.risk_tier}</span>
              </div>
              <code className="p-2 rounded bg-surface-1 font-mono text-[11px] text-ink-primary">{installPlan.command_str}</code>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => void runInstall(installPlan.tool_id)}
                  className="px-3 py-1 rounded bg-primary text-on-primary text-xs font-medium"
                >
                  Approve &amp; Install
                </button>
                <button
                  type="button"
                  onClick={() => setInstallPlan(null)}
                  className="px-3 py-1 rounded bg-surface-3 text-xs text-ink-primary"
                >
                  {t('action_cancel')}
                </button>
              </div>
            </div>
          )}

          {installLog.length > 0 && (
            <pre className="p-3 rounded bg-surface-1 border border-border-subtle font-mono text-[11px] text-success max-h-32 overflow-auto">
              {installLog.join('\n')}
            </pre>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {filteredCatalog.slice(0, 60).map((tool) => (
              <div key={tool.id} className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex items-center justify-between gap-2">
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-ink-primary truncate">{tool.name}</div>
                  <div className="font-mono text-[10px] text-ink-muted truncate">{tool.slot_code} · {tool.binary || tool.id}</div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  {tool.detected ? (
                    <button
                      type="button"
                      onClick={() => void toggleEnforce(tool.id)}
                      className="px-2 py-1 rounded bg-success-bg text-success font-mono text-[10px]"
                    >
                      ENFORCE
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() => void requestPlan(tool.id)}
                      className="inline-flex items-center gap-1 px-2 py-1 rounded bg-primary-soft text-primary font-mono text-[10px]"
                    >
                      <Download size={10} />
                      <span>{t('action_install')}</span>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'peers' && <PeerEnginesView />}

      {tab === 'bifrost' && (
        <div className="flex flex-col gap-4" dir="ltr">
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <div className="p-4 rounded bg-surface-2 border border-border-subtle font-mono">
              <div className="text-[11px] text-ink-muted">ACTIVE PROVIDER</div>
              <div className="text-base text-primary mt-1">{bifrost?.active_provider ?? 'ollama-qwen1.5b'}</div>
            </div>
            <div className="p-4 rounded bg-surface-2 border border-border-subtle font-mono">
              <div className="text-[11px] text-ink-muted">ROUTING P99</div>
              <div className="text-base text-success mt-1 tabular-nums">
                {bifrost?.routing_p99_ms ?? 0.02} ms (&le; 1.4ms)
              </div>
            </div>
            <div className="p-4 rounded bg-surface-2 border border-border-subtle font-mono">
              <div className="text-[11px] text-ink-muted">FREE CLOUD POOL</div>
              <div className="text-base text-ink-primary mt-1 tabular-nums">
                {bifrost?.free_pool_ready ?? 0} / {bifrost?.free_pool_total ?? 10} Ready
              </div>
            </div>
            <div className="p-4 rounded bg-surface-2 border border-border-subtle font-mono">
              <div className="text-[11px] text-ink-muted">FAILOVER STATE</div>
              <div className="text-base text-warning mt-1">
                {bifrost?.failover_active ? 'LOCAL FAILOVER ACTIVE' : 'NOMINAL'}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {(bifrost?.free_tiers ?? []).map((tier) => (
              <div key={tier.id} className="p-3 rounded bg-surface-2 border border-border-subtle font-mono">
                <div className="text-xs font-semibold text-ink-primary">{tier.name}</div>
                <div className="text-[11px] text-ink-muted truncate mt-1">{tier.model}</div>
                <div className={`text-[10px] mt-2 ${tier.status === 'READY' ? 'text-success' : 'text-ink-muted'}`}>
                  ● {tier.status}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
