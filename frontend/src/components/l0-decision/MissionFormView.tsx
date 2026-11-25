import { useState } from 'react';
import { ArrowLeft, Rocket } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { AutonomyTier } from '../../types/bus';

const CARTRIDGES = [
  'orderix',
  'flocafe',
  'awanon',
  'walify',
  'odoo',
  'woocommerce',
  'n8n',
  'ai-swarm',
  'osint-gov',
  'content-funnel',
  'data-sheet',
  'stitch-cowork',
  'motion-studio',
  'dag-orchestrator',
  'knowledge-rag',
  'interactive-app',
  'generic',
];

export function MissionFormView() {
  const { locale, setSelectedProjectId, refreshCockpit } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [title, setTitle] = useState('');
  const [objective, setObjective] = useState('');
  const [preset, setPreset] = useState('orderix');
  const [autonomy, setAutonomy] = useState<AutonomyTier>('balanced');
  const [workers, setWorkers] = useState(4);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!objective.trim()) return;
    setBusy(true);
    try {
      const resp = await fetch('/api/v4/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: title.trim() || objective.trim().slice(0, 64),
          intent: objective.trim(),
          preset,
          autonomy_tier: autonomy,
          max_workers: workers,
        }),
      });
      if (resp.ok) {
        const data = (await resp.json()) as { mission_id?: string };
        await refreshCockpit();
        setSelectedProjectId(data.mission_id ?? null);
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="max-w-3xl flex flex-col gap-5">
      <div className="flex items-center justify-between border-b border-border-subtle pb-4">
        <h1 className="font-display-header text-2xl text-ink-primary">{t('mission_form_heading')}</h1>
        <button
          type="button"
          onClick={() => setSelectedProjectId(null)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
        >
          <ArrowLeft size={14} />
          <span>Back</span>
        </button>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-4">
        <label className="flex flex-col gap-1">
          <span className="text-xs text-ink-secondary">Title</span>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Orderix Multi-Branch Checkout"
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs text-ink-secondary">{t('l0_start_intent_label')}</span>
          <textarea
            rows={4}
            required
            value={objective}
            onChange={(e) => setObjective(e.target.value)}
            placeholder={t('l0_start_intent_placeholder')}
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
        </label>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-secondary">{t('l0_col_preset')}</span>
            <select
              value={preset}
              onChange={(e) => setPreset(e.target.value)}
              className="px-2.5 py-2 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            >
              {CARTRIDGES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-secondary">{t('l0_start_autonomy_label')}</span>
            <select
              value={autonomy}
              onChange={(e) => setAutonomy(e.target.value as AutonomyTier)}
              className="px-2.5 py-2 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            >
              <option value="guided">{t('l0_autonomy_guided')}</option>
              <option value="balanced">{t('l0_autonomy_balanced')}</option>
              <option value="autopilot">{t('l0_autonomy_autopilot')}</option>
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-secondary">OR-CP-SAT Workers</span>
            <input
              type="number"
              min={1}
              max={16}
              value={workers}
              onChange={(e) => setWorkers(Number(e.target.value) || 4)}
              className="px-2.5 py-2 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            />
          </label>
        </div>

        <button
          type="submit"
          disabled={busy}
          className="self-start inline-flex items-center gap-2 px-4 py-2 rounded bg-primary text-on-primary text-sm font-medium disabled:opacity-50"
        >
          <Rocket size={15} />
          <span>{t('mission_form_submit')}</span>
        </button>
      </form>
    </div>
  );
}
