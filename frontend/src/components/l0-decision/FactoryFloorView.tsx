import { lazy, Suspense, useState } from 'react';
import { ExternalLink, Play, Rocket, RotateCcw, ShieldCheck } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { AutonomyTier } from '../../types/bus';
import { NarrativeStatusCard } from './NarrativeStatusCard';

const QualityRadarIsland = lazy(() => import('./QualityRadarIsland'));

export function FactoryFloorView() {
  const {
    locale,
    autonomyTier,
    setAutonomyTier,
    sixSigma,
    ramMb,
    missions,
    gatesPassed,
    gatesTotal,
    refreshCockpit,
  } = useCockpitStore();

  const t = (k: TranslationKey) => translate(locale, k);

  const [intent, setIntent] = useState('Orderix Split-Bill & Offline Sync Engine');
  const [preset, setPreset] = useState('orderix');
  const [busy, setBusy] = useState(false);
  const [lastStartSummary, setLastStartSummary] = useState<string>('');
  const [lastShipSummary, setLastShipSummary] = useState<string>('');

  const latestMission = missions[0];

  async function handleStartGate() {
    setBusy(true);
    try {
      const resp = await fetch('/api/v4/missions/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ intent, preset, autonomy_tier: autonomyTier, max_workers: 4 }),
      });
      if (resp.ok) {
        const data = (await resp.json()) as {
          mission_id: string;
          schedule?: { makespan_min?: number; critical_path?: string[] };
          z3_verified?: boolean;
        };
        setLastStartSummary(
          `${data.mission_id} · OR makespan=${data.schedule?.makespan_min ?? 14}m · Z3=${data.z3_verified ? 'SAT' : 'CHECK'}`,
        );
        await refreshCockpit();
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleShip(missionId: string) {
    setBusy(true);
    try {
      const resp = await fetch(`/api/v4/missions/${encodeURIComponent(missionId)}/ship`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}',
      });
      if (resp.ok) {
        const data = (await resp.json()) as { provenance_hash: string; slsa_level: number };
        setLastShipSummary(`SLSA-${data.slsa_level} · ${data.provenance_hash.slice(0, 22)}...`);
        await refreshCockpit();
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleUndo(missionId: string) {
    setBusy(true);
    try {
      const resp = await fetch(`/api/v4/missions/${encodeURIComponent(missionId)}/undo`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}',
      });
      if (resp.ok) {
        setLastShipSummary(`Rolled back ${missionId}`);
        await refreshCockpit();
      }
    } finally {
      setBusy(false);
    }
  }

  const tiers: { id: AutonomyTier; key: TranslationKey }[] = [
    { id: 'guided', key: 'l0_autonomy_guided' },
    { id: 'balanced', key: 'l0_autonomy_balanced' },
    { id: 'autopilot', key: 'l0_autonomy_autopilot' },
  ];

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-3xl text-ink-primary">{t('l0_heading')}</h1>
          <p className="text-sm text-ink-secondary mt-1 max-w-2xl">{t('l0_subtitle')}</p>
        </div>
        <div
          dir="ltr"
          className="px-3 py-1.5 rounded bg-surface-2 border border-border-subtle font-mono text-xs text-success flex items-center gap-2 tabular-nums"
        >
          <ShieldCheck size={15} />
          <span>{gatesPassed}/{gatesTotal} · 6σ Cpk {sixSigma.cpk.toFixed(2)}</span>
        </div>
      </div>

      {/* Plain-English Narrative Status + Clarifying Questions */}
      <NarrativeStatusCard
        completed={missions.filter((m) => m.status === 'completed').map((m) => m.title || m.objective)}
        inProgress={latestMission ? `${latestMission.title || latestMission.objective} (${latestMission.status})` : 'Ready for next mission'}
        upNext={[`${gatesPassed}/${gatesTotal} Sentinel Gates`]}
      />

      {/* Bookend Start Gate & End Gate Decision Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Card A: Start Gate */}
        <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col justify-between gap-4">
          <div className="flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <span className="px-2.5 py-0.5 rounded-full bg-primary-soft text-primary font-mono text-[11px]">
                {t('l0_start_gate_badge')}
              </span>
              <span dir="ltr" className="font-mono text-[11px] text-ink-muted">
                OR-CP-SAT
              </span>
            </div>
            <h2 className="font-display-header text-xl text-ink-primary">{t('l0_start_gate_heading')}</h2>
            <label className="flex flex-col gap-1.5">
              <span className="text-xs text-ink-secondary">{t('l0_start_intent_label')}</span>
              <input
                type="text"
                value={intent}
                onChange={(e) => setIntent(e.target.value)}
                placeholder={t('l0_start_intent_placeholder')}
                className="w-full px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary focus:outline-none focus:border-primary"
              />
            </label>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 items-end">
              <label className="flex flex-col gap-1">
                <span className="text-xs text-ink-secondary">{t('l0_col_preset')}</span>
                <select
                  value={preset}
                  onChange={(e) => setPreset(e.target.value)}
                  className="px-2.5 py-2 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
                  dir="ltr"
                >
                  <option value="orderix">orderix</option>
                  <option value="flocafe">flocafe</option>
                  <option value="awanon">awanon</option>
                  <option value="walify">walify</option>
                  <option value="generic">generic</option>
                </select>
              </label>

              <div className="flex flex-col gap-1">
                <span className="text-xs text-ink-secondary">{t('l0_start_autonomy_label')}</span>
                <div className="grid grid-cols-3 gap-1 bg-surface-1 p-1 rounded border border-border-subtle">
                  {tiers.map((tier) => (
                    <button
                      key={tier.id}
                      type="button"
                      onClick={() => setAutonomyTier(tier.id)}
                      className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                        autonomyTier === tier.id
                          ? 'bg-primary text-on-primary'
                          : 'text-ink-muted hover:text-ink-primary'
                      }`}
                    >
                      {t(tier.key)}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {lastStartSummary && (
              <div
                dir="ltr"
                className="px-3 py-2 rounded bg-success-bg border border-success/30 font-mono text-xs text-success"
              >
                {lastStartSummary}
              </div>
            )}
          </div>

          <div className="pt-2 border-t border-border-subtle flex items-center justify-end">
            <button
              type="button"
              disabled={busy}
              onClick={() => void handleStartGate()}
              data-testid="start-gate-approve"
              className="flex items-center gap-2 px-4 py-2 rounded bg-primary hover:bg-primary-hover text-on-primary text-sm font-medium disabled:opacity-50"
            >
              <Play size={15} />
              <span>{t('l0_start_approve_btn')}</span>
            </button>
          </div>
        </section>

        {/* Card B: End Gate */}
        <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col justify-between gap-4">
          <div className="flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <span className="px-2.5 py-0.5 rounded-full bg-success-bg text-success font-mono text-[11px]">
                {t('l0_end_gate_badge')}
              </span>
              <span dir="ltr" className="font-mono text-[11px] text-success">
                {t('l0_end_visual_delta')}
              </span>
            </div>
            <h2 className="font-display-header text-xl text-ink-primary">{t('l0_end_gate_heading')}</h2>
            <div className="p-3 rounded bg-surface-1 border border-border-subtle flex flex-col gap-1.5">
              <div className="text-sm font-medium text-ink-primary truncate">
                {latestMission?.title ?? 'Orderix Split-Bill Engine'}
              </div>
              <div dir="ltr" className="font-mono text-xs text-ink-muted flex flex-wrap gap-3">
                <span>ID: {latestMission?.id ?? 'msn_baseline'}</span>
                <span>Status: {latestMission?.status ?? 'ready_for_build'}</span>
                <span>SLSA-{latestMission?.slsa_level ?? 3}</span>
              </div>
            </div>

            {lastShipSummary && (
              <div
                dir="ltr"
                className="px-3 py-2 rounded bg-primary-soft border border-primary/30 font-mono text-xs text-primary"
              >
                {lastShipSummary}
              </div>
            )}
          </div>

          <div className="pt-2 border-t border-border-subtle flex flex-wrap items-center justify-between gap-2">
            <button
              type="button"
              disabled={busy || !latestMission}
              onClick={() => latestMission && void handleUndo(latestMission.id)}
              className="flex items-center gap-1.5 px-3 py-2 rounded bg-surface-3 border border-border-subtle text-xs text-ink-primary hover:border-border-strong disabled:opacity-40"
            >
              <RotateCcw size={14} />
              <span>{t('l0_end_undo_btn')}</span>
            </button>

            <button
              type="button"
              disabled={busy || !latestMission}
              onClick={() => latestMission && void handleShip(latestMission.id)}
              data-testid="end-gate-ship"
              className="flex items-center gap-2 px-4 py-2 rounded bg-success text-on-primary text-sm font-medium disabled:opacity-40"
            >
              <Rocket size={15} />
              <span>{t('l0_end_ship_btn')}</span>
            </button>
          </div>
        </section>
      </div>

      {/* Six Sigma Radar & Metric Strip */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-4 bg-surface-2 border border-border-subtle rounded-lg p-5">
        <div className="lg:col-span-5 flex flex-col justify-between">
          <h2 className="font-display-header text-lg text-ink-primary mb-2">{t('l0_radar_heading')}</h2>
          <div className="grid grid-cols-2 gap-3">
            <div className="p-3 rounded bg-surface-1 border border-border-subtle">
              <div className="text-[11px] text-ink-muted">{t('l0_metric_cp')}</div>
              <div dir="ltr" className="font-mono text-xl text-primary tabular-nums mt-0.5">
                {sixSigma.cp.toFixed(2)}
              </div>
            </div>
            <div className="p-3 rounded bg-surface-1 border border-border-subtle">
              <div className="text-[11px] text-ink-muted">{t('l0_metric_cpk')}</div>
              <div dir="ltr" className="font-mono text-xl text-success tabular-nums mt-0.5">
                {sixSigma.cpk.toFixed(2)} ({sixSigma.sigma_level}σ)
              </div>
            </div>
            <div className="p-3 rounded bg-surface-1 border border-border-subtle">
              <div className="text-[11px] text-ink-muted">{t('l0_metric_ppm')}</div>
              <div dir="ltr" className="font-mono text-xl text-ink-primary tabular-nums mt-0.5">
                {sixSigma.defect_ppm.toFixed(4)} ppm
              </div>
            </div>
            <div className="p-3 rounded bg-surface-1 border border-border-subtle">
              <div className="text-[11px] text-ink-muted">{t('l0_metric_ram')}</div>
              <div dir="ltr" className="font-mono text-xl text-info tabular-nums mt-0.5">
                {ramMb.toFixed(1)} / 64 MB
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-7">
          <Suspense fallback={<div className="h-56 flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
            <QualityRadarIsland
              cp={sixSigma.cp}
              cpk={sixSigma.cpk}
              sigmaLevel={sixSigma.sigma_level}
              rollingYieldPct={sixSigma.rolling_yield_pct}
              ramMb={ramMb}
            />
          </Suspense>
        </div>
      </section>

      {/* Projects & Missions Portfolio Table */}
      <section className="bg-surface-2 border border-border-subtle rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-border-subtle flex items-center justify-between">
          <h2 className="font-display-header text-lg text-ink-primary">{t('l0_projects_heading')}</h2>
          <span dir="ltr" className="font-mono text-xs text-ink-muted tabular-nums">
            {missions.length} total
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 border-b border-border-subtle text-xs text-ink-muted">
              <tr>
                <th className="text-start px-4 py-2.5 font-medium">{t('l0_col_mission')}</th>
                <th className="text-start px-4 py-2.5 font-medium">{t('l0_col_preset')}</th>
                <th className="text-start px-4 py-2.5 font-medium">{t('l0_col_status')}</th>
                <th className="text-start px-4 py-2.5 font-medium">{t('l0_col_slsa')}</th>
                <th className="text-end px-4 py-2.5 font-medium">{t('l0_col_actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-subtle">
              {missions.slice(0, 8).map((m) => (
                <tr key={m.id} className="hover:bg-surface-3/50">
                  <td className="px-4 py-2.5">
                    <div className="font-medium text-ink-primary truncate max-w-md">{m.title}</div>
                    <div dir="ltr" className="font-mono text-[11px] text-ink-muted">
                      {m.id}
                    </div>
                  </td>
                  <td className="px-4 py-2.5 font-mono text-xs text-ink-secondary" dir="ltr">
                    {m.preset}
                  </td>
                  <td className="px-4 py-2.5">
                    <span dir="ltr" className="px-2 py-0.5 rounded bg-surface-3 border border-border-subtle font-mono text-[11px]">
                      {m.status}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 font-mono text-xs text-success tabular-nums" dir="ltr">
                    SLSA-{m.slsa_level}
                  </td>
                  <td className="px-4 py-2.5 text-end">
                    <div className="inline-flex items-center gap-2">
                      {m.launch_url && (
                        <a
                          href={m.launch_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-surface-3 border border-border-subtle text-xs text-primary"
                        >
                          <ExternalLink size={12} />
                          <span>{t('l0_open_preview')}</span>
                        </a>
                      )}
                      <button
                        type="button"
                        onClick={() => void handleUndo(m.id)}
                        className="px-2 py-1 rounded bg-surface-1 border border-border-subtle text-xs text-ink-secondary hover:text-ink-primary"
                      >
                        {t('l0_end_undo_btn')}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
