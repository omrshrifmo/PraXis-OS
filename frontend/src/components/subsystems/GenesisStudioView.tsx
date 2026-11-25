import { useCallback, useEffect, useState } from 'react';
import { Compass, FileText, Globe, Sparkles } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface GenesisCartridge {
  id: string;
  name: string;
  domain: string;
  description?: string;
}

export function GenesisStudioView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [cartridges, setCartridges] = useState<GenesisCartridge[]>([]);
  const [selectedPreset, setSelectedPreset] = useState('saas');
  const [intent, setIntent] = useState('Build deterministic developer telemetry platform');
  const [specOutput, setSpecOutput] = useState('');
  const [auditOutput, setAuditOutput] = useState('');

  const loadCartridges = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/genesis/cartridges');
      if (resp.ok) {
        const data = (await resp.json()) as { cartridges?: GenesisCartridge[] };
        const list = data.cartridges ?? [];
        setCartridges(list);
        if (list.length > 0) setSelectedPreset(list[0].id);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadCartridges();
  }, [loadCartridges]);

  async function generateSpec() {
    const resp = await fetch('/api/v4/genesis/spec', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ intent, preset: selectedPreset }),
    });
    const data = await resp.json();
    setSpecOutput(JSON.stringify(data, null, 2));
  }

  async function runAudit() {
    const resp = await fetch('/api/v4/genesis/audit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ preset: selectedPreset }),
    });
    const data = await resp.json();
    setAuditOutput(JSON.stringify(data, null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Compass size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('nav_genesis')}</h1>
        </div>
        <span dir="ltr" className="px-2.5 py-1 rounded bg-surface-2 border border-border-subtle font-mono text-xs text-ink-secondary">
          {cartridges.length} Domain Cartridges
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {cartridges.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => setSelectedPreset(c.id)}
              className={`p-3 rounded-lg border text-start flex flex-col gap-1 ${
                selectedPreset === c.id
                  ? 'bg-surface-3 border-primary'
                  : 'bg-surface-2 border-border-subtle hover:border-border-strong'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-medium text-sm text-ink-primary">{c.name}</span>
                <span dir="ltr" className="font-mono text-[10px] text-primary">
                  {c.id}
                </span>
              </div>
              <div className="text-xs text-ink-secondary">{c.domain}</div>
            </button>
          ))}
        </div>

        <section className="lg:col-span-5 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="flex items-center gap-2 font-mono text-xs uppercase text-ink-muted">
            <Sparkles size={14} className="text-primary" />
            <span>SpecKit & Growth Auditor ({selectedPreset})</span>
          </div>
          <textarea
            rows={4}
            value={intent}
            onChange={(e) => setIntent(e.target.value)}
            placeholder="Describe product intent..."
            className="p-3 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => void generateSpec()}
              className="flex-1 flex items-center justify-center gap-1.5 py-2 rounded bg-primary text-on-primary text-xs font-medium"
            >
              <FileText size={14} />
              <span>Generate SpecKit</span>
            </button>
            <button
              type="button"
              onClick={() => void runAudit()}
              className="flex-1 flex items-center justify-center gap-1.5 py-2 rounded bg-surface-3 border border-border-subtle text-ink-primary text-xs font-medium"
            >
              <Globe size={14} />
              <span>SEO / AEO / GEO Audit</span>
            </button>
          </div>
          {specOutput && (
            <pre dir="ltr" className="p-3 rounded bg-surface-1 font-mono text-[11px] text-ink-secondary max-h-48 overflow-auto">
              {specOutput}
            </pre>
          )}
          {auditOutput && (
            <pre dir="ltr" className="p-3 rounded bg-surface-1 font-mono text-[11px] text-success max-h-48 overflow-auto">
              {auditOutput}
            </pre>
          )}
        </section>
      </div>
    </div>
  );
}
