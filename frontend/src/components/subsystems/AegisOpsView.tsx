import { useCallback, useEffect, useState } from 'react';
import { Activity, Clock, Play, Plus, Shield, Trash2 } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface AutomationItem {
  id: string;
  name: string;
  cron_expr: string;
  command: string;
  enabled: boolean | number;
  last_run_at?: string;
}

interface AegisHook {
  id: string;
  name: string;
  enabled: boolean;
  description?: string;
}

export function AegisOpsView() {
  const { locale, activeOrgId, activeBrandId } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [automations, setAutomations] = useState<AutomationItem[]>([]);
  const [hooks, setHooks] = useState<AegisHook[]>([]);
  const [otelInfo, setOtelInfo] = useState<Record<string, unknown> | null>(null);
  const [newName, setNewName] = useState('');
  const [newCron, setNewCron] = useState('*/15 * * * *');
  const [newCmd, setNewCmd] = useState('praxis gates --quiet');
  const [runLog, setRunLog] = useState('');

  const loadAll = useCallback(async () => {
    try {
      const qs = new URLSearchParams();
      if (activeOrgId) qs.set('org_id', activeOrgId);
      if (activeBrandId) qs.set('brand_id', activeBrandId);
      const autoUrl = qs.toString() ? `/api/v4/automations?${qs.toString()}` : '/api/v4/automations';
      const [aResp, hResp, oResp] = await Promise.all([
        fetch(autoUrl),
        fetch('/api/v4/aegis/hooks'),
        fetch('/api/v4/telemetry/otel'),
      ]);
      if (aResp.ok) {
        const d = (await aResp.json()) as { automations?: AutomationItem[] };
        setAutomations(d.automations ?? []);
      }
      if (hResp.ok) {
        const d = (await hResp.json()) as { hooks?: AegisHook[] };
        setHooks(d.hooks ?? []);
      }
      if (oResp.ok) {
        const d = (await oResp.json()) as Record<string, unknown>;
        setOtelInfo(d);
      }
    } catch {
      // Ignore offline errors
    }
  }, [activeOrgId, activeBrandId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  async function addAutomation() {
    if (!newName.trim()) return;
    await fetch('/api/v4/automations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: newName.trim(),
        cron_expr: newCron.trim() || '0 * * * *',
        command: newCmd.trim() || 'praxis doctor',
      }),
    });
    setNewName('');
    await loadAll();
  }

  async function runAutomation(id: string) {
    const resp = await fetch(`/api/v4/automations/${encodeURIComponent(id)}/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
    const data = await resp.json();
    setRunLog(JSON.stringify(data, null, 2));
    await loadAll();
  }

  async function deleteAutomation(id: string) {
    await fetch(`/api/v4/automations/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadAll();
  }

  async function toggleHook(hook: AegisHook) {
    await fetch(`/api/v4/aegis/hooks/${encodeURIComponent(hook.id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enabled: !hook.enabled }),
    });
    await loadAll();
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Shield size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('nav_aegis')}</h1>
        </div>
        <span dir="ltr" className="font-mono text-xs text-ink-muted">
          5 Lifecycle Hooks · Scheduled Automations
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <section className="lg:col-span-7 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="flex items-center gap-2 font-mono text-xs uppercase text-ink-muted">
            <Clock size={14} className="text-primary" />
            <span>Scheduled Automations</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <input
              type="text"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Automation name"
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <input
              type="text"
              dir="ltr"
              value={newCron}
              onChange={(e) => setNewCron(e.target.value)}
              placeholder="*/15 * * * *"
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <div className="flex gap-1.5">
              <input
                type="text"
                dir="ltr"
                value={newCmd}
                onChange={(e) => setNewCmd(e.target.value)}
                placeholder="Command"
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void addAutomation()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                <Plus size={14} />
              </button>
            </div>
          </div>

          <div className="flex flex-col gap-2">
            {automations.map((auto) => (
              <div
                key={auto.id}
                className="p-3 rounded bg-surface-1 border border-border-subtle flex items-center justify-between gap-2"
              >
                <div>
                  <div className="text-sm font-medium text-ink-primary">{auto.name}</div>
                  <div dir="ltr" className="font-mono text-[11px] text-ink-muted">
                    {auto.cron_expr} · {auto.command}
                  </div>
                </div>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => void runAutomation(auto.id)}
                    className="flex items-center gap-1 px-2.5 py-1 rounded bg-success text-on-primary text-[11px] font-medium"
                  >
                    <Play size={11} />
                    <span>Run Now</span>
                  </button>
                  <button
                    type="button"
                    aria-label={`Delete automation ${auto.name}`}
                    onClick={() => void deleteAutomation(auto.id)}
                    className="p-1 text-ink-muted hover:text-danger"
                  >
                    <Trash2 size={13} />
                  </button>
                </div>
              </div>
            ))}
          </div>
          {runLog && (
            <pre dir="ltr" className="p-3 rounded bg-surface-1 font-mono text-[11px] text-success overflow-x-auto">
              {runLog}
            </pre>
          )}
        </section>

        <section className="lg:col-span-5 flex flex-col gap-4">
          <div className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-2.5">
            <div className="font-mono text-xs uppercase text-ink-muted">Lifecycle Hooks (RTK + Cgroups + Sentinel)</div>
            {hooks.map((hook) => (
              <div
                key={hook.id}
                className="p-2.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between gap-2"
              >
                <div>
                  <div className="text-xs font-medium text-ink-primary">{hook.name}</div>
                  {hook.description && <div className="text-[11px] text-ink-secondary">{hook.description}</div>}
                </div>
                <button
                  type="button"
                  onClick={() => void toggleHook(hook)}
                  className={`px-2.5 py-1 rounded font-mono text-[11px] ${
                    hook.enabled ? 'bg-success-bg text-success' : 'bg-surface-3 text-ink-muted'
                  }`}
                >
                  {hook.enabled ? 'ENABLED' : 'PAUSED'}
                </button>
              </div>
            ))}
          </div>

          <div className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-2">
            <div className="flex items-center gap-2 font-mono text-xs uppercase text-ink-muted">
              <Activity size={14} className="text-primary" />
              <span>OTel Telemetry Ring-Buffer</span>
            </div>
            <pre dir="ltr" className="p-2.5 rounded bg-surface-1 font-mono text-[11px] text-ink-secondary max-h-40 overflow-auto">
              {JSON.stringify(otelInfo ?? { status: 'ready' }, null, 2)}
            </pre>
          </div>
        </section>
      </div>
    </div>
  );
}
