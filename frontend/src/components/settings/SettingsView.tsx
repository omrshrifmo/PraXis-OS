import { useEffect, useState } from 'react';
import { Clock, Play, Settings } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { ThemeId } from '../../types/bus';

interface AutomationRule {
  id: string;
  name: string;
  trigger_type: string;
  trigger_expr: string;
  enabled: boolean;
}

export function SettingsView() {
  const { locale, theme, setLocale, setTheme, setRoute } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [automations, setAutomations] = useState<AutomationRule[]>([]);
  const [activeProfile, setActiveProfile] = useState<string>('balanced');
  const [hwSummary, setHwSummary] = useState<string>('');

  useEffect(() => {
    void fetch('/api/v4/automations')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { automations?: AutomationRule[] } | null) => {
        if (d?.automations) setAutomations(d.automations);
      })
      .catch(() => {});
    void fetch('/api/v4/system/profile')
      .then((r) => (r.ok ? r.json() : null))
      .then((p: { active_profile?: string; hardware?: { cpu_cores?: number; ram_total_gb?: number } } | null) => {
        if (p?.active_profile) setActiveProfile(p.active_profile);
        if (p?.hardware) setHwSummary(`${p.hardware.cpu_cores ?? 2} cores · ${p.hardware.ram_total_gb ?? 8} GB RAM`);
      })
      .catch(() => {});
  }, []);

  async function selectProfile(profileId: string) {
    setActiveProfile(profileId);
    await fetch('/api/v4/system/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile_id: profileId }),
    });
  }

  const themes: { id: ThemeId; key: TranslationKey }[] = [
    { id: 'onyx-dark', key: 'theme_onyx_dark' },
    { id: 'slate-obsidian', key: 'theme_slate_obsidian' },
    { id: 'hc-terminal', key: 'theme_hc_terminal' },
    { id: 'daylight-light', key: 'theme_daylight_light' },
  ];

  return (
    <div className="max-w-4xl flex flex-col gap-5">
      <div className="flex items-center justify-between border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Settings size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('settings_heading')}</h1>
        </div>
        <button
          type="button"
          onClick={() => setRoute('onboarding')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
        >
          <Play size={13} className="text-primary" />
          <span>{t('nav_onboarding')}</span>
        </button>
      </div>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-medium text-ink-primary">{t('system_profile_label')}</h2>
          {hwSummary && (
            <span dir="ltr" className="font-mono text-xs text-ink-muted">
              {hwSummary}
            </span>
          )}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
          {[
            { id: 'ultra_lite', label: 'Ultra-Lite (<= 8 GB PC)' },
            { id: 'balanced', label: 'Balanced (8-16 GB PC)' },
            { id: 'full', label: 'Full Workstation (>= 16 GB)' },
          ].map((prof) => (
            <button
              key={prof.id}
              type="button"
              onClick={() => void selectProfile(prof.id)}
              className={`px-3 py-2 rounded border text-xs font-mono ${
                activeProfile === prof.id
                  ? 'bg-primary-soft border-primary text-primary'
                  : 'bg-surface-1 border-border-subtle text-ink-secondary'
              }`}
            >
              {prof.label}
            </button>
          ))}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-4">
        <h2 className="text-sm font-medium text-ink-primary">{t('settings_language')}</h2>
        <div className="grid grid-cols-2 gap-3 max-w-md">
          <button
            type="button"
            onClick={() => setLocale('en')}
            className={`px-4 py-2.5 rounded border text-sm ${
              locale === 'en' ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-1 border-border-subtle'
            }`}
          >
            {t('lang_en')}
          </button>
          <button
            type="button"
            onClick={() => setLocale('ar-EG')}
            className={`px-4 py-2.5 rounded border text-sm ${
              locale === 'ar-EG' ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-1 border-border-subtle'
            }`}
          >
            {t('lang_ar_eg')}
          </button>
        </div>

        <h2 className="text-sm font-medium text-ink-primary mt-2">{t('settings_theme')}</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {themes.map((th) => (
            <button
              key={th.id}
              type="button"
              onClick={() => setTheme(th.id)}
              className={`px-3 py-2.5 rounded border text-xs ${
                theme === th.id ? 'bg-primary-soft border-primary text-primary font-medium' : 'bg-surface-1 border-border-subtle'
              }`}
            >
              {t(th.key)}
            </button>
          ))}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-3">
        <div className="flex items-center gap-2 text-sm font-medium text-ink-primary">
          <Clock size={16} className="text-primary" />
          <span>Scheduled Automations (praxis-aegis)</span>
        </div>
        <div className="space-y-2 font-mono text-xs" dir="ltr">
          {automations.map((a) => (
            <div key={a.id} className="p-2.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between">
              <span>{a.name} ({a.trigger_type}: {a.trigger_expr})</span>
              <span className={a.enabled ? 'text-success' : 'text-ink-muted'}>{a.enabled ? 'ENABLED' : 'PAUSED'}</span>
            </div>
          ))}
          {automations.length === 0 && <div className="text-ink-muted">No scheduled automations registered yet.</div>}
        </div>
      </section>
    </div>
  );
}
